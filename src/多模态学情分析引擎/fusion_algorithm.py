"""
多模态融合算法 - 按照架构设计中的多模态注意力融合公式
加权整合语音、视觉、文本三个模态的分析结果
生成综合学情评估报告
"""
import numpy as np

class MultimodalFusion:
    def __init__(self, 
                 voice_weight=None, 
                 visual_weight=None, 
                 text_weight=None,
                 task_type="general"):
        """
        初始化融合算法
        Args:
            voice_weight: 语音模态权重，如果为None则根据任务类型自动计算
            visual_weight: 视觉模态权重，如果为None则根据任务类型自动计算
            text_weight: 文本模态权重，如果为None则根据任务类型自动计算
            task_type: 任务类型，支持"reading"(朗读)、"writing"(写作)、"calculation"(计算)、"general"(通用)
        """
        self.task_type = task_type
        
        # 如果提供了具体权重，使用提供的权重
        if voice_weight is not None and visual_weight is not None and text_weight is not None:
            self.voice_weight = voice_weight
            self.visual_weight = visual_weight
            self.text_weight = text_weight
        else:
            # 根据任务类型自动分配权重
            self._set_weights_by_task(task_type)
        
        # 验证权重和为1
        total = self.voice_weight + self.visual_weight + self.text_weight
        if abs(total - 1.0) > 0.01:
            raise ValueError(f"权重和应为1.0，当前为{total}")
    
    def _set_weights_by_task(self, task_type):
        """根据任务类型设置权重"""
        weight_profiles = {
            "reading": {"voice": 0.6, "visual": 0.3, "text": 0.1},  # 朗读任务：语音最重要
            "writing": {"voice": 0.1, "visual": 0.3, "text": 0.6},  # 写作任务：文本最重要
            "calculation": {"voice": 0.2, "visual": 0.3, "text": 0.5},  # 计算任务：文本和视觉重要
            "general": {"voice": 0.4, "visual": 0.4, "text": 0.2}  # 通用任务：均衡权重
        }
        
        profile = weight_profiles.get(task_type, weight_profiles["general"])
        self.voice_weight = profile["voice"]
        self.visual_weight = profile["visual"]
        self.text_weight = profile["text"]
    
    def calculate_engagement(self, voice_confidence, face_focus_score, answer_accuracy):
        """
        融合语音、视觉、文本三模态注意力评分
        输入:
            voice_confidence: 语音置信度 (0-1)
            face_focus_score: 面部专注度 (0-1)
            answer_accuracy: 答案准确度 (0-1)
        输出: engagement_level (Low/Medium/High), intervention_strategy, weighted_score
        """
        # 计算加权分数
        weighted_score = (self.voice_weight * voice_confidence + 
                         self.visual_weight * face_focus_score + 
                         self.text_weight * answer_accuracy)
        
        # 三级注意力分类
        if weighted_score < 0.4:
            engagement_level = "Low"
            intervention_strategy = "触发数字人弹窗提醒 + 降低题目难度"
        elif weighted_score < 0.7:
            engagement_level = "Medium"
            intervention_strategy = "增加互动元素（如语音鼓励）"
        else:
            engagement_level = "High"
            intervention_strategy = "继续当前任务，可适当提高挑战性"
        
        return engagement_level, intervention_strategy, round(weighted_score, 3)
    
    def generate_learning_report(self, voice_analysis, visual_analysis, text_analysis):
        """
        生成综合学情评估报告
        Args:
            voice_analysis: 语音分析结果字典
            visual_analysis: 视觉分析结果字典
            text_analysis: 文本分析结果字典
        Returns:
            dict: 综合学情报告
        """
        # 提取关键指标
        voice_confidence = voice_analysis.get("confidence", 0.5)
        visual_attention = visual_analysis.get("attention_score", 0.5)
        text_similarity = text_analysis.get("similarity_score", 0.5)
        
        # 计算注意力水平
        engagement_level, intervention_strategy, weighted_score = self.calculate_engagement(
            voice_confidence, visual_attention, text_similarity
        )
        
        # 各模态贡献度分析
        voice_contribution = self.voice_weight * voice_confidence
        visual_contribution = self.visual_weight * visual_attention
        text_contribution = self.text_weight * text_similarity
        
        # 识别潜在问题
        issues = self._identify_issues(voice_analysis, visual_analysis, text_analysis)
        
        # 生成个性化建议
        recommendations = self._generate_recommendations(
            voice_analysis, visual_analysis, text_analysis, engagement_level
        )
        
        # 学习效率评估
        efficiency_score = self._calculate_efficiency_score(
            voice_confidence, visual_attention, text_similarity
        )
        
        # 综合报告
        report = {
            "overall_engagement": {
                "level": engagement_level,
                "weighted_score": weighted_score,
                "intervention_strategy": intervention_strategy
            },
            "modal_contributions": {
                "voice": round(voice_contribution, 3),
                "visual": round(visual_contribution, 3),
                "text": round(text_contribution, 3),
                "total": round(voice_contribution + visual_contribution + text_contribution, 3)
            },
            "modal_scores": {
                "voice_confidence": round(voice_confidence, 3),
                "visual_attention": round(visual_attention, 3),
                "text_similarity": round(text_similarity, 3)
            },
            "issues_detected": issues,
            "recommendations": recommendations,
            "efficiency_assessment": {
                "score": round(efficiency_score, 1),
                "level": "高" if efficiency_score >= 8 else "中" if efficiency_score >= 6 else "低",
                "description": self._get_efficiency_description(efficiency_score)
            },
            "metadata": {
                "weights": {
                    "voice": self.voice_weight,
                    "visual": self.visual_weight,
                    "text": self.text_weight
                },
                "timestamp": "2026-02-15 11:17:00",
                "student_id": "STU_003",
                "task_id": "MATH_003_001"
            }
        }
        
        return report
    
    def _identify_issues(self, voice_analysis, visual_analysis, text_analysis):
        """识别潜在学习问题"""
        issues = []
        
        # 语音问题
        if voice_analysis.get("confidence", 0) < 0.6:
            issues.append("语音识别置信度低，可能存在发音不清或环境噪音")
        
        if "speech_rate" in voice_analysis.get("quality", {}):
            rate = voice_analysis["quality"]["speech_rate"]
            if rate < 120:
                issues.append("语速偏慢，可能存在犹豫或不熟悉")
            elif rate > 180:
                issues.append("语速过快，可能存在紧张或急于完成")
        
        # 视觉问题
        emotion = visual_analysis.get("emotion", "中性")
        if emotion in ["困惑", "分心"]:
            issues.append(f"面部表情显示{emotion}，注意力可能不集中")
        
        attention = visual_analysis.get("attention_score", 0.5)
        if attention < 0.4:
            issues.append("注意力水平较低，建议调整学习环境")
        
        # 文本问题
        similarity = text_analysis.get("similarity_score", 0.5)
        if similarity < 0.5:
            issues.append("答案与标准差异较大，可能存在概念误解")
        
        differences = text_analysis.get("differences", [])
        if len(differences) > 3:
            issues.append(f"存在{len(differences)}处关键差异，需要重点讲解")
        
        if not issues:
            issues.append("未发现明显问题，学习状态良好")
        
        return issues
    
    def _generate_recommendations(self, voice_analysis, visual_analysis, text_analysis, engagement_level):
        """生成个性化学习建议"""
        recommendations = []
        
        # 基于注意力水平的通用建议
        if engagement_level == "Low":
            recommendations.append("立即休息5分钟，调整状态后再继续")
            recommendations.append("将任务分解为更小步骤，降低认知负荷")
        elif engagement_level == "Medium":
            recommendations.append("增加互动元素，如语音反馈或动画提示")
            recommendations.append("设置短期目标，完成后给予奖励")
        
        # 语音相关建议
        if voice_analysis.get("confidence", 0) < 0.7:
            recommendations.append("建议在安静环境下练习发音，使用麦克风")
        
        # 视觉相关建议
        emotion = visual_analysis.get("emotion", "中性")
        if emotion == "困惑":
            recommendations.append("遇到困难时及时提问，不要长时间纠结")
        elif emotion == "分心":
            recommendations.append("减少桌面杂物，关闭无关电子设备")
        
        # 文本相关建议
        similarity = text_analysis.get("similarity_score", 0.5)
        if similarity < 0.7:
            recommendations.append("重点复习核心概念，完成针对性练习")
        
        # 确保至少有一条建议
        if not recommendations:
            recommendations.append("继续保持当前学习节奏，定期复习巩固")
        
        return recommendations
    
    def _calculate_efficiency_score(self, voice_confidence, visual_attention, text_similarity):
        """计算学习效率评分（0-10）"""
        # 基础效率公式
        base_score = (voice_confidence * 3 + visual_attention * 4 + text_similarity * 3) / 10 * 10
        
        # 引入协同效应：三个模态都高时给予额外加分
        synergy = 1.0
        if voice_confidence > 0.7 and visual_attention > 0.7 and text_similarity > 0.7:
            synergy = 1.1
        elif voice_confidence < 0.4 or visual_attention < 0.4 or text_similarity < 0.4:
            synergy = 0.9
        
        final_score = min(10, base_score * synergy)
        return final_score
    
    def _get_efficiency_description(self, score):
        """根据效率评分返回描述"""
        if score >= 9:
            return "学习效率极高，充分利用了多种感官通道"
        elif score >= 7:
            return "学习效率良好，各模态协同较好"
        elif score >= 5:
            return "学习效率一般，有提升空间"
        else:
            return "学习效率较低，建议调整学习策略"


def test_fusion_algorithm():
    """测试融合算法"""
    fusion = MultimodalFusion(voice_weight=0.4, visual_weight=0.4, text_weight=0.2)
    
    # 测试注意力计算
    print("测试注意力融合计算:")
    test_cases = [
        (0.8, 0.9, 0.95),  # 高分
        (0.5, 0.6, 0.7),   # 中分
        (0.2, 0.3, 0.4)    # 低分
    ]
    
    for vc, fa, aa in test_cases:
        level, strategy, score = fusion.calculate_engagement(vc, fa, aa)
        print(f"  语音置信度{vc}, 视觉专注度{fa}, 文本准确度{aa}")
        print(f"  → 注意力水平: {level}, 加权分数: {score}")
        print(f"  → 干预策略: {strategy}")
        print()
    
    # 测试综合报告生成
    print("测试综合报告生成:")
    voice_data = {"confidence": 0.85, "transcription": "测试语音", "quality": {"speech_rate": 150}}
    visual_data = {"emotion": "专注", "attention_score": 0.88, "confidence": 0.9}
    text_data = {"similarity_score": 0.92, "differences": ["缺少一个标点符号"]}
    
    report = fusion.generate_learning_report(voice_data, visual_data, text_data)
    
    print(f"  整体注意力水平: {report['overall_engagement']['level']}")
    print(f"  加权分数: {report['overall_engagement']['weighted_score']}")
    print(f"  模态贡献度: {report['modal_contributions']}")
    print(f"  检测到的问题: {report['issues_detected']}")
    print(f"  学习效率评分: {report['efficiency_assessment']['score']}/10")
    
    return report


if __name__ == "__main__":
    test_fusion_algorithm()