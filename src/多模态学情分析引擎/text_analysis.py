"""
文本分析模块 - 基于BERT（或TF-IDF）计算学生作答文本与标准答案的语义相似度
输出匹配得分及关键差异点
"""
import re
import jieba
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import warnings

class TextAnalyzer:
    def __init__(self, use_tfidf=True):
        """
        初始化文本分析器
        Args:
            use_tfidf: 是否使用TF-IDF（如果为False，则使用简单词重叠）
        """
        self.use_tfidf = use_tfidf
        if use_tfidf:
            self.vectorizer = TfidfVectorizer(tokenizer=self._tokenize_chinese)
        
    def _tokenize_chinese(self, text):
        """中文分词"""
        # 简单清洗
        text = re.sub(r'[^\w\s\u4e00-\u9fff]', '', text)
        # 使用结巴分词
        return list(jieba.cut(text))
    
    def calculate_similarity(self, student_answer, standard_answer):
        """
        计算两个文本的语义相似度
        Args:
            student_answer: 学生作答文本
            standard_answer: 标准答案文本
        Returns:
            dict: 相似度得分及分析
        """
        if self.use_tfidf:
            similarity, vectorized = self._tfidf_similarity(student_answer, standard_answer)
            method = "TF-IDF + 余弦相似度"
        else:
            similarity = self._word_overlap_similarity(student_answer, standard_answer)
            vectorized = None
            method = "词重叠率"
        
        # 分析关键差异
        differences = self._extract_differences(student_answer, standard_answer)
        
        # 评估掌握程度
        mastery_level = self._assess_mastery(similarity, differences)
        
        return {
            "similarity_score": round(similarity, 3),
            "method": method,
            "differences": differences,
            "mastery_level": mastery_level,
            "student_answer_length": len(student_answer),
            "standard_answer_length": len(standard_answer),
            "status": "success"
        }
    
    def _tfidf_similarity(self, text1, text2):
        """使用TF-IDF计算相似度"""
        try:
            # 拟合和转换
            tfidf_matrix = self.vectorizer.fit_transform([text1, text2])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            return similarity, tfidf_matrix
        except Exception as e:
            warnings.warn(f"TF-IDF计算失败: {e}，使用词重叠率")
            return self._word_overlap_similarity(text1, text2), None
    
    def _word_overlap_similarity(self, text1, text2):
        """计算词重叠相似度"""
        # 分词
        words1 = set(self._tokenize_chinese(text1))
        words2 = set(self._tokenize_chinese(text2))
        
        if not words1 and not words2:
            return 0.0
        
        # 计算Jaccard相似度
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        return intersection / union if union > 0 else 0.0
    
    def _extract_differences(self, student_answer, standard_answer):
        """提取关键差异点"""
        # 分词
        student_words = set(self._tokenize_chinese(student_answer))
        standard_words = set(self._tokenize_chinese(standard_answer))
        
        # 找出学生缺失的关键词
        missing_keywords = list(standard_words - student_words)
        # 找出学生多余或错误的关键词
        extra_keywords = list(student_words - standard_words)
        
        # 按重要性排序（简单的词频或长度）
        missing_keywords.sort(key=lambda x: len(x), reverse=True)
        extra_keywords.sort(key=lambda x: len(x), reverse=True)
        
        # 提取关键短语差异（考虑上下文）
        key_differences = []
        
        # 检查是否包含核心概念
        core_concepts = ["周长", "公式", "长方形", "长", "宽", "乘以", "等于"]
        missing_core = [concept for concept in core_concepts 
                       if concept in standard_answer and concept not in student_answer]
        
        if missing_core:
            key_differences.append(f"缺少核心概念: {', '.join(missing_core)}")
        
        # 检查是否有明显的错误概念
        error_patterns = [
            (r"长[加减]宽", "应使用加法而不是其他运算"),
            (r"乘以[^2]", "应乘以2而不是其他数值"),
            (r"周长.*面积", "混淆了周长和面积概念")
        ]
        
        for pattern, description in error_patterns:
            if re.search(pattern, student_answer):
                key_differences.append(f"概念错误: {description}")
        
        # 如果差异太多，进行总结
        if len(missing_keywords) > 5:
            missing_summary = f"缺失{len(missing_keywords)}个关键词，包括: {', '.join(missing_keywords[:5])}等"
            key_differences.append(missing_summary)
        elif missing_keywords:
            key_differences.append(f"缺失关键词: {', '.join(missing_keywords[:10])}")
        
        if len(extra_keywords) > 5:
            extra_summary = f"多余{len(extra_keywords)}个关键词，包括: {', '.join(extra_keywords[:5])}等"
            key_differences.append(extra_summary)
        elif extra_keywords:
            key_differences.append(f"多余或错误关键词: {', '.join(extra_keywords[:10])}")
        
        return key_differences
    
    def _assess_mastery(self, similarity, differences):
        """评估学生掌握程度"""
        if similarity >= 0.9:
            level = "优秀"
            feedback = "完全掌握知识点"
        elif similarity >= 0.7:
            level = "良好"
            feedback = "基本掌握，有细微差距"
        elif similarity >= 0.5:
            level = "一般"
            feedback = "部分掌握，需要改进"
        else:
            level = "不足"
            feedback = "需要重点辅导"
        
        # 根据差异数量调整
        if len(differences) > 3:
            level = "不足" if level != "不足" else level
            feedback += "，存在多个概念差异"
        
        return {
            "level": level,
            "feedback": feedback,
            "similarity_threshold": similarity
        }
    
    def analyze_writing_quality(self, text):
        """
        分析写作质量（适用于作文）
        Args:
            text: 学生作文文本
        Returns:
            dict: 写作质量评分
        """
        # 计算基本指标
        sentences = re.split(r'[。！？!?]', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        words = list(jieba.cut(text))
        
        metrics = {
            "字数": len(words),
            "句子数": len(sentences),
            "平均句长": len(words) / max(len(sentences), 1),
            "词汇丰富度": len(set(words)) / max(len(words), 1)
        }
        
        # 评分（简化版）
        score = min(10, metrics["字数"] / 50 + metrics["词汇丰富度"] * 5)
        
        return {
            "quality_score": round(score, 1),
            "metrics": {k: round(v, 2) for k, v in metrics.items()},
            "suggestions": self._get_writing_suggestions(metrics)
        }
    
    def _get_writing_suggestions(self, metrics):
        """根据指标给出写作建议"""
        suggestions = []
        
        if metrics["字数"] < 100:
            suggestions.append("建议扩充内容，增加细节描写")
        
        if metrics["平均句长"] > 20:
            suggestions.append("句子过长，建议拆分复杂句")
        elif metrics["平均句长"] < 10:
            suggestions.append("句子过短，建议使用连接词合并句子")
        
        if metrics["词汇丰富度"] < 0.3:
            suggestions.append("词汇重复较多，建议使用同义词替换")
        
        if not suggestions:
            suggestions.append("文章结构良好，继续保持")
        
        return suggestions


def test_text_analysis():
    """测试文本分析模块"""
    analyzer = TextAnalyzer(use_tfidf=True)
    
    # 测试相似度计算
    student_answer = "长方形的周长等于长加宽乘以二"
    standard_answer = "长方形周长公式：周长 = (长 + 宽) × 2"
    
    result = analyzer.calculate_similarity(student_answer, standard_answer)
    
    print("文本相似度分析结果:")
    print(f"  相似度得分: {result['similarity_score']}")
    print(f"  计算方法: {result['method']}")
    print(f"  掌握程度: {result['mastery_level']['level']}")
    print(f"  反馈: {result['mastery_level']['feedback']}")
    print("  关键差异:")
    for i, diff in enumerate(result['differences'], 1):
        print(f"    {i}. {diff}")
    
    # 测试写作质量分析
    essay = "今天天气很好，我和朋友去公园玩。公园里有很多花，我们很开心。"
    quality = analyzer.analyze_writing_quality(essay)
    
    print("\n写作质量分析:")
    print(f"  质量评分: {quality['quality_score']}/10")
    print("  指标:")
    for key, value in quality['metrics'].items():
        print(f"    {key}: {value}")
    print("  建议:")
    for i, suggestion in enumerate(quality['suggestions'], 1):
        print(f"    {i}. {suggestion}")
    
    return result, quality


if __name__ == "__main__":
    test_text_analysis()