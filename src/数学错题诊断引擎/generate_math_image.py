"""
生成数学题目图片示例
"""
from PIL import Image, ImageDraw, ImageFont
import os

def create_math_problem_image(text, output_path="data/math_problem_clean.png"):
    # 创建白色背景图片
    width, height = 800, 200
    image = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(image)
    
    # 使用默认字体
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 24)
    except:
        font = ImageFont.load_default()
    
    # 绘制文本
    lines = text.split('\n')
    y = 20
    for line in lines:
        draw.text((20, y), line, fill='black', font=font)
        y += 30
    
    # 保存图片
    image.save(output_path)
    print(f"图片已生成: {output_path}")
    return output_path

if __name__ == "__main__":
    # 苏教版三年级数学题目示例
    problem_text = """一个长方形操场，长55米，宽35米。
小华沿操场跑一圈，跑了多少米？
（长方形周长公式：周长 = (长 + 宽) × 2）"""
    
    create_math_problem_image(problem_text)