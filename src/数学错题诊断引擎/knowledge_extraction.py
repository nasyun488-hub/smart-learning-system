"""
考点提取模块
功能：基于苏教版数学教材知识点体系，分析题目文本，识别涉及的数学知识点
"""
import re

class KnowledgeExtractor:
    def __init__(self):
        # 苏教版三年级数学知识点映射（简化版）
        self.knowledge_points = {
            # 几何与图形
            "长方形周长": ["长方形", "周长", "长", "宽", "perimeter", "rectangle", "length", "width"],
            "正方形周长": ["正方形", "周长", "边长", "square", "side"],
            "长方形面积": ["长方形", "面积", "长", "宽", "area", "rectangle"],
            "正方形面积": ["正方形", "面积", "边长", "area", "square"],
            "单位换算": ["米", "厘米", "分米", "毫米", "meter", "centimeter", "decimeter", "millimeter"],
            # 运算
            "加法": ["加", "加法", "plus", "add", "sum"],
            "减法": ["减", "减法", "minus", "subtract", "difference"],
            "乘法": ["乘", "乘法", "乘以", "times", "multiply", "product"],
            "除法": ["除", "除法", "除以", "divide", "quotient"],
            "四则运算": ["混合运算", "四则运算", "arithmetic"],
            # 分数
            "分数认识": ["分数", "几分之几", "numerator", "denominator", "fraction"],
            "分数比较": ["分数比较", "大小", "compare fractions"],
            # 应用题
            "应用题分析": ["应用题", "问题", "解决", "word problem"],
        }
        
        # 知识点标准代码（模拟苏教版编码）
        self.standard_codes = {
            "长方形周长": "MATH_3_2_001",
            "正方形周长": "MATH_3_2_002", 
            "长方形面积": "MATH_3_3_001",
            "正方形面积": "MATH_3_3_002",
            "单位换算": "MATH_3_1_001",
            "加法": "MATH_3_1_002",
            "减法": "MATH_3_1_003",
            "乘法": "MATH_3_1_004",
            "除法": "MATH_3_1_005",
            "四则运算": "MATH_3_1_006",
            "分数认识": "MATH_3_4_001",
            "分数比较": "MATH_3_4_002",
            "应用题分析": "MATH_3_5_001",
        }
    
    def extract(self, text):
        """
        从题目文本中提取知识点
        :param text: 题目文本
        :return: 提取到的知识点列表，每个知识点为字典
        """
        text_lower = text.lower()
        detected_points = []
        
        for point_name, keywords in self.knowledge_points.items():
            # 检查关键词是否在文本中出现
            for keyword in keywords:
                pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
                if re.search(pattern, text_lower):
                    # 避免重复添加
                    if point_name not in [p["name"] for p in detected_points]:
                        detected_points.append({
                            "name": point_name,
                            "standard_code": self.standard_codes.get(point_name, ""),
                            "confidence": 0.7,  # 调整后的置信度阈值
                            "matched_keyword": keyword
                        })
                    break  # 找到一个关键词就足够
        
        # 根据题目中的数字模式进一步确认
        # 检查是否有周长公式相关模式
        if self._has_perimeter_formula(text):
            for point in detected_points:
                if "周长" in point["name"]:
                    point["confidence"] = 0.95
        
        return detected_points
    
    def _has_perimeter_formula(self, text):
        """检查文本中是否包含周长公式"""
        patterns = [
            r"周长\s*=\s*\(长\s*\+\s*宽\)\s*×\s*2",
            r"perimeter\s*=\s*\(length\s*\+\s*width\)\s*×\s*2",
            r"周长\s*公式",
            r"perimeter\s*formula"
        ]
        text_lower = text.lower()
        for pattern in patterns:
            if re.search(pattern, text_lower):
                return True
        return False
    
    def get_prerequisites(self, knowledge_point_name):
        """
        获取某个知识点的前置知识点（简化版）
        :param knowledge_point_name: 知识点名称
        :return: 前置知识点列表
        """
        prerequisites_map = {
            "长方形周长": ["长方形认识", "加法", "乘法"],
            "正方形周长": ["正方形认识", "乘法"],
            "长方形面积": ["长方形周长", "乘法"],
            "正方形面积": ["正方形周长", "乘法"],
            "单位换算": ["数的大小比较"],
            "应用题分析": ["阅读理解", "数学建模"],
        }
        return prerequisites_map.get(knowledge_point_name, [])

# 示例使用
if __name__ == "__main__":
    extractor = KnowledgeExtractor()
    
    # 测试英文题目
    test_text = """A rectangular playground is 55 meters long 
and 35 meters wide. If Xiaohua runs around it once, 
how many meters does he run?
(Formula: Perimeter = (length + width) × 2)"""
    
    points = extractor.extract(test_text)
    print("提取到的知识点:")
    for point in points:
        print(f"- {point['name']} ({point['standard_code']}), 置信度: {point['confidence']}")
    
    # 测试前置知识点
    if points:
        for point in points[:2]:
            prereqs = extractor.get_prerequisites(point['name'])
            print(f"\n{point['name']}的前置知识点: {', '.join(prereqs)}")