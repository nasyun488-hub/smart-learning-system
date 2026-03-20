#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语法检查和词汇推荐模块
实现实时语法检查和词汇推荐功能，优化阅读材料推荐算法
"""

import re
import jieba
import jieba.posseg as pseg
from collections import Counter
import json

class GrammarChecker:
    """语法检查器"""
    
    def __init__(self, vocabulary_path=None):
        """初始化检查器，可加载词汇库"""
        # 常见语法错误模式
        self.error_patterns = {
            'repeated_words': re.compile(r'(\b\w+\b)\s+\1\b'),  # 重复词语
            'incorrect_punctuation': re.compile(r'[。！？；]+\s*[。！？；]+'),  # 标点重复
            'missing_punctuation': re.compile(r'[^。！？；\\n]\n'),  # 段落结尾无标点
            'space_before_punctuation': re.compile(r'\s+[。！？；]'),  # 标点前有空格
        }
        
        # 词汇推荐库
        self.vocabulary_library = {
            '高级词汇': {
                '表示': ['表明', '展现', '揭示', '体现'],
                '重要': ['关键', '核心', '首要', '举足轻重'],
                '美丽': ['秀美', '绚丽', '璀璨', '流光溢彩'],
                '快乐': ['愉悦', '欣喜', '畅快', '心花怒放'],
                '困难': ['艰巨', '艰险', '棘手', '举步维艰'],
                '努力': ['拼搏', '奋进', '孜孜不倦', '锲而不舍'],
                '聪明': ['聪颖', '睿智', '机敏', '足智多谋'],
                '勇敢': ['勇猛', '无畏', '果敢', '英勇不屈']
            },
            '成语': {
                '高兴': ['喜出望外', '欢天喜地', '喜上眉梢', '心花怒放'],
                '美丽': ['美不胜收', '如诗如画', '绚丽多彩', '美轮美奂'],
                '学习': ['孜孜不倦', '学而不厌', '废寝忘食', '手不释卷'],
                '友谊': ['情同手足', '肝胆相照', '亲密无间', '推心置腹'],
                '勇敢': ['勇往直前', '无所畏惧', '英勇顽强', '奋不顾身'],
                '聪明': ['聪明伶俐', '机智过人', '才思敏捷', '秀外慧中']
            }
        }
        
        # 加载自定义词汇库
        if vocabulary_path:
            self._load_vocabulary_library(vocabulary_path)
    
    def _load_vocabulary_library(self, path):
        """加载词汇库文件"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                custom_library = json.load(f)
                self.vocabulary_library.update(custom_library)
        except Exception as e:
            print(f"加载词汇库失败: {e}")
    
    def check_grammar(self, text):
        """检查语法错误"""
        errors = []
        
        # 检查标点错误
        for error_type, pattern in self.error_patterns.items():
            matches = list(pattern.finditer(text))
            for match in matches:
                errors.append({
                    'type': error_type,
                    'position': match.start(),
                    'text': match.group(),
                    'suggestion': self._get_error_suggestion(error_type, match.group())
                })
        
        # 检查词语搭配（简化版）
        words = list(jieba.cut(text))
        for i in range(len(words) - 1):
            # 检测可能的搭配错误（这里用简单的例子）
            word1, word2 = words[i], words[i+1]
            if self._is_likely_mismatch(word1, word2):
                errors.append({
                    'type': 'word_mismatch',
                    'position': sum(len(words[j]) for j in range(i)),
                    'text': word1 + word2,
                    'suggestion': f"考虑将'{word1} {word2}'改为更合适的搭配"
                })
        
        return errors
    
    def _get_error_suggestion(self, error_type, matched_text):
        """根据错误类型提供建议"""
        suggestions = {
            'repeated_words': f"避免重复使用'{matched_text.split()[0]}'，可以考虑使用同义词或删除一个",
            'incorrect_punctuation': "标点符号不应重复使用，请保留一个正确的标点",
            'missing_punctuation': "段落或句子结尾应该使用适当的标点符号",
            'space_before_punctuation': "标点符号前不应有空格",
            'word_mismatch': "词语搭配可能不合适，请考虑调整"
        }
        return suggestions.get(error_type, "请检查语法")
    
    def _is_likely_mismatch(self, word1, word2):
        """简单判断词语搭配是否可能错误（示例）"""
        mismatch_pairs = [
            ('非常', '非常'),  # 重复使用
            ('很', '很'),      # 重复程度副词
            ('非常', '特别'), # 程度副词重复
            ('吃', '书'),      # 明显不搭配
            ('跑', '天空'),    # 明显不搭配
        ]
        return (word1, word2) in mismatch_pairs
    
    def recommend_vocabulary(self, text, context_word=None):
        """推荐词汇"""
        recommendations = []
        
        # 分析文本中的简单词汇
        words = list(jieba.cut(text))
        simple_words = self._identify_simple_words(words)
        
        # 为每个简单词汇推荐更丰富的词汇
        for simple_word in simple_words:
            if simple_word in self.vocabulary_library['高级词汇']:
                recommendations.append({
                    'word': simple_word,
                    'type': '高级词汇',
                    'suggestions': self.vocabulary_library['高级词汇'][simple_word],
                    'example': f"示例：将'{simple_word}'替换为{self.vocabulary_library['高级词汇'][simple_word][0]}"
                })
        
        # 推荐成语
        for category, idioms in self.vocabulary_library['成语'].items():
            for idiom in idioms:
                if any(word in idiom for word in simple_words):
                    recommendations.append({
                        'word': f"表达{category}的情感",
                        'type': '成语',
                        'suggestions': [idiom],
                        'example': f"可以使用成语'{idiom}'来增强表现力"
                    })
        
        # 如果有上下文词，提供相关推荐
        if context_word:
            related_words = self._get_related_words(context_word)
            if related_words:
                recommendations.append({
                    'word': context_word,
                    'type': '相关词汇',
                    'suggestions': related_words,
                    'example': f"与'{context_word}'相关的词汇"
                })
        
        return recommendations
    
    def _identify_simple_words(self, words):
        """识别简单词汇（基于词性和频率）"""
        # 常见简单词汇列表
        simple_word_set = {
            '好', '坏', '大', '小', '多', '少', '美', '丑', '快', '慢',
            '高兴', '难过', '喜欢', '讨厌', '重要', '简单', '努力', '聪明',
            '勇敢', '美丽', '快乐', '困难', '表示', '学习', '友谊'
        }
        
        found_words = set()
        for word in words:
            if word in simple_word_set and len(word) > 1:
                found_words.add(word)
        
        return list(found_words)
    
    def _get_related_words(self, word):
        """获取相关词汇（基于简单语义关系）"""
        related_dict = {
            '春天': ['春风', '春雨', '春色', '春暖花开', '万物复苏'],
            '学习': ['读书', '研究', '探索', '求知', '钻研'],
            '友谊': ['友情', '朋友', '伙伴', '知己', '情谊'],
            '母亲': ['妈妈', '母爱', '慈爱', '养育', '关怀'],
            '长城': ['雄伟', '壮观', '奇迹', '蜿蜒', '历史'],
        }
        return related_dict.get(word, [])
    
    def analyze_reading_material(self, text, student_profile=None):
        """分析阅读材料并推荐"""
        # 文本特征分析
        features = self._extract_text_features(text)
        
        # 根据学生档案调整推荐（如果有）
        if student_profile:
            features.update(self._adjust_for_student_profile(features, student_profile))
        
        # 推荐相似阅读材料（基于特征）
        recommendations = self._recommend_similar_materials(features)
        
        return {
            'text_features': features,
            'reading_recommendations': recommendations,
            'vocabulary_recommendations': self.recommend_vocabulary(text)[:3]
        }
    
    def _extract_text_features(self, text):
        """提取文本特征"""
        words = list(jieba.cut(text))
        
        # 计算基本统计
        total_words = len(words)
        unique_words = len(set(words))
        avg_word_length = sum(len(w) for w in words) / total_words if total_words > 0 else 0
        
        # 词性分布
        pos_tags = [tag for _, tag in pseg.cut(text)]
        pos_dist = Counter(pos_tags)
        
        # 估计难度（简化）
        difficult_words = self._count_difficult_words(words)
        difficulty_score = difficult_words / total_words if total_words > 0 else 0
        
        # 情感基调
        sentiment = self._estimate_sentiment(text)
        
        return {
            'length_in_words': total_words,
            'vocabulary_diversity': unique_words / total_words if total_words > 0 else 0,
            'average_word_length': avg_word_length,
            'difficulty_score': difficulty_score,
            'sentiment': sentiment,
            'pos_distribution': dict(pos_dist.most_common(5))
        }
    
    def _count_difficult_words(self, words):
        """估算难词数量（基于词长和词性）"""
        difficult = 0
        for word in words:
            # 长词（3字及以上）
            if len(word) >= 3:
                difficult += 1
            # 不常见字词（这里简单判断）
            elif len(word) == 2 and word not in ['今天', '明天', '昨天', '我的', '你的', '他的']:
                difficult += 0.5
        return difficult
    
    def _estimate_sentiment(self, text):
        """估算情感基调（简化）"""
        positive_words = ['快乐', '高兴', '幸福', '美丽', '喜欢', '爱', '温暖']
        negative_words = ['悲伤', '难过', '痛苦', '讨厌', '恨', '害怕', '困难']
        
        pos_count = sum(text.count(word) for word in positive_words)
        neg_count = sum(text.count(word) for word in negative_words)
        
        if pos_count > neg_count:
            return '积极'
        elif neg_count > pos_count:
            return '消极'
        else:
            return '中性'
    
    def _adjust_for_student_profile(self, features, profile):
        """根据学生档案调整特征"""
        adjusted = {}
        
        # 基于学生年级调整难度预期
        if 'grade_level' in profile:
            grade = profile['grade_level']
            # 三年级学生
            if grade == 3:
                adjusted['target_difficulty'] = 0.5
            elif grade == 4:
                adjusted['target_difficulty'] = 0.6
            elif grade == 5:
                adjusted['target_difficulty'] = 0.7
        
        # 基于兴趣爱好调整推荐权重
        if 'interests' in profile:
            interests = profile['interests']
            adjusted['interest_match'] = self._match_interests(features, interests)
        
        return adjusted
    
    def _match_interests(self, features, interests):
        """匹配兴趣爱好"""
        interest_keywords = {
            '动物': ['猫', '狗', '鸟', '鱼', '兔子'],
            '自然': ['树', '花', '草', '山', '水', '天空'],
            '科学': ['实验', '发明', '发现', '研究', '探索'],
            '历史': ['古代', '历史', '古人', '文化', '传统'],
            '运动': ['跑', '跳', '球', '比赛', '运动员']
        }
        
        matches = []
        for interest in interests:
            if interest in interest_keywords:
                keywords = interest_keywords[interest]
                matches.extend([kw for kw in keywords if kw in features])
        
        return list(set(matches))
    
    def _recommend_similar_materials(self, features):
        """推荐相似阅读材料（这里返回示例）"""
        # 基于文本特征推荐
        recommendations = []
        
        if features.get('sentiment') == '积极':
            recommendations.append({
                'title': '春天的早晨',
                'grade_level': '三年级',
                'match_reason': '相似的积极情感基调',
                'preview': '清晨的阳光洒在大地上，小鸟在枝头欢快地歌唱...'
            })
        
        if features.get('difficulty_score', 0) < 0.3:
            recommendations.append({
                'title': '我的好朋友',
                'grade_level': '三年级',
                'match_reason': '适合的阅读难度',
                'preview': '小明是我最好的朋友，我们一起上学，一起玩耍...'
            })
        
        if len(features.get('pos_distribution', {})) > 3:
            recommendations.append({
                'title': '勤劳的小蜜蜂',
                'grade_level': '三年级',
                'match_reason': '丰富的词汇表达',
                'preview': '小蜜蜂每天都很忙碌，从早到晚在花丛中采蜜...'
            })
        
        return recommendations[:2]


# 示例使用
if __name__ == "__main__":
    checker = GrammarChecker()
    
    # 示例文本
    sample_text = """
    今天天气很好，我非常非常高兴。
    妈妈带我去公园玩，我看到了很多很多美丽的花。
    我最喜欢的花是红色的玫瑰花，它非常漂亮。
    """
    
    print("=== 语法检查示例 ===")
    errors = checker.check_grammar(sample_text)
    if errors:
        print(f"发现 {len(errors)} 处语法错误:")
        for error in errors:
            print(f"  [{error['type']}] 位置{error['position']}: {error['text']}")
            print(f"     建议: {error['suggestion']}")
    else:
        print("✓ 没有发现语法错误")
    
    print("\n=== 词汇推荐示例 ===")
    recommendations = checker.recommend_vocabulary(sample_text)
    if recommendations:
        for rec in recommendations[:3]:
            print(f"  发现简单词汇: '{rec['word']}'")
            print(f"    推荐替换: {', '.join(rec['suggestions'][:2])}")
            print(f"    示例: {rec['example']}")
    
    print("\n=== 阅读材料分析示例 ===")
    analysis = checker.analyze_reading_material(sample_text)
    print(f"文本特征: {json.dumps(analysis['text_features'], ensure_ascii=False, indent=2)}")
    print(f"阅读推荐: {analysis['reading_recommendations']}")