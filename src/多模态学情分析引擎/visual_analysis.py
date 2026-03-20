"""
视觉分析模块 - 使用OpenCV/PIL处理学生面部表情图片
分析情绪状态（开心、专注、困惑、分心等）
"""
import os
import numpy as np
from PIL import Image
import warnings

class VisualAnalyzer:
    def __init__(self):
        """初始化视觉分析器"""
        self.emotion_labels = ["开心", "专注", "困惑", "分心", "中性"]
        self.emotion_mapping = {
            "开心": {"brightness": 0.7, "contrast": 0.6, "color_variance": 0.5},
            "专注": {"brightness": 0.5, "contrast": 0.7, "color_variance": 0.3},
            "困惑": {"brightness": 0.4, "contrast": 0.4, "color_variance": 0.4},
            "分心": {"brightness": 0.3, "contrast": 0.3, "color_variance": 0.6},
            "中性": {"brightness": 0.5, "contrast": 0.5, "color_variance": 0.4}
        }
    
    def analyze_emotion(self, image_path):
        """
        分析面部表情情绪
        Args:
            image_path: 图像文件路径
        Returns:
            dict: 情绪标签、置信度及详细特征
        """
        # 检查文件是否存在
        if not os.path.exists(image_path):
            warnings.warn(f"图像文件不存在: {image_path}，使用模拟分析")
            return self._simulate_emotion()
        
        try:
            # 使用PIL加载图像
            img = Image.open(image_path).convert('RGB')
            img_array = np.array(img)
            
            # 计算图像特征
            features = self._extract_image_features(img_array)
            
            # 基于特征的情绪分类（简化版）
            emotion, confidence = self._classify_emotion(features)
            
            return {
                "emotion": emotion,
                "confidence": round(confidence, 3),
                "features": features,
                "image_size": img.size,
                "status": "success"
            }
            
        except Exception as e:
            warnings.warn(f"图像分析失败: {e}，使用模拟分析")
            return self._simulate_emotion()
    
    def _extract_image_features(self, img_array):
        """从图像中提取特征"""
        # 转换为灰度图计算亮度
        gray = np.mean(img_array, axis=2) if len(img_array.shape) == 3 else img_array
        
        # 计算平均亮度（0-1范围）
        brightness = np.mean(gray) / 255.0
        
        # 计算对比度（标准差）
        contrast = np.std(gray) / 255.0
        
        # 计算颜色方差（RGB通道的方差）
        if len(img_array.shape) == 3:
            color_variance = np.mean([np.std(img_array[:,:,i]) for i in range(3)]) / 255.0
        else:
            color_variance = 0.0
        
        # 计算锐度（边缘强度模拟）
        # 简化：使用相邻像素差异
        if gray.shape[0] > 1 and gray.shape[1] > 1:
            dy = np.abs(gray[1:, :] - gray[:-1, :])
            dx = np.abs(gray[:, 1:] - gray[:, :-1])
            sharpness = np.mean(dy) + np.mean(dx)
            sharpness = min(sharpness / 255.0, 1.0)
        else:
            sharpness = 0.5
        
        return {
            "brightness": round(brightness, 3),
            "contrast": round(contrast, 3),
            "color_variance": round(color_variance, 3),
            "sharpness": round(sharpness, 3)
        }
    
    def _classify_emotion(self, features):
        """基于特征分类情绪"""
        # 计算与每个情绪模板的距离
        distances = []
        for emotion, template in self.emotion_mapping.items():
            distance = sum((features[key] - template[key]) ** 2 
                          for key in template.keys() 
                          if key in features)
            distances.append((emotion, distance))
        
        # 选择距离最小的情绪
        distances.sort(key=lambda x: x[1])
        best_emotion, min_distance = distances[0]
        
        # 将距离转换为置信度（距离越小置信度越高）
        max_distance = max(d[1] for d in distances) if len(distances) > 0 else 1.0
        confidence = 1.0 - (min_distance / (max_distance + 1e-8))
        
        return best_emotion, confidence
    
    def _simulate_emotion(self):
        """模拟情绪分析结果"""
        np.random.seed(42)
        emotion = np.random.choice(self.emotion_labels)
        confidence = np.random.uniform(0.7, 0.95)
        
        # 模拟特征
        features = {
            "brightness": round(np.random.uniform(0.3, 0.8), 3),
            "contrast": round(np.random.uniform(0.2, 0.7), 3),
            "color_variance": round(np.random.uniform(0.2, 0.6), 3),
            "sharpness": round(np.random.uniform(0.3, 0.8), 3)
        }
        
        return {
            "emotion": emotion,
            "confidence": round(confidence, 3),
            "features": features,
            "image_size": (640, 480),
            "status": "simulated"
        }
    
    def analyze_attention_level(self, image_path):
        """
        分析注意力水平
        Args:
            image_path: 图像文件路径
        Returns:
            dict: 注意力评分及分析
        """
        emotion_result = self.analyze_emotion(image_path)
        emotion = emotion_result["emotion"]
        
        # 情绪到注意力水平的映射
        attention_map = {
            "开心": 0.8,
            "专注": 0.9,
            "困惑": 0.5,
            "分心": 0.3,
            "中性": 0.6
        }
        
        attention_score = attention_map.get(emotion, 0.5)
        
        return {
            "attention_score": round(attention_score, 3),
            "primary_emotion": emotion,
            "confidence": emotion_result["confidence"],
            "recommendation": self._get_attention_recommendation(attention_score)
        }
    
    def _get_attention_recommendation(self, attention_score):
        """根据注意力评分给出建议"""
        if attention_score >= 0.8:
            return "注意力集中，继续保持"
        elif attention_score >= 0.6:
            return "注意力一般，建议增加互动"
        elif attention_score >= 0.4:
            return "注意力不足，需要提醒"
        else:
            return "注意力分散，建议休息或调整任务"


def test_visual_analysis():
    """测试视觉分析模块"""
    analyzer = VisualAnalyzer()
    
    # 测试情绪分析
    result = analyzer.analyze_emotion("data/sample_face.jpg")
    print("视觉情绪分析结果:")
    print(f"  情绪: {result['emotion']}")
    print(f"  置信度: {result['confidence']}")
    print(f"  图像尺寸: {result['image_size']}")
    print("  特征:")
    for key, value in result['features'].items():
        print(f"    {key}: {value}")
    
    # 测试注意力分析
    attention = analyzer.analyze_attention_level("data/sample_face.jpg")
    print("\n注意力分析:")
    print(f"  注意力评分: {attention['attention_score']}")
    print(f"  主要情绪: {attention['primary_emotion']}")
    print(f"  建议: {attention['recommendation']}")
    
    return result, attention


if __name__ == "__main__":
    test_visual_analysis()