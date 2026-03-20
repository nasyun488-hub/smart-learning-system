"""
OCR识别模块
功能：从数学题目图片中提取文本
依赖：pytesseract, Pillow
"""
import pytesseract
from PIL import Image
import requests
import io
import os

class MathOCR:
    def __init__(self, lang='eng+chi_sim', confidence_threshold_chinese=0.75):
        """
        初始化OCR引擎
        :param lang: 语言参数，默认英文+简体中文
        :param confidence_threshold_chinese: 中文识别置信度阈值，默认0.75
        """
        self.lang = lang
        self.confidence_threshold_chinese = confidence_threshold_chinese
    
    def from_image_file(self, image_path):
        """
        从本地图片文件识别文本
        :param image_path: 图片文件路径
        :return: 识别出的文本字符串
        """
        try:
            image = Image.open(image_path)
            
            # 使用image_to_data获取详细信息，包括置信度
            data = pytesseract.image_to_data(image, lang=self.lang, output_type=pytesseract.Output.DICT)
            
            # 过滤低置信度的文本（特别是中文）
            filtered_texts = []
            for i in range(len(data['text'])):
                text = data['text'][i].strip()
                if text:  # 非空文本
                    conf = float(data['conf'][i]) if data['conf'][i] else 0
                    # 如果是中文文本或包含中文字符，应用中文阈值
                    has_chinese = any('\u4e00' <= char <= '\u9fff' for char in text)
                    threshold = self.confidence_threshold_chinese if has_chinese else 10  # 英文使用低阈值10
                    
                    if conf >= threshold or conf == -1:  # -1表示无置信度信息
                        filtered_texts.append(text)
            
            # 组合过滤后的文本
            text = ' '.join(filtered_texts)
            return text.strip()
        except Exception as e:
            print(f"OCR识别失败: {e}")
            # 回退到简单方法
            try:
                text = pytesseract.image_to_string(image, lang=self.lang)
                return text.strip()
            except:
                return ""
    
    def from_image_url(self, image_url):
        """
        从网络图片URL识别文本
        :param image_url: 图片URL
        :return: 识别出的文本字符串
        """
        try:
            response = requests.get(image_url, timeout=10)
            image = Image.open(io.BytesIO(response.content))
            text = pytesseract.image_to_string(image, lang=self.lang)
            return text.strip()
        except Exception as e:
            print(f"从URL识别失败: {e}")
            return ""
    
    def from_pil_image(self, image):
        """
        从PIL Image对象识别文本
        :param image: PIL Image对象
        :return: 识别出的文本字符串
        """
        try:
            text = pytesseract.image_to_string(image, lang=self.lang)
            return text.strip()
        except Exception as e:
            print(f"PIL图像识别失败: {e}")
            return ""

# 示例使用
if __name__ == "__main__":
    ocr = MathOCR()
    
    # 测试本地图片
    if os.path.exists("data/example_math_problem.png"):
        text = ocr.from_image_file("data/example_math_problem.png")
        print("识别结果:")
        print(text)
    else:
        print("示例图片不存在，请先下载")
        
        # 或者使用示例URL
        test_url = "https://preview.21cnjy.com/files/2024/01/d5/d58bee49d652e7db6476561077001652.png"
        print(f"尝试从URL识别: {test_url}")
        text = ocr.from_image_url(test_url)
        print("识别结果:")
        print(text)