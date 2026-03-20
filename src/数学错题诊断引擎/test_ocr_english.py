"""
测试OCR识别英文数学题目
"""
import sys
sys.path.append('.')
from ocr_module import MathOCR

ocr = MathOCR(lang='eng')  # 只使用英文

text = ocr.from_image_file("data/math_problem_english.png")
print("=== 识别结果 ===")
print(repr(text))
print("=== 原始文本 ===")
original = """A rectangular playground is 55 meters long 
and 35 meters wide. If Xiaohua runs around it once, 
how many meters does he run?
(Formula: Perimeter = (length + width) × 2)"""
print(repr(original))
print("=== 准确率评估 ===")
import difflib
similarity = difflib.SequenceMatcher(None, original, text).ratio()
print(f"相似度: {similarity:.2%}")
if similarity >= 0.8:
    print("✓ OCR识别准确率达标（≥80%）")
else:
    print("✗ OCR识别准确率未达标")
    print("差异分析:")
    for i, (o, t) in enumerate(zip(original.splitlines(), text.splitlines())):
        if o != t:
            print(f"行{i}: 原始: {o}")
            print(f"    识别: {t}")