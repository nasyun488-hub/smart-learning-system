"""
模拟数据生成模块 - 创建用于演示的音频、视觉、文本数据
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import json

class DemoDataGenerator:
    def __init__(self, data_dir="data"):
        """
        初始化数据生成器
        Args:
            data_dir: 数据目录路径
        """
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
    
    def generate_audio_demo_files(self):
        """生成模拟音频文件（实际为空文件，仅用于演示）"""
        audio_files = []
        
        # 创建模拟音频文件路径
        demo_audio = os.path.join(self.data_dir, "sample_audio.wav")
        # 实际不生成.wav文件，只是创建空文件作为占位符
        with open(demo_audio, 'w') as f:
            f.write("模拟音频文件 - 实际实现应包含真实音频数据")
        
        audio_files.append(demo_audio)
        
        # 创建音频元数据
        audio_metadata = {
            "format": "WAV",
            "sample_rate": 16000,
            "duration_seconds": 5.2,
            "channels": 1,
            "description": "学生朗读数学题答案的录音",
            "transcription": "长方形的周长等于长加宽乘以二"
        }
        
        metadata_path = os.path.join(self.data_dir, "audio_metadata.json")
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(audio_metadata, f, ensure_ascii=False, indent=2)
        
        return audio_files
    
    def generate_visual_demo_files(self):
        """生成模拟面部表情图像"""
        image_files = []
        
        # 生成不同情绪的示例图像
        emotions = ["开心", "专注", "困惑", "分心"]
        
        for emotion in emotions:
            img = self._create_emotion_image(emotion)
            img_path = os.path.join(self.data_dir, f"face_{emotion}.png")
            img.save(img_path)
            image_files.append(img_path)
        
        # 创建一个默认样本
        default_img = self._create_emotion_image("专注")
        default_path = os.path.join(self.data_dir, "sample_face.jpg")
        default_img.save(default_path)
        image_files.append(default_path)
        
        # 创建视觉元数据
        visual_metadata = {
            "image_size": (400, 300),
            "emotion_labels": emotions,
            "description": "学生在线学习时的面部表情截图"
        }
        
        metadata_path = os.path.join(self.data_dir, "visual_metadata.json")
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(visual_metadata, f, ensure_ascii=False, indent=2)
        
        return image_files
    
    def _create_emotion_image(self, emotion):
        """创建不同情绪的表情图像"""
        # 创建空白图像
        img = Image.new('RGB', (400, 300), color=(240, 240, 240))
        draw = ImageDraw.Draw(img)
        
        # 根据情绪设置不同颜色和表情
        color_map = {
            "开心": (255, 223, 186),  # 浅橙色
            "专注": (186, 225, 255),  # 浅蓝色
            "困惑": (255, 255, 186),  # 浅黄色
            "分心": (230, 230, 230)   # 浅灰色
        }
        
        bg_color = color_map.get(emotion, (240, 240, 240))
        img = Image.new('RGB', (400, 300), color=bg_color)
        draw = ImageDraw.Draw(img)
        
        # 绘制面部轮廓
        face_color = (255, 229, 204)  # 肤色
        draw.ellipse([100, 50, 300, 250], fill=face_color, outline=(200, 150, 100), width=2)
        
        # 眼睛
        eye_y = 120
        if emotion == "开心":
            # 笑眼
            draw.arc([140, 110, 180, 130], start=0, end=180, fill=(0, 0, 0), width=3)
            draw.arc([220, 110, 260, 130], start=0, end=180, fill=(0, 0, 0), width=3)
        elif emotion == "专注":
            # 圆眼
            draw.ellipse([150, 110, 170, 130], fill=(0, 0, 0))
            draw.ellipse([230, 110, 250, 130], fill=(0, 0, 0))
        elif emotion == "困惑":
            # 斜眼
            draw.line([150, 115, 170, 125], fill=(0, 0, 0), width=3)
            draw.line([230, 115, 250, 125], fill=(0, 0, 0), width=3)
        else:  # 分心
            # 分散的眼睛
            draw.ellipse([150, 115, 170, 125], fill=(0, 0, 0))
            draw.ellipse([230, 115, 250, 125], fill=(0, 0, 0))
            # 添加看向旁边的线条
            draw.line([170, 120, 190, 110], fill=(150, 150, 150), width=2)
        
        # 嘴巴
        mouth_y = 190
        if emotion == "开心":
            # 微笑
            draw.arc([170, 170, 230, 200], start=0, end=180, fill=(255, 0, 0), width=3)
        elif emotion == "专注":
            # 平嘴
            draw.line([180, 190, 220, 190], fill=(255, 0, 0), width=3)
        elif emotion == "困惑":
            # 撇嘴
            draw.arc([170, 180, 230, 210], start=180, end=360, fill=(255, 0, 0), width=3)
        else:  # 分心
            # 张嘴（分心）
            draw.ellipse([180, 185, 220, 205], fill=(255, 0, 0))
        
        # 添加情绪标签
        try:
            font = ImageFont.load_default()
            draw.text((160, 260), f"情绪: {emotion}", fill=(0, 0, 0), font=font)
        except:
            draw.text((160, 260), f"情绪: {emotion}", fill=(0, 0, 0))
        
        return img
    
    def generate_text_demo_files(self):
        """生成模拟文本数据"""
        text_files = []
        
        # 数学问题示例
        math_example = {
            "student_answer": "长方形的周长等于长加宽乘以二",
            "standard_answer": "长方形周长公式：周长 = (长 + 宽) × 2",
            "question": "一个长方形操场，长55米，宽35米。小华沿操场跑一圈，跑了多少米？",
            "subject": "数学",
            "grade": "三年级"
        }
        
        math_path = os.path.join(self.data_dir, "math_answer.json")
        with open(math_path, 'w', encoding='utf-8') as f:
            json.dump(math_example, f, ensure_ascii=False, indent=2)
        
        text_files.append(math_path)
        
        # 语文作文示例
        essay_example = {
            "title": "我的家乡",
            "content": "我的家乡在江南水乡，那里有小桥流水，还有古老的街道。春天的时候，桃花盛开，非常美丽。",
            "student_grade": "四年级",
            "word_count": 45
        }
        
        essay_path = os.path.join(self.data_dir, "chinese_essay.json")
        with open(essay_path, 'w', encoding='utf-8') as f:
            json.dump(essay_example, f, ensure_ascii=False, indent=2)
        
        text_files.append(essay_path)
        
        # 英语示例
        english_example = {
            "student_answer": "The perimeter of rectangle is length plus width times two.",
            "standard_answer": "The perimeter of a rectangle is calculated as (length + width) × 2.",
            "question": "What is the formula for calculating the perimeter of a rectangle?",
            "subject": "English",
            "grade": "Grade 4"
        }
        
        english_path = os.path.join(self.data_dir, "english_answer.json")
        with open(english_path, 'w', encoding='utf-8') as f:
            json.dump(english_example, f, ensure_ascii=False, indent=2)
        
        text_files.append(english_path)
        
        return text_files
    
    def generate_all_demo_data(self):
        """生成所有演示数据"""
        print("生成演示数据...")
        
        audio_files = self.generate_audio_demo_files()
        print(f"  生成音频文件: {len(audio_files)}个")
        
        visual_files = self.generate_visual_demo_files()
        print(f"  生成视觉文件: {len(visual_files)}个")
        
        text_files = self.generate_text_demo_files()
        print(f"  生成文本文件: {len(text_files)}个")
        
        # 创建数据清单
        manifest = {
            "audio_files": [os.path.basename(f) for f in audio_files],
            "visual_files": [os.path.basename(f) for f in visual_files],
            "text_files": [os.path.basename(f) for f in text_files],
            "total_files": len(audio_files) + len(visual_files) + len(text_files)
        }
        
        manifest_path = os.path.join(self.data_dir, "data_manifest.json")
        with open(manifest_path, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
        
        print(f"  数据清单已保存: {manifest_path}")
        
        return {
            "audio": audio_files,
            "visual": visual_files,
            "text": text_files,
            "manifest": manifest_path
        }


def test_data_generator():
    """测试数据生成器"""
    generator = DemoDataGenerator("src/多模态学情分析引擎/data")
    
    # 生成所有数据
    data = generator.generate_all_demo_data()
    
    # 验证文件存在
    print("\n生成的数据文件:")
    for category, files in data.items():
        if category != "manifest":
            print(f"  {category}:")
            for file_path in files:
                exists = os.path.exists(file_path)
                print(f"    {os.path.basename(file_path)}: {'✓' if exists else '✗'}")
    
    return data


if __name__ == "__main__":
    test_data_generator()