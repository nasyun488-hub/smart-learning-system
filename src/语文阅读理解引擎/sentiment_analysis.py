#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
情感分析模块
基于情感词典的方法，分析文本情感倾向（积极/消极/中性）及情感强度
"""

import jieba
import re
import math

class SentimentAnalyzer:
    """情感分析器"""
    
    def __init__(self, pos_dict=None, neg_dict=None):
        """初始化情感词典"""
        # 默认积极词汇
        self.default_pos_words = {
            '美丽', '漂亮', '好', '优秀', '精彩', '高兴', '快乐', '开心', '喜欢', '爱',
            '感动', '温暖', '温馨', '感人', '坚强', '乐观', '勇敢', '聪明', '智慧', '创造',
            '奇迹', '伟大', '自豪', '赞美', '热爱', '欣赏', '神奇', '积极', '励志', '感恩',
            '清澈', '自由', '富饶', '宝贵', '幸福', '成功', '胜利', '健康', '和谐', '和平'
        }
        
        # 默认消极词汇
        self.default_neg_words = {
            '坏', '糟糕', '差', '悲伤', '难过', '痛苦', '伤心', '讨厌', '恨', '愤怒',
            '生气', '害怕', '恐惧', '困难', '艰难', '磨难', '承受', '眼泪', '不幸', '失败',
            '危险', '问题', '错误', '缺点', '不足', '缺乏', '失去', '死亡', '病', '痛',
            '孤独', '寂寞', '绝望', '失望', '怀疑', '担心', '焦虑', '紧张', '压力'
        }
        
        # 程度副词权重
        self.degree_adverbs = {
            '极其': 2.0, '非常': 1.8, '很': 1.5, '相当': 1.3, '比较': 1.2,
            '稍微': 0.8, '有点': 0.7, '些许': 0.7, '略微': 0.7,
            '太': 1.6, '真': 1.4, '特别': 1.7, '格外': 1.6,
            '十分': 1.5, '极度': 2.0, '超': 1.8, '尤其': 1.6
        }
        
        # 否定词
        self.negation_words = {'不', '没', '没有', '无', '非', '未', '勿', '别'}
        
        # 使用自定义词典或默认词典
        self.pos_words = pos_dict if pos_dict else self.default_pos_words
        self.neg_words = neg_dict if neg_dict else self.default_neg_words
    
    def analyze_sentiment(self, text):
        """分析文本情感倾向"""
        # 分词
        words = list(jieba.cut(text))
        
        # 初始化情感得分
        pos_score = 0
        neg_score = 0
        word_count = len(words)
        
        # 扫描文本，计算情感得分
        for i, word in enumerate(words):
            # 检查是否是否定词
            is_negated = False
            if word in self.negation_words:
                # 影响后续词汇
                for j in range(i+1, min(i+3, len(words))):
                    if words[j] in self.pos_words or words[j] in self.neg_words:
                        is_negated = True
                        break
            
            # 检查程度副词
            degree = 1.0
            if word in self.degree_adverbs:
                degree = self.degree_adverbs[word]
                # 影响后续词汇
                for j in range(i+1, min(i+3, len(words))):
                    if words[j] in self.pos_words or words[j] in self.neg_words:
                        # 程度副词权重
                        break
            
            # 积极词汇
            if word in self.pos_words:
                if is_negated:
                    neg_score += 1.0 * degree
                else:
                    pos_score += 1.0 * degree
            
            # 消极词汇
            if word in self.neg_words:
                if is_negated:
                    pos_score += 1.0 * degree
                else:
                    neg_score += 1.0 * degree
        
        # 计算总得分
        total_score = pos_score - neg_score
        
        # 归一化到[-1, 1]
        if word_count > 0:
            normalized_score = total_score / (word_count * 0.5)  # 粗略归一化
            normalized_score = max(-1.0, min(1.0, normalized_score))
        else:
            normalized_score = 0
        
        # 确定情感标签（应用情感强度分类阈值）
        if normalized_score > 0.3:
            sentiment_label = "积极"
            confidence = (normalized_score + 1) / 2  # 映射到[0.5, 1]
        elif normalized_score < -0.3:
            sentiment_label = "消极"
            confidence = (1 - normalized_score) / 2  # 映射到[0.5, 1]
        else:
            sentiment_label = "中性"
            confidence = 1 - abs(normalized_score)  # 越接近0越可信
        
        # 确保置信度在合理范围
        confidence = max(0.0, min(1.0, confidence))
        
        return {
            'sentiment_label': sentiment_label,
            'sentiment_score': normalized_score,
            'confidence': round(confidence, 3),
            'positive_score': pos_score,
            'negative_score': neg_score,
            'word_count': word_count
        }
    
    def analyze_emotional_intensity(self, text):
        """分析情感强度（基于情感词汇密度和程度副词）"""
        sentiment_result = self.analyze_sentiment(text)
        
        # 计算情感词汇密度
        words = list(jieba.cut(text))
        emotional_words = [w for w in words if w in self.pos_words or w in self.neg_words]
        
        emotional_density = len(emotional_words) / max(1, len(words))
        
        # 程度副词强度
        degree_intensity = 0
        for word in words:
            if word in self.degree_adverbs:
                degree_intensity += self.degree_adverbs[word]
        
        # 综合强度 (0-1)
        intensity = min(1.0, emotional_density * 2 + degree_intensity * 0.1)
        
        # 强度级别
        if intensity > 0.7:
            intensity_level = "强烈"
        elif intensity > 0.4:
            intensity_level = "中等"
        elif intensity > 0.1:
            intensity_level = "轻微"
        else:
            intensity_level = "微弱"
        
        sentiment_result.update({
            'emotional_intensity': round(intensity, 3),
            'intensity_level': intensity_level,
            'emotional_density': round(emotional_density, 3)
        })
        
        return sentiment_result


# 示例使用
if __name__ == "__main__":
    # 示例文本
    sample_texts = [
        "这是一个非常美丽的地方，让人感到无比快乐和幸福。",
        "这件事情太糟糕了，我感到非常失望和难过。",
        "长城是古代劳动人民创造的伟大奇迹。",
        "他既不高兴也不难过，心情很平静。"
    ]
    
    analyzer = SentimentAnalyzer()
    
    print("=== 情感分析示例 ===")
    for i, text in enumerate(sample_texts):
        print(f"\n文本 {i+1}: {text}")
        result = analyzer.analyze_emotional_intensity(text)
        
        print(f"情感标签: {result['sentiment_label']}")
        print(f"情感得分: {result['sentiment_score']:.3f}")
        print(f"置信度: {result['confidence']:.3f}")
        print(f"情感强度: {result['intensity_level']} ({result['emotional_intensity']:.3f})")