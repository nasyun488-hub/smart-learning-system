"""
多模态学情分析引擎主程序
整合语音、视觉、文本三模态融合分析功能
"""
import os
import sys
import json
from pathlib import Path

# 添加当前目录到模块搜索路径
current_dir = Path(__file__).parent
sys.path.append(str(current_dir))

from voice_analysis import VoiceAnalyzer
from visual_analysis import VisualAnalyzer
from text_analysis import TextAnalyzer
from fusion_algorithm import MultimodalFusion
from data_generator import DemoDataGenerator


class MultimodalLearningAnalyzer:
    """
    多模态学情分析引擎
    """
    def __init__(self, data_dir="data"):
        """
        初始化分析引擎
        Args:
            data_dir: 数据目录路径
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # 初始化各模块
        self.voice_analyzer = VoiceAnalyzer()
        self.visual_analyzer = VisualAnalyzer()
        self.text_analyzer = TextAnalyzer(use_tfidf=True)
        self.fusion_algorithm = MultimodalFusion()
        
        # 数据生成器
        self.data_generator = DemoDataGenerator(str(self.data_dir))
        
        # 默认文件路径
        self.default_files = {
            "audio": self.data_dir / "sample_audio.wav",
            "visual": self.data_dir / "sample_face.jpg",
            "text": self.data_dir / "math_answer.json"
        }
    
    def ensure_demo_data(self):
        """确保演示数据存在"""
        if not self.default_files["audio"].exists():
            print("生成演示数据...")
            self.data_generator.generate_all_demo_data()
    
    def analyze_voice(self, audio_path=None):
        """
        分析语音模态
        Args:
            audio_path: 音频文件路径，默认为样本文件
        Returns:
            dict: 语音分析结果
        """
        if audio_path is None:
            audio_path = self.default_files["audio"]
        
        print(f"分析语音文件: {audio_path}")
        result = self.voice_analyzer.transcribe(str(audio_path))
        quality = self.voice_analyzer.analyze_speech_quality(str(audio_path))
        
        result["quality_metrics"] = quality
        return result
    
    def analyze_visual(self, image_path=None):
        """
        分析视觉模态
        Args:
            image_path: 图像文件路径，默认为样本文件
        Returns:
            dict: 视觉分析结果
        """
        if image_path is None:
            image_path = self.default_files["visual"]
        
        print(f"分析视觉文件: {image_path}")
        emotion_result = self.visual_analyzer.analyze_emotion(str(image_path))
        attention_result = self.visual_analyzer.analyze_attention_level(str(image_path))
        
        result = {**emotion_result, **attention_result}
        return result
    
    def analyze_text(self, text_data=None):
        """
        分析文本模态
        Args:
            text_data: 文本数据，可以是文件路径或字典
        Returns:
            dict: 文本分析结果
        """
        if text_data is None:
            text_data = self.default_files["text"]
        
        if isinstance(text_data, (str, Path)) and Path(text_data).exists():
            # 从文件加载
            with open(text_data, 'r', encoding='utf-8') as f:
                data = json.load(f)
            student_answer = data.get("student_answer", "")
            standard_answer = data.get("standard_answer", "")
            print(f"从文件加载文本数据: {text_data}")
        elif isinstance(text_data, dict):
            # 直接使用字典
            student_answer = text_data.get("student_answer", "")
            standard_answer = text_data.get("standard_answer", "")
            print("使用提供的文本数据")
        else:
            # 使用默认示例
            student_answer = "长方形的周长等于长加宽乘以二"
            standard_answer = "长方形周长公式：周长 = (长 + 宽) × 2"
            print("使用默认文本示例")
        
        print(f"学生答案: {student_answer}")
        print(f"标准答案: {standard_answer}")
        
        result = self.text_analyzer.calculate_similarity(student_answer, standard_answer)
        return result
    
    def multimodal_analysis(self, audio_path=None, image_path=None, text_data=None):
        """
        执行多模态综合分析
        Args:
            audio_path: 音频文件路径
            image_path: 图像文件路径
            text_data: 文本数据
        Returns:
            dict: 综合学情报告
        """
        print("=" * 60)
        print("开始多模态学情分析")
        print("=" * 60)
        
        # 确保数据存在
        self.ensure_demo_data()
        
        # 分析各模态
        print("\n1. 语音模态分析:")
        voice_result = self.analyze_voice(audio_path)
        print(f"   转录: {voice_result['transcription']}")
        print(f"   置信度: {voice_result['confidence']}")
        
        print("\n2. 视觉模态分析:")
        visual_result = self.analyze_visual(image_path)
        print(f"   情绪: {visual_result['emotion']}")
        print(f"   注意力评分: {visual_result['attention_score']}")
        
        print("\n3. 文本模态分析:")
        text_result = self.analyze_text(text_data)
        print(f"   相似度: {text_result['similarity_score']}")
        print(f"   掌握程度: {text_result['mastery_level']['level']}")
        
        # 融合分析
        print("\n4. 多模态融合分析:")
        report = self.fusion_algorithm.generate_learning_report(
            voice_result, visual_result, text_result
        )
        
        # 打印综合报告摘要
        engagement = report["overall_engagement"]
        efficiency = report["efficiency_assessment"]
        
        print(f"   综合注意力水平: {engagement['level']} (分数: {engagement['weighted_score']})")
        print(f"   干预策略: {engagement['intervention_strategy']}")
        print(f"   学习效率: {efficiency['score']}/10 ({efficiency['level']})")
        print(f"   检测到的问题: {len(report['issues_detected'])}个")
        
        if report["issues_detected"]:
            for i, issue in enumerate(report["issues_detected"], 1):
                print(f"     {i}. {issue}")
        
        print(f"   建议: {len(report['recommendations'])}条")
        for i, rec in enumerate(report["recommendations"], 1):
            print(f"     {i}. {rec}")
        
        return {
            "voice_analysis": voice_result,
            "visual_analysis": visual_result,
            "text_analysis": text_result,
            "multimodal_report": report
        }
    
    def save_report(self, analysis_results, output_path="multimodal_analysis_report.json"):
        """
        保存分析报告
        Args:
            analysis_results: 分析结果字典
            output_path: 输出文件路径
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(analysis_results, f, ensure_ascii=False, indent=2)
        
        print(f"\n分析报告已保存: {output_path}")
        return output_path
    
    def api_analyze_voice(self, audio_file):
        """API接口：语音分析"""
        return self.analyze_voice(audio_file)
    
    def api_analyze_visual(self, image_file):
        """API接口：视觉分析"""
        return self.analyze_visual(image_file)
    
    def api_analyze_text(self, student_answer, standard_answer):
        """API接口：文本分析"""
        text_data = {
            "student_answer": student_answer,
            "standard_answer": standard_answer
        }
        return self.analyze_text(text_data)
    
    def api_multimodal_analysis(self, audio_file=None, image_file=None, 
                               student_answer=None, standard_answer=None):
        """API接口：多模态分析"""
        text_data = None
        if student_answer is not None and standard_answer is not None:
            text_data = {"student_answer": student_answer, "standard_answer": standard_answer}
        
        return self.multimodal_analysis(audio_file, image_file, text_data)


    
    def analyze_reading_session(self, text_content=None, reading_time=None):

    
        """

    
        分析阅读会话
    

    
        Args:

    
            text_content: 阅读文本内容

    
            reading_time: 阅读用时（秒）
            

    
        Returns:

    
            dict: 阅读分析结果

    
        """

    
        # 简化实现：返回模拟数据

    
        if text_content is None:

    
            text_content = "小学生阅读材料示例：春天来了，万物复苏。"
        

    
        if reading_time is None:

    
            reading_time = 120  # 默认2分钟
        

    
        # 模拟分析结果

    
        result = {

    
            "reading_fluency": 0.85,

    
            "comprehension_score": 0.78,

    
            "attention_level": "良好",

    
            "recommendations": [

    
                "增加阅读材料难度",

    
                "加强重点词汇理解"

    
            ],

    
            "summary": f"阅读时长{reading_time}秒，理解度良好"

    
        }
        

    
        return result


def run_demo():
    """运行完整演示"""
    print("多模态学情分析引擎演示")
    print("=" * 60)
    
    # 创建分析器
    analyzer = MultimodalLearningAnalyzer("src/多模态学情分析引擎/data")
    
    # 生成演示数据
    analyzer.ensure_demo_data()
    
    # 运行多模态分析
    results = analyzer.multimodal_analysis()
    
    # 保存报告
    report_path = analyzer.save_report(
        results, 
        "src/多模态学情分析引擎/data/multimodal_analysis_report.json"
    )
    
    # 打印API使用示例
    print("\n" + "=" * 60)
    print("API接口示例:")
    print("=" * 60)
    
    print("""
1. 语音分析:
   result = analyzer.api_analyze_voice("path/to/audio.wav")
   
2. 视觉分析:
   result = analyzer.api_analyze_visual("path/to/image.jpg")
   
3. 文本分析:
   result = analyzer.api_analyze_text("学生答案", "标准答案")
   
4. 多模态分析:
   result = analyzer.api_multimodal_analysis(
       audio_file="path/to/audio.wav",
       image_file="path/to/image.jpg",
       student_answer="学生答案",
       standard_answer="标准答案"
   )
    """)
    
    return results


# 保持向后兼容的别名
MultimodalAnalyzer = MultimodalLearningAnalyzer

if __name__ == "__main__":
    # 运行演示
    results = run_demo()
    
    print("\n演示完成!")
    print(f"详细报告请查看: src/多模态学情分析引擎/data/multimodal_analysis_report.json")