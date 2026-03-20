#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文本理解模块
功能：分词、实体识别、关键句提取、中心思想概括
"""

import jieba
import jieba.posseg as pseg
import re
from collections import Counter
import json

class TextUnderstanding:
    """文本理解核心类"""
    
    def __init__(self, custom_dict_path=None):
        """初始化，可加载自定义词典"""
        if custom_dict_path:
            jieba.load_userdict(custom_dict_path)
        
        # 定义实体类型映射
        self.entity_map = {
            'nr': 'PERSON',      # 人名
            'ns': 'LOCATION',    # 地名
            'nt': 'ORGANIZATION', # 机构名
            'nz': 'OTHER_PROPER', # 其他专有名词
            't': 'TIME',         # 时间
        }
    
    def tokenize(self, text):
        """对文本进行分词"""
        return list(jieba.cut(text))
    
    def extract_entities(self, text):
        """提取命名实体（人物、地点、时间等）"""
        entities = {
            'PERSON': [],
            'LOCATION': [],
            'ORGANIZATION': [],
            'OTHER_PROPER': [],
            'TIME': [],
        }
        
        words = pseg.cut(text)
        for word, flag in words:
            if flag in self.entity_map:
                entity_type = self.entity_map[flag]
                if word not in entities[entity_type]:
                    entities[entity_type].append(word)
        
        # 过滤空列表
        return {k: v for k, v in entities.items() if v}
    
    def extract_key_sentences(self, text, n=3):
        """提取关键句子（基于句子长度和关键词频率）"""
        # 分句
        sentences = re.split(r'[。！？；\n]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return []
        
        # 计算每个句子的权重
        # 1. 统计全文词频
        all_words = []
        for sent in sentences:
            words = jieba.cut(sent)
            all_words.extend([w for w in words if len(w) > 1])  # 过滤单字
        
        word_freq = Counter(all_words)
        
        # 2. 计算句子得分
        sentence_scores = []
        for sent in sentences:
            words = list(jieba.cut(sent))
            
            # 得分因素：句子长度、包含高频词数量、包含实体数量
            length_score = min(len(sent) / 50, 1.0)  # 归一化
            
            # 高频词得分
            freq_words = [w for w in words if w in word_freq and word_freq[w] > 1]
            freq_score = min(len(freq_words) / 5, 1.0)
            
            # 实体得分
            entities = self.extract_entities(sent)
            entity_count = sum(len(v) for v in entities.values())
            entity_score = min(entity_count / 3, 1.0)
            
            total_score = 0.4 * length_score + 0.4 * freq_score + 0.2 * entity_score
            sentence_scores.append((sent, total_score))
        
        # 按得分排序，取前n个
        sorted_sentences = sorted(sentence_scores, key=lambda x: x[1], reverse=True)
        return [sent for sent, score in sorted_sentences[:n]]
    
    def summarize_main_idea(self, text, max_words=50):
        """概括中心思想（简化版，基于高频词和情感）"""
        # 提取高频名词和动词
        words = pseg.cut(text)
        content_words = []
        
        for word, flag in words:
            if flag.startswith('n') or flag.startswith('v'):  # 名词或动词
                if len(word) > 1:  # 过滤单字
                    content_words.append(word)
        
        if not content_words:
            return "无法提取中心思想"
        
        # 统计词频
        word_freq = Counter(content_words)
        top_words = [word for word, freq in word_freq.most_common(5)]
        
        # 简单模板生成
        # 根据文本长度判断类型
        if len(text) < 100:
            # 短文本，可能是诗歌或名言
            idea = f"本文表达了{top_words[0]}、{top_words[1]}等情感"
        else:
            # 较长文本
            # 提取实体
            entities = self.extract_entities(text)
            locations = entities.get('LOCATION', [])
            persons = entities.get('PERSON', [])
            
            if locations:
                idea = f"本文通过描写{locations[0]}的{top_words[0]}，展现了{top_words[1]}的主题"
            elif persons:
                idea = f"本文通过{persons[0]}的故事，表达了{top_words[0]}、{top_words[1]}的情感"
            else:
                idea = f"本文主要围绕{top_words[0]}、{top_words[1]}展开，表达了{top_words[2]}的中心思想"
        
        # 截断到指定长度
        if len(idea) > max_words:
            idea = idea[:max_words] + "..."
        
        return idea
    
    def analyze_text(self, text):
        """综合文本分析，返回所有结果"""
        return {
            'tokens': self.tokenize(text),
            'entities': self.extract_entities(text),
            'key_sentences': self.extract_key_sentences(text, n=3),
            'main_idea': self.summarize_main_idea(text)
        }


# 示例使用
if __name__ == "__main__":
    # 示例文本
    sample_text = """
    长城像一条巨龙，在崇山峻岭之间蜿蜒盘旋。它东起山海关，西到嘉峪关，全长一万多里。
    长城是古代劳动人民创造的伟大奇迹，展现了中华民族的智慧和力量。
    """
    
    analyzer = TextUnderstanding()
    result = analyzer.analyze_text(sample_text)
    
    print("=== 文本分析结果 ===")
    print(f"分词: {result['tokens'][:10]}...")  # 只显示前10个
    print(f"实体: {json.dumps(result['entities'], ensure_ascii=False, indent=2)}")
    print(f"关键句: {result['key_sentences']}")
    print(f"中心思想: {result['main_idea']}")