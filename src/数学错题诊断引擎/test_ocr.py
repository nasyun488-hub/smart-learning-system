"""
测试OCR识别模块
"""
import sys
sys.path.append('.')
from ocr_module import MathOCR

ocr = MathOCR(lang='eng+chi_sim')

# 测试生成的清晰图片
text = ocr.from_image_file("data/math_problem_clean.png")
print("=== 识别结果 ===")
print(text)
print("=== 原始文本 ===")
print("""一个长方形操场，长55米，宽35米。
小华沿操场跑一圈，跑了多少米？
（长方形周长公式：周长 = (长 + 宽) × 2）""")
print("=== 准确率评估 ===")
# 简单比较
import difflib
original = """一个长方形操场，长55米，宽35米。
小华沿操场跑一圈，跑了多少米？
（长方形周长公式：周长 = (长 + 宽) × 2）"""
similarity = difflib.SequenceMatcher(None, original, text).ratio()
print(f"相似度: {similarity:.2%}")
if similarity >= 0.8:
    print("✓ OCR识别准确率达标（≥80%）")
else:
    print("✗ OCR识别准确率未达标")