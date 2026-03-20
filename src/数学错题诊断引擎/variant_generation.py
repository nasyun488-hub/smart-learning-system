"""
变式题生成模块
功能：基于原题结构和知识点，生成变式题目
"""
import random
import re

class VariantGenerator:
    def __init__(self):
        # 题目模板库（针对长方形周长问题）
        self.templates = [
            # 模板1：基本周长计算（改变数字）
            {
                "pattern": "一个长方形操场，长{}米，宽{}米。小华沿操场跑一圈，跑了多少米？",
                "variables": ["length", "width"],
                "constraints": {"length": (10, 100), "width": (10, 100)},
                "difficulty": "easy"
            },
            # 模板2：已知周长和长，求宽
            {
                "pattern": "一个长方形操场周长是{}米，长是{}米，宽是多少米？",
                "variables": ["perimeter", "length"],
                "constraints": {"perimeter": (50, 300), "length": (10, 100)},
                "difficulty": "medium"
            },
            # 模板3：实际应用场景（花坛）
            {
                "pattern": "学校有一个长方形花坛，长{}米，宽{}米。如果要在花坛四周铺一条小路，小路外缘距离花坛{}米，小路的周长是多少米？",
                "variables": ["length", "width", "margin"],
                "constraints": {"length": (5, 20), "width": (3, 15), "margin": (1, 3)},
                "difficulty": "hard"
            },
            # 模板4：比较两个长方形周长
            {
                "pattern": "长方形A长{}米，宽{}米；长方形B长{}米，宽{}米。哪个长方形周长更长？长多少米？",
                "variables": ["length1", "width1", "length2", "width2"],
                "constraints": {"length1": (10, 50), "width1": (5, 30), 
                              "length2": (10, 50), "width2": (5, 30)},
                "difficulty": "medium"
            },
            # 模板5：正方形周长（关联知识点）
            {
                "pattern": "一个正方形操场边长是{}米，小明绕操场跑3圈，一共跑了多少米？",
                "variables": ["side"],
                "constraints": {"side": (10, 50)},
                "difficulty": "easy"
            }
        ]
        
        # 知识点关联模板映射
        self.knowledge_to_templates = {
            "长方形周长": [0, 1, 2, 3],
            "正方形周长": [4],
            "单位换算": [0, 1, 2, 3, 4],  # 所有模板都可能涉及单位
            "应用题分析": [2, 3, 4]
        }
    
    def generate_variants(self, original_text, knowledge_points, count=3):
        """
        基于原题和知识点生成变式题
        :param original_text: 原题文本
        :param knowledge_points: 知识点列表（来自KnowledgeExtractor）
        :param count: 生成变式题数量
        :return: 变式题列表
        """
        variants = []
        
        # 分析原题结构
        original_structure = self._analyze_structure(original_text)
        
        # 确定可用的模板
        available_templates = []
        for point in knowledge_points:
            point_name = point["name"]
            if point_name in self.knowledge_to_templates:
                available_templates.extend(self.knowledge_to_templates[point_name])
        
        # 去重并确保模板存在
        available_templates = list(set(available_templates))
        available_templates = [idx for idx in available_templates if idx < len(self.templates)]
        
        if not available_templates:
            # 默认使用所有模板
            available_templates = list(range(len(self.templates)))
        
        # 生成指定数量的变式题
        used_templates = []
        while len(variants) < count and available_templates:
            # 随机选择一个模板（优先未使用的）
            if len(used_templates) < len(available_templates):
                remaining = [t for t in available_templates if t not in used_templates]
                template_idx = random.choice(remaining)
                used_templates.append(template_idx)
            else:
                template_idx = random.choice(available_templates)
            
            template = self.templates[template_idx]
            
            # 生成变量值
            variables = {}
            for var_name in template["variables"]:
                if var_name in template["constraints"]:
                    min_val, max_val = template["constraints"][var_name]
                    # 确保生成整数且合理
                    value = random.randint(min_val, max_val)
                    # 避免原题中的数字重复（简单处理）
                    variables[var_name] = value
            
            # 应用模板
            variant_text = template["pattern"].format(*[variables[var] for var in template["variables"]])
            
            # 生成推荐说明
            recommendation = self._generate_recommendation(template_idx, knowledge_points, variables)
            
            # 添加难度标签和推荐说明
            variant_with_meta = {
                "text": variant_text,
                "template_id": template_idx,
                "difficulty": template["difficulty"],
                "variables": variables,
                "knowledge_points": [p["name"] for p in knowledge_points],
                "recommendation": recommendation
            }
            
            variants.append(variant_with_meta)
        
        return variants
    
    def _analyze_structure(self, text):
        """分析原题结构（简化版）"""
        structure = {
            "has_formula": False,
            "has_application": False,
            "has_comparison": False,
            "numerical_values": []
        }
        
        # 提取数字
        numbers = re.findall(r'\b\d+\b', text)
        structure["numerical_values"] = [int(n) for n in numbers]
        
        # 检查是否包含公式
        formula_keywords = ["公式", "formula", "周长=", "perimeter="]
        for keyword in formula_keywords:
            if keyword.lower() in text.lower():
                structure["has_formula"] = True
                break
        
        # 检查是否应用场景
        app_keywords = ["操场", "花坛", "小路", "playground", "garden", "path"]
        for keyword in app_keywords:
            if keyword.lower() in text.lower():
                structure["has_application"] = True
                break
        
        return structure
    
    def _generate_recommendation(self, template_idx, knowledge_points, variables):
        """生成变式题推荐说明"""
        template = self.templates[template_idx]
        difficulty = template["difficulty"]
        
        # 根据模板ID生成不同的推荐说明
        if template_idx == 0:
            # 基本周长计算
            length = variables.get("length", 0)
            width = variables.get("width", 0)
            return f"此题巩固长方形周长基本计算，长{length}米，宽{width}米，适用公式(长+宽)×2。"
        elif template_idx == 1:
            # 已知周长和长，求宽
            perimeter = variables.get("perimeter", 0)
            length = variables.get("length", 0)
            return f"此题训练逆向思维，已知周长{perimeter}米和长{length}米，求宽=周长÷2-长。"
        elif template_idx == 2:
            # 实际应用场景
            length = variables.get("length", 0)
            width = variables.get("width", 0)
            margin = variables.get("margin", 0)
            return f"此题将长方形周长应用于实际场景，花坛长{length}米宽{width}米，小路外延{margin}米，注意计算外缘周长。"
        elif template_idx == 3:
            # 比较两个长方形周长
            length1 = variables.get("length1", 0)
            width1 = variables.get("width1", 0)
            length2 = variables.get("length2", 0)
            width2 = variables.get("width2", 0)
            return f"此题训练比较思维，分别计算两个长方形周长后比较大小，注意运用相同单位。"
        elif template_idx == 4:
            # 正方形周长
            side = variables.get("side", 0)
            return f"此题延伸至正方形周长计算，边长{side}米，正方形周长=边长×4，与长方形周长公式对比。"
        else:
            return f"此题难度为{difficulty}，针对知识点{'、'.join([p['name'] for p in knowledge_points])}进行练习。"
    
    def generate_from_template(self, template_id, custom_variables=None):
        """
        直接使用指定模板生成题目
        :param template_id: 模板ID
        :param custom_variables: 自定义变量值字典
        :return: 生成的题目文本
        """
        if template_id >= len(self.templates):
            return None
        
        template = self.templates[template_id]
        
        variables = {}
        if custom_variables:
            variables = custom_variables
        else:
            # 随机生成
            for var_name in template["variables"]:
                if var_name in template["constraints"]:
                    min_val, max_val = template["constraints"][var_name]
                    variables[var_name] = random.randint(min_val, max_val)
        
        try:
            text = template["pattern"].format(*[variables[var] for var in template["variables"]])
            return text
        except:
            return None

# 示例使用
if __name__ == "__main__":
    generator = VariantGenerator()
    
    # 模拟原题和知识点
    original_text = """A rectangular playground is 55 meters long 
and 35 meters wide. If Xiaohua runs around it once, 
how many meters does he run?
(Formula: Perimeter = (length + width) × 2)"""
    
    knowledge_points = [
        {"name": "长方形周长", "standard_code": "MATH_3_2_001", "confidence": 0.95}
    ]
    
    print("原题:")
    print(original_text)
    print("\n生成变式题:")
    
    variants = generator.generate_variants(original_text, knowledge_points, count=4)
    for i, variant in enumerate(variants, 1):
        print(f"\n{i}. [难度: {variant['difficulty']}]")
        print(variant['text'])
        print(f"   涉及知识点: {', '.join(variant['knowledge_points'])}")
        print(f"   变量值: {variant['variables']}")