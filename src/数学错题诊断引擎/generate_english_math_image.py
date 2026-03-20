"""
生成英文数学题目图片示例
"""
from PIL import Image, ImageDraw, ImageFont
import os

def create_english_math_image(text, output_path="data/math_problem_english.png"):
    # 创建白色背景图片
    width, height = 800, 200
    image = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(image)
    
    # 使用默认字体，加大字号
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 28)
    except:
        font = ImageFont.load_default()
    
    # 绘制文本
    lines = text.split('\n')
    y = 30
    for line in lines:
        draw.text((30, y), line, fill='black', font=font)
        y += 35
    
    # 保存图片
    image.save(output_path)
    print(f"图片已生成: {output_path}")
    return output_path

if __name__ == "__main__":
    # 英文数学题目示例
    problem_text = """A rectangular playground is 55 meters long 
and 35 meters wide. If Xiaohua runs around it once, 
how many meters does he run?
(Formula: Perimeter = (length + width) × 2)"""
    
    create_english_math_image(problem_text)