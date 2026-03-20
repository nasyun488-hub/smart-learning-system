#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
作文批改逻辑模块
从内容、结构、语言、情感四个维度进行评分，提供具体改进建议
"""

import jieba
import re
import sys
import os
from collections import Counter

# 添加当前目录到模块搜索路径，解决相对导入问题
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sentiment_analysis import SentimentAnalyzer

class EssayGrader:
    """作文批改器"""
    
    def __init__(self):
        """初始化"""
        self.sentiment_analyzer = SentimentAnalyzer()
        
        # 常用过渡词
        self.transition_words = {
            '首先', '其次', '然后', '接着', '最后', '总之', '总而言之',
            '例如', '比如', '譬如', '此外', '另外', '而且', '并且',
            '但是', '然而', '可是', '不过', '虽然', '尽管', '因此',
            '所以', '因而', '于是', '结果', '其实', '实际上'
        }
        
        # 常见错别字映射（简单示例）
        self.common_typos = {
            '在': ['再'],
            '的': ['地', '得'],
            '得': ['的', '地'],
            '地': ['的', '得'],
            '他': ['她', '它'],
            '她': ['他', '它'],
            '它': ['他', '她'],
        }
    
    def grade_essay(self, essay_text, topic=None):
        """对作文进行综合评分"""
        
        # 基本文本分析
        words = list(jieba.cut(essay_text))
        sentences = re.split(r'[。！？；\n]+', essay_text)
        sentences = [s.strip() for s in sentences if s.strip()]
        paragraphs = re.split(r'\n\s*\n', essay_text)
        paragraphs = [p.strip() for p in paragraphs if p.strip()]
        
        word_count = len(words)
        sentence_count = len(sentences)
        paragraph_count = len(paragraphs)
        
        # 1. 内容维度评分
        content_score, content_feedback = self._grade_content(
            essay_text, words, sentences, topic
        )
        
        # 2. 结构维度评分
        structure_score, structure_feedback = self._grade_structure(
            essay_text, paragraphs, sentences
        )
        
        # 3. 语言维度评分
        language_score, language_feedback = self._grade_language(
            essay_text, words, sentences
        )
        
        # 4. 情感维度评分
        emotion_score, emotion_feedback = self._grade_emotion(
            essay_text, topic
        )
        
        # 综合得分（加权平均）
        total_score = (
            0.3 * content_score + 
            0.25 * structure_score + 
            0.3 * language_score + 
            0.15 * emotion_score
        )
        
        # 生成总体评价
        overall_feedback = self._generate_overall_feedback(
            total_score, content_feedback, structure_feedback,
            language_feedback, emotion_feedback
        )
        
        return {
            'total_score': round(total_score, 2),
            'dimension_scores': {
                'content': round(content_score, 2),
                'structure': round(structure_score, 2),
                'language': round(language_score, 2),
                'emotion': round(emotion_score, 2)
            },
            'feedback': {
                'content': content_feedback,
                'structure': structure_feedback,
                'language': language_feedback,
                'emotion': emotion_feedback,
                'overall': overall_feedback
            },
            'statistics': {
                'word_count': word_count,
                'sentence_count': sentence_count,
                'paragraph_count': paragraph_count,
                'avg_sentence_length': round(word_count / max(1, sentence_count), 1)
            }
        }
    
    def _grade_content(self, text, words, sentences, topic):
        """内容评分：主题相关性、细节描写、内容丰富度"""
        score = 0
        feedback = []
        
        # 1. 字数评估
        word_count = len(words)
        if word_count < 100:
            score += 2
            feedback.append("字数偏少，建议扩充内容，增加细节描写。")
        elif word_count < 200:
            score += 4
            feedback.append("字数适中，可以进一步丰富内容。")
        elif word_count < 400:
            score += 8
            feedback.append("字数充足，内容较为丰富。")
        else:
            score += 10
            feedback.append("字数很多，内容非常充实。")
        
        # 2. 主题相关性（如果有给定主题）
        if topic:
            topic_words = set(jieba.cut(topic))
            text_words = set(words)
            overlap = len(topic_words.intersection(text_words))
            
            if overlap >= 2:
                score += 8
                feedback.append("内容与主题相关，紧扣主题。")
            elif overlap >= 1:
                score += 5
                feedback.append("内容与主题有一定关联，但可以更紧密。")
            else:
                score += 2
                feedback.append("内容可能与主题关联不强，建议重新审视主题要求。")
        
        # 3. 细节描写检查（通过形容词和副词数量）
        adj_adv_count = sum(1 for word in words if len(word) > 1)
        detail_ratio = adj_adv_count / max(1, word_count)
        
        if detail_ratio > 0.15:
            score += 7
            feedback.append("细节描写丰富，语言生动。")
        elif detail_ratio > 0.08:
            score += 5
            feedback.append("有一定细节描写，可以继续增加。")
        else:
            score += 3
            feedback.append("细节描写较少，建议增加形容词、副词等修饰语。")
        
        # 归一化到0-10分
        max_possible = 25  # 三项满分之和
        actual_score = min(10, score * 10 / max_possible)
        
        return actual_score, feedback
    
    def _grade_structure(self, text, paragraphs, sentences):
        """结构评分：段落安排、开头结尾、过渡衔接"""
        score = 0
        feedback = []
        
        # 1. 段落数量
        para_count = len(paragraphs)
        if para_count >= 3:
            score += 8
            feedback.append(f"段落结构清晰（{para_count}段），层次分明。")
        elif para_count == 2:
            score += 5
            feedback.append("建议增加段落，使结构更完整。")
        else:
            score += 3
            feedback.append("只有一个段落，建议分成开头、主体、结尾三部分。")
        
        # 2. 开头结尾检查
        has_intro = False
        has_conclusion = False
        
        if paragraphs:
            first_para = paragraphs[0]
            last_para = paragraphs[-1]
            
            # 简单判断：开头是否有引入性词语
            intro_indicators = ['今天', '有一天', '记得', '首先', '开头']
            if any(indicator in first_para for indicator in intro_indicators):
                has_intro = True
            
            # 结尾是否有总结性词语
            conclusion_indicators = ['总之', '综上所述', '最后', '所以', '因此']
            if any(indicator in last_para for indicator in conclusion_indicators):
                has_conclusion = True
        
        if has_intro and has_conclusion:
            score += 7
            feedback.append("开头引入自然，结尾总结有力。")
        elif has_intro or has_conclusion:
            score += 4
            feedback.append("开头或结尾有待加强，建议完善文章结构。")
        else:
            score += 2
            feedback.append("建议增加明确的引言和结论段落。")
        
        # 3. 过渡词使用
        transition_count = 0
        for sent in sentences:
            for word in self.transition_words:
                if word in sent:
                    transition_count += 1
        
        if transition_count >= 3:
            score += 6
            feedback.append("过渡衔接自然，逻辑流畅。")
        elif transition_count >= 1:
            score += 4
            feedback.append("使用了过渡词，可以进一步丰富。")
        else:
            score += 2
            feedback.append("建议增加过渡词，使段落间衔接更自然。")
        
        # 归一化到0-10分
        max_possible = 21  # 三项满分之和
        actual_score = min(10, score * 10 / max_possible)
        
        return actual_score, feedback
    
    def _grade_language(self, text, words, sentences):
        """语言评分：词汇多样性、句子复杂度、错别字检查"""
        score = 0
        feedback = []
        
        # 1. 词汇多样性（词类型比例）
        unique_words = set(words)
        lexical_diversity = len(unique_words) / max(1, len(words))
        
        if lexical_diversity > 0.6:
            score += 9
            feedback.append("词汇丰富，用词多样。")
        elif lexical_diversity > 0.4:
            score += 6
            feedback.append("词汇使用较为丰富，可以尝试更多样表达。")
        else:
            score += 3
            feedback.append("词汇重复较多，建议使用同义词替换。")
        
        # 2. 句子复杂度（平均句长和句式变化）
        avg_sentence_len = len(words) / max(1, len(sentences))
        
        if avg_sentence_len > 15:
            score += 7
            feedback.append("句子结构较为复杂，表达能力较强。")
        elif avg_sentence_len > 10:
            score += 5
            feedback.append("句子长度适中，句式有一定变化。")
        else:
            score += 3
            feedback.append("句子偏短，建议尝试使用复合句、长句等。")
        
        # 3. 错别字检查（简单版本）
        typo_count = self._check_typos(text)
        if typo_count == 0:
            score += 8
            feedback.append("没有发现明显错别字，语言规范。")
        elif typo_count <= 2:
            score += 5
            feedback.append(f"发现{typo_count}处可能错别字，请仔细检查。")
        else:
            score += 2
            feedback.append(f"发现{typo_count}处可能错别字，建议认真校对。")
        
        # 归一化到0-10分
        max_possible = 24  # 三项满分之和
        actual_score = min(10, score * 10 / max_possible)
        
        return actual_score, feedback
    
    def _grade_emotion(self, text, topic):
        """情感评分：情感表达、情感一致性、情感深度"""
        score = 0
        feedback = []
        
        # 使用情感分析器
        sentiment_result = self.sentiment_analyzer.analyze_emotional_intensity(text)
        
        # 1. 情感表达强度
        intensity = sentiment_result['emotional_intensity']
        if intensity > 0.6:
            score += 8
            feedback.append("情感表达强烈，感染力强。")
        elif intensity > 0.3:
            score += 5
            feedback.append("情感表达适中，可以进一步加强。")
        else:
            score += 3
            feedback.append("情感表达较为平淡，建议增加情感描写。")
        
        # 2. 情感一致性（检查情感词汇是否矛盾） - 简化版
        # 这里简单检查积极和消极词汇的比例差异
        pos_score = sentiment_result['positive_score']
        neg_score = sentiment_result['negative_score']
        
        if pos_score > 0 and neg_score > 0:
            # 既有积极又有消极词汇，可能情感复杂或矛盾
            if abs(pos_score - neg_score) > 2:
                # 一方明显占优，情感相对一致
                score += 6
                feedback.append("情感表达有层次，较为丰富。")
            else:
                # 两者接近，可能情感矛盾
                score += 4
                feedback.append("情感表达可能有一定矛盾，建议统一情感基调。")
        else:
            # 单一情感倾向
            score += 7
            feedback.append("情感基调统一，表达清晰。")
        
        # 3. 情感与主题匹配（如果有主题）
        if topic:
            # 简单检查主题情感倾向与文本情感是否匹配
            topic_sentiment = self.sentiment_analyzer.analyze_sentiment(topic)
            text_sentiment = sentiment_result['sentiment_label']
            
            if topic_sentiment['sentiment_label'] == text_sentiment:
                score += 6
                feedback.append("情感表达与主题要求匹配。")
            else:
                score += 3
                feedback.append("情感表达可能与主题要求不完全匹配，建议调整。")
        
        # 归一化到0-10分
        max_possible = 21  # 三项满分之和
        actual_score = min(10, score * 10 / max_possible)
        
        return actual_score, feedback
    
    def _check_typos(self, text):
        """简单错别字检查（基于常见错别字映射）"""
        # 这里实现一个非常简单的版本
        # 实际应用中需要使用更复杂的算法
        typo_count = 0
        
        for correct_word, wrong_forms in self.common_typos.items():
            for wrong in wrong_forms:
                # 简单字符串匹配（实际需要更精细）
                if wrong in text:
                    typo_count += 1
        
        return typo_count
    
    def _generate_overall_feedback(self, total_score, *feedbacks):
        """生成总体评价和改进建议"""
        overall = []
        
        # 根据总分给出评价
        if total_score >= 9:
            overall.append("优秀！作文在各方面都表现出色。")
        elif total_score >= 7:
            overall.append("良好！作文整体不错，仍有提升空间。")
        elif total_score >= 5:
            overall.append("中等！作文基本合格，需要在多个方面改进。")
        else:
            overall.append("需要努力！作文存在较多问题，建议认真修改。")
        
        # 汇总各维度建议
        all_feedback = []
        for fb_list in feedbacks:
            all_feedback.extend(fb_list)
        
        # 去重并限制数量
        unique_feedback = []
        seen = set()
        for fb in all_feedback:
            if fb not in seen:
                seen.add(fb)
                unique_feedback.append(fb)
        
        overall.append("具体改进建议：")
        overall.extend(unique_feedback[:5])  # 最多5条建议
        
        return overall


# 示例使用
if __name__ == "__main__":
    grader = EssayGrader()
    
    # 示例作文
    sample_essay = """
    今天，妈妈带我去公园玩。公园里有很多美丽的花。
    我看到红色的花，黄色的花，还有紫色的花。花儿很香。
    我在公园里跑了一会儿，玩得很开心。最后，我们回家了。
    今天真是快乐的一天！
    """
    
    print("=== 作文批改示例 ===")
    print(f"作文内容：\n{sample_essay}\n")
    
    result = grader.grade_essay(sample_essay, topic="快乐的一天")
    
    print(f"总分：{result['total_score']}/10")
    print("\n各维度得分：")
    for dim, score in result['dimension_scores'].items():
        print(f"  {dim}: {score}/10")
    
    print("\n反馈意见：")
    for category, feedback_list in result['feedback'].items():
        if feedback_list:
            print(f"\n{category}:")
            if isinstance(feedback_list, list):
                for item in feedback_list:
                    print(f"  - {item}")
            else:
                print(f"  {feedback_list}")