"""
数学错题诊断引擎原型主程序
整合OCR识别、考点提取、知识图谱溯源、变式题生成四个模块
"""
import sys
import os

# 添加当前目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ocr_module import MathOCR
from knowledge_extraction import KnowledgeExtractor
from knowledge_graph import KnowledgeGraph
from variant_generation import VariantGenerator

class MathErrorDiagnosisEngine:
    def __init__(self):
        self.ocr = MathOCR(lang='eng')
        self.extractor = KnowledgeExtractor()
        self.knowledge_graph = KnowledgeGraph()
        self.variant_generator = VariantGenerator()
        
    def process_image(self, image_path):
        """
        处理数学题目图片的完整流程
        :param image_path: 图片文件路径
        :return: 处理结果字典
        """
        print("=" * 60)
        print("数学错题诊断引擎原型演示")
        print("=" * 60)
        
        # 1. OCR识别
        print("\n1. OCR识别模块")
        print(f"处理图片: {image_path}")
        text = self.ocr.from_image_file(image_path)
        print(f"识别结果:\n{text}")
        
        if not text.strip():
            print("警告: OCR识别失败，使用示例文本")
            # 使用示例文本
            text = """A rectangular playground is 55 meters long 
and 35 meters wide. If Xiaohua runs around it once, 
how many meters does he run?
(Formula: Perimeter = (length + width) × 2)"""
            print(f"使用示例文本:\n{text}")
        
        # 2. 考点提取
        print("\n2. 考点提取模块")
        knowledge_points = self.extractor.extract(text)
        print(f"提取到 {len(knowledge_points)} 个知识点:")
        for point in knowledge_points:
            print(f"  - {point['name']} ({point['standard_code']}), 置信度: {point['confidence']}")
        
        # 3. 知识图谱溯源
        print("\n3. 知识图谱溯源模块")
        if knowledge_points:
            primary_point = knowledge_points[0]
            node = self.knowledge_graph.find_node(knowledge_point_name=primary_point['name'])
            if node:
                print(f"找到知识图谱节点: {node['name']}")
                print(f"  标准编码: {node['standard_code']}")
                print(f"  难度: {node['difficulty']}")
                print(f"  前置知识点: {', '.join(node['prerequisites'])}")
                
                # 追溯前置链
                prereq_tree = self.knowledge_graph.trace_prerequisites(node['id'])
                if prereq_tree:
                    print(f"  前置知识点链:")
                    def print_tree(items, indent=2):
                        for item in items:
                            print("  " * indent + f"- {item['node']['name']}")
                            print_tree(item['children'], indent + 1)
                    print_tree(prereq_tree)
        
        # 4. 变式题生成
        print("\n4. 变式题生成模块")
        variants = self.variant_generator.generate_variants(text, knowledge_points, count=3)
        print(f"生成 {len(variants)} 个变式题:")
        for i, variant in enumerate(variants, 1):
            print(f"\n  {i}. [难度: {variant['difficulty']}]")
            print(f"    题目: {variant['text']}")
        
        # 整合结果
        result = {
            "ocr_text": text,
            "knowledge_points": knowledge_points,
            "knowledge_graph_node": node if knowledge_points else None,
            "variants": variants
        }
        
        return result
    
    def process_text(self, text):
        """
        直接处理题目文本（跳过OCR）
        :param text: 题目文本
        :return: 处理结果字典
        """
        print("=" * 60)
        print("数学错题诊断引擎原型演示（文本输入）")
        print("=" * 60)
        
        print(f"\n输入文本:\n{text}")
        
        # 2. 考点提取
        print("\n1. 考点提取模块")
        knowledge_points = self.extractor.extract(text)
        print(f"提取到 {len(knowledge_points)} 个知识点:")
        for point in knowledge_points:
            print(f"  - {point['name']} ({point['standard_code']}), 置信度: {point['confidence']}")
        
        # 3. 知识图谱溯源
        print("\n2. 知识图谱溯源模块")
        node = None
        if knowledge_points:
            primary_point = knowledge_points[0]
            node = self.knowledge_graph.find_node(knowledge_point_name=primary_point['name'])
            if node:
                print(f"找到知识图谱节点: {node['name']}")
                print(f"  标准编码: {node['standard_code']}")
                print(f"  难度: {node['difficulty']}")
                print(f"  前置知识点: {', '.join(node['prerequisites'])}")
        
        # 4. 变式题生成
        print("\n3. 变式题生成模块")
        variants = self.variant_generator.generate_variants(text, knowledge_points, count=3)
        print(f"生成 {len(variants)} 个变式题:")
        for i, variant in enumerate(variants, 1):
            print(f"\n  {i}. [难度: {variant['difficulty']}]")
            print(f"    题目: {variant['text']}")
        
        result = {
            "input_text": text,
            "knowledge_points": knowledge_points,
            "knowledge_graph_node": node,
            "variants": variants
        }
        
        return result

def demo_with_image():
    """使用图片进行演示"""
    engine = MathErrorDiagnosisEngine()
    
    # 使用生成的英文数学题目图片
    image_path = "data/math_problem_english.png"
    if not os.path.exists(image_path):
        print(f"图片不存在: {image_path}")
        print("请先运行 generate_english_math_image.py 生成示例图片")
        return
    
    result = engine.process_image(image_path)
    return result

def demo_with_text():
    """使用文本进行演示"""
    engine = MathErrorDiagnosisEngine()
    
    # 示例文本
    text = """一个长方形操场，长55米，宽35米。
小华沿操场跑一圈，跑了多少米？
（长方形周长公式：周长 = (长 + 宽) × 2）"""
    
    result = engine.process_text(text)
    return result

if __name__ == "__main__":
    print("选择演示模式:")
    print("1. 使用图片（OCR识别）")
    print("2. 使用文本（跳过OCR）")
    
    choice = input("请输入选择 (1或2): ").strip()
    
    if choice == "1":
        demo_with_image()
    elif choice == "2":
        demo_with_text()
    else:
        print("无效选择，使用默认图片演示")
        demo_with_image()