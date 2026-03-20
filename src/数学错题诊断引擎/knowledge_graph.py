"""
知识图谱溯源模块
功能：将识别出的知识点关联到数学知识图谱中的节点
"""
import json
import os

class KnowledgeGraph:
    def __init__(self, graph_file=None):
        """
        初始化知识图谱
        :param graph_file: 知识图谱JSON文件路径，如果为None则使用内置简化图谱
        """
        if graph_file and os.path.exists(graph_file):
            with open(graph_file, 'r', encoding='utf-8') as f:
                self.graph = json.load(f)
        else:
            self.graph = self._create_simplified_graph()
    
    def _create_simplified_graph(self):
        """创建简化版苏教版三年级数学知识图谱"""
        graph = {
            "nodes": [
                {
                    "id": "MATH_3_1_001",
                    "name": "单位换算",
                    "standard_code": "苏教版数学三年级上册P12",
                    "subject": "数学",
                    "grade": "三年级",
                    "difficulty": 0.4,
                    "prerequisites": [],
                    "related_skills": ["数的大小比较"]
                },
                {
                    "id": "MATH_3_1_002",
                    "name": "加法",
                    "standard_code": "苏教版数学三年级上册P25",
                    "subject": "数学",
                    "grade": "三年级",
                    "difficulty": 0.3,
                    "prerequisites": ["MATH_2_1_001"],  # 二年级加减法基础
                    "related_skills": ["进位加法", "连加"]
                },
                {
                    "id": "MATH_3_1_004",
                    "name": "乘法",
                    "standard_code": "苏教版数学三年级上册P45",
                    "subject": "数学",
                    "grade": "三年级",
                    "difficulty": 0.6,
                    "prerequisites": ["MATH_3_1_002"],  # 加法基础
                    "related_skills": ["乘法口诀", "连乘"]
                },
                {
                    "id": "MATH_3_2_001",
                    "name": "长方形周长",
                    "standard_code": "苏教版数学三年级下册P45",
                    "subject": "数学",
                    "grade": "三年级",
                    "difficulty": 0.7,
                    "prerequisites": ["MATH_3_1_002", "MATH_3_1_004"],  # 加法、乘法
                    "related_skills": ["长方形面积", "正方形周长"]
                },
                {
                    "id": "MATH_3_2_002",
                    "name": "正方形周长",
                    "standard_code": "苏教版数学三年级下册P48",
                    "subject": "数学",
                    "grade": "三年级",
                    "difficulty": 0.65,
                    "prerequisites": ["MATH_3_2_001"],  # 长方形周长
                    "related_skills": ["正方形面积", "长方形周长"]
                },
                {
                    "id": "MATH_3_3_001",
                    "name": "长方形面积",
                    "standard_code": "苏教版数学三年级下册P55",
                    "subject": "数学",
                    "grade": "三年级",
                    "difficulty": 0.75,
                    "prerequisites": ["MATH_3_2_001"],  # 长方形周长
                    "related_skills": ["面积单位", "正方形面积"]
                },
                {
                    "id": "MATH_3_5_001",
                    "name": "应用题分析",
                    "standard_code": "苏教版数学三年级下册P78",
                    "subject": "数学",
                    "grade": "三年级",
                    "difficulty": 0.8,
                    "prerequisites": ["MATH_3_2_001", "MATH_3_3_001"],
                    "related_skills": ["阅读理解", "数学建模"]
                }
            ],
            "edges": [
                {
                    "source_id": "MATH_3_1_002",
                    "target_id": "MATH_3_1_004",
                    "relation_type": "前置知识点",
                    "weight": 0.8,
                    "description": "掌握加法是学习乘法的基础"
                },
                {
                    "source_id": "MATH_3_1_002",
                    "target_id": "MATH_3_2_001",
                    "relation_type": "前置知识点",
                    "weight": 0.7,
                    "description": "长方形周长计算需要加法运算"
                },
                {
                    "source_id": "MATH_3_1_004",
                    "target_id": "MATH_3_2_001",
                    "relation_type": "前置知识点",
                    "weight": 0.9,
                    "description": "长方形周长公式包含乘法运算"
                },
                {
                    "source_id": "MATH_3_2_001",
                    "target_id": "MATH_3_2_002",
                    "relation_type": "前置知识点",
                    "weight": 0.85,
                    "description": "理解长方形周长有助于学习正方形周长"
                },
                {
                    "source_id": "MATH_3_2_001",
                    "target_id": "MATH_3_3_001",
                    "relation_type": "前置知识点",
                    "weight": 0.75,
                    "description": "周长概念是面积学习的基础"
                },
                {
                    "source_id": "MATH_3_2_001",
                    "target_id": "MATH_3_5_001",
                    "relation_type": "应用场景",
                    "weight": 0.6,
                    "description": "长方形周长知识应用于解决实际问题"
                }
            ]
        }
        return graph
    
    def find_node(self, knowledge_point_name=None, standard_code=None):
        """
        根据知识点名称或标准代码查找节点
        :param knowledge_point_name: 知识点名称
        :param standard_code: 标准代码
        :return: 节点字典，如果未找到返回None
        """
        for node in self.graph["nodes"]:
            if knowledge_point_name and node["name"] == knowledge_point_name:
                return node
            if standard_code and node["id"] == standard_code:
                return node
        return None
    
    def get_related_nodes(self, node_id, relation_type=None, limit=5):
        """
        获取与指定节点相关的节点
        :param node_id: 节点ID
        :param relation_type: 关系类型过滤
        :param limit: 返回数量限制
        :return: 相关节点列表
        """
        related_nodes = []
        # 查找以node_id为源或目标的边
        for edge in self.graph["edges"]:
            if edge["source_id"] == node_id or edge["target_id"] == node_id:
                if relation_type and edge["relation_type"] != relation_type:
                    continue
                
                # 获取相关节点
                other_id = edge["target_id"] if edge["source_id"] == node_id else edge["source_id"]
                other_node = self.find_node(standard_code=other_id)
                if other_node:
                    related_nodes.append({
                        "node": other_node,
                        "relation": edge,
                        "direction": "outgoing" if edge["source_id"] == node_id else "incoming"
                    })
        
        return related_nodes[:limit]
    
    def trace_prerequisites(self, node_id, max_depth=3):
        """
        追溯前置知识点链
        :param node_id: 起始节点ID
        :param max_depth: 最大追溯深度
        :return: 前置知识点树
        """
        def trace_recursive(current_id, depth):
            if depth >= max_depth:
                return []
            
            node = self.find_node(standard_code=current_id)
            if not node:
                return []
            
            # 查找前置关系（source->target 且 target是当前节点）
            prerequisites = []
            for edge in self.graph["edges"]:
                if edge["target_id"] == current_id and edge["relation_type"] == "前置知识点":
                    source_node = self.find_node(standard_code=edge["source_id"])
                    if source_node:
                        prerequisites.append({
                            "node": source_node,
                            "relation": edge,
                            "children": trace_recursive(source_node["id"], depth + 1)
                        })
            
            return prerequisites
        
        return trace_recursive(node_id, 0)
    
    def save_graph(self, file_path):
        """保存知识图谱到文件"""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(self.graph, f, ensure_ascii=False, indent=2)
        print(f"知识图谱已保存到: {file_path}")

# 示例使用
if __name__ == "__main__":
    kg = KnowledgeGraph()
    
    # 查找长方形周长节点
    node = kg.find_node(knowledge_point_name="长方形周长")
    print("找到节点:")
    print(json.dumps(node, ensure_ascii=False, indent=2))
    
    # 获取相关节点
    if node:
        related = kg.get_related_nodes(node["id"])
        print(f"\n与'{node['name']}'相关的节点:")
        for item in related:
            print(f"- {item['node']['name']} ({item['relation']['relation_type']})")
    
    # 追溯前置知识点
    if node:
        prereqs = kg.trace_prerequisites(node["id"])
        print(f"\n{node['name']}的前置知识点链:")
        def print_prereqs(items, indent=0):
            for item in items:
                print("  " * indent + f"- {item['node']['name']}")
                print_prereqs(item["children"], indent + 1)
        print_prereqs(prereqs)
    
    # 保存图谱到文件
    kg.save_graph("data/knowledge_graph.json")