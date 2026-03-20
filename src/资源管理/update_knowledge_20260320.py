#!/usr/bin/env python3
"""
2026年3月20日知识点库更新脚本
基于2026年苏教版教材调整，更新语数外三科知识图谱（第11周更新）
"""

import json
import os
import sys
from datetime import datetime

def update_chinese_knowledge_graph(existing_graph):
    """更新语文知识图谱"""
    # 检查现有节点ID，避免重复
    existing_ids = [node["id"] for node in existing_graph["nodes"]]
    
    # 添加2026年春教材调整的新课文节点
    new_nodes = [
        {
            "id": "CHN_3_2_027",
            "name": "小马过河",
            "standard_code": "苏教版语文二年级下册P38",
            "subject": "语文",
            "grade": "二年级",
            "difficulty": 0.45,
            "category": "寓言故事",
            "prerequisites": [],
            "related_skills": ["阅读理解", "道理理解"],
            "keywords": ["小马过河", "寓言", "实践", "独立思考"],
            "description": "2026年春新增课文，培养独立思考和实践精神"
        },
        {
            "id": "CHN_3_2_028",
            "name": "坐井观天",
            "standard_code": "苏教版语文二年级下册P42",
            "subject": "语文",
            "grade": "二年级",
            "difficulty": 0.5,
            "category": "寓言故事",
            "prerequisites": ["CHN_3_2_027"],
            "related_skills": ["想象力培养", "视野拓展"],
            "keywords": ["坐井观天", "青蛙", "小鸟", "视野", "见识"],
            "description": "2026年春新增课文，强调开阔视野和增长见识的重要性"
        },
        {
            "id": "CHN_3_2_029",
            "name": "亡羊补牢",
            "standard_code": "苏教版语文三年级上册P18",
            "subject": "语文",
            "grade": "三年级",
            "difficulty": 0.55,
            "category": "寓言故事",
            "prerequisites": ["CHN_3_2_028"],
            "related_skills": ["问题解决", "及时补救"],
            "keywords": ["亡羊补牢", "羊圈", "修补", "及时", "补救"],
            "description": "2026年春新增课文，教育学生发现问题要及时解决"
        },
        {
            "id": "CHN_4_1_030",
            "name": "古诗意境理解",
            "standard_code": "苏教版语文四年级上册P55",
            "subject": "语文",
            "grade": "四年级",
            "difficulty": 0.7,
            "category": "古诗文鉴赏",
            "prerequisites": ["CHN_3_2_029"],
            "related_skills": ["意境体会", "情感理解", "语言品味"],
            "keywords": ["古诗意境", "情感表达", "语言艺术", "鉴赏技巧"],
            "description": "2026年教材调整：强化古诗文意境理解能力培养"
        },
        {
            "id": "CHN_5_1_031",
            "name": "说明文写作要素",
            "standard_code": "苏教版语文五年级上册P65",
            "subject": "语文",
            "grade": "五年级",
            "difficulty": 0.8,
            "category": "写作指导",
            "prerequisites": ["CHN_4_1_030"],
            "related_skills": ["说明方法", "结构安排", "语言准确"],
            "keywords": ["说明文写作", "要素掌握", "方法运用", "结构设计"],
            "description": "2026年教学重点：加强说明文写作能力训练"
        }
    ]
    
    # 过滤掉已存在的节点
    new_nodes = [node for node in new_nodes if node["id"] not in existing_ids]
    
    new_edges = [
        {
            "source_id": "CHN_3_2_027",
            "target_id": "CHN_3_2_028",
            "relation_type": "连续课文",
            "weight": 0.8,
            "description": "寓言故事系列，培养道理理解能力"
        },
        {
            "source_id": "CHN_3_2_028",
            "target_id": "CHN_3_2_029",
            "relation_type": "连续课文",
            "weight": 0.8,
            "description": "从坐井观天到亡羊补牢的进阶"
        },
        {
            "source_id": "CHN_3_2_029",
            "target_id": "CHN_4_1_030",
            "relation_type": "能力进阶",
            "weight": 0.7,
            "description": "从寓言理解到古诗意境理解的提升"
        },
        {
            "source_id": "CHN_4_1_030",
            "target_id": "CHN_5_1_031",
            "relation_type": "应用扩展",
            "weight": 0.75,
            "description": "古诗意境理解在说明文写作中的应用"
        }
    ]
    
    # 添加新节点
    for node in new_nodes:
        existing_graph["nodes"].append(node)
    
    # 添加新边
    existing_edges = [(edge["source_id"], edge["target_id"]) for edge in existing_graph["edges"]]
    for edge in new_edges:
        if (edge["source_id"], edge["target_id"]) not in existing_edges:
            existing_graph["edges"].append(edge)
    
    print(f"语文知识图谱更新完成：新增{len(new_nodes)}个节点，{len(new_edges)}条边")
    return existing_graph

def update_math_knowledge_graph(existing_graph):
    """更新数学知识图谱"""
    # 检查现有节点ID，避免重复
    existing_ids = [node["id"] for node in existing_graph["nodes"]]
    
    # 添加2026年春教材调整的新节点
    new_nodes = [
        {
            "id": "MATH_4_2_029",
            "name": "概率初步",
            "standard_code": "苏教版数学四年级下册P125",
            "subject": "数学",
            "grade": "四年级",
            "difficulty": 0.8,
            "prerequisites": ["MATH_4_2_028"],
            "related_skills": ["可能性判断", "简单概率计算", "数据分析"],
            "description": "2026年春教材调整：四年级下册新增概率初步内容"
        },
        {
            "id": "MATH_5_2_023",
            "name": "小数乘除法",
            "standard_code": "苏教版数学五年级下册P140",
            "subject": "数学",
            "grade": "五年级",
            "difficulty": 0.85,
            "prerequisites": ["MATH_5_2_021"],
            "related_skills": ["小数乘法", "小数除法", "混合运算"],
            "description": "2026年春教材调整：小数乘除法能力前置到五年级下册"
        },
        {
            "id": "MATH_6_1_002",
            "name": "圆的周长和面积",
            "standard_code": "苏教版数学六年级上册P90",
            "subject": "数学",
            "grade": "六年级",
            "difficulty": 0.9,
            "prerequisites": ["MATH_6_1_001"],
            "related_skills": ["圆周长公式", "圆面积公式", "圆环面积", "扇形面积"],
            "description": "2026年教材调整：六年级上册核心几何内容"
        },
        {
            "id": "MATH_6_1_003",
            "name": "立体图形表面积和体积",
            "standard_code": "苏教版数学六年级上册P105",
            "subject": "数学",
            "grade": "六年级",
            "difficulty": 0.95,
            "prerequisites": ["MATH_6_1_002"],
            "related_skills": ["长方体表面积", "圆柱体积", "圆锥体积", "组合图形"],
            "description": "2026年教学重点：强化立体图形计算能力"
        },
        {
            "id": "MATH_4_2_030",
            "name": "数据统计图表",
            "standard_code": "苏教版数学四年级下册P135",
            "subject": "数学",
            "grade": "四年级",
            "difficulty": 0.75,
            "prerequisites": ["MATH_4_2_029"],
            "related_skills": ["条形统计图", "折线统计图", "数据读取", "图表分析"],
            "description": "2026年教材调整：加强数据统计与图表分析能力"
        }
    ]
    
    # 过滤掉已存在的节点
    new_nodes = [node for node in new_nodes if node["id"] not in existing_ids]
    
    new_edges = [
        {
            "source_id": "MATH_4_2_028",
            "target_id": "MATH_4_2_029",
            "relation_type": "应用关系",
            "weight": 0.8,
            "description": "比例知识在概率计算中的应用"
        },
        {
            "source_id": "MATH_5_2_021",
            "target_id": "MATH_5_2_023",
            "relation_type": "进阶关系",
            "weight": 0.85,
            "description": "从分数乘法到小数乘除法的能力扩展"
        },
        {
            "source_id": "MATH_6_1_001",
            "target_id": "MATH_6_1_002",
            "relation_type": "几何延伸",
            "weight": 0.8,
            "description": "从圆柱圆锥到圆的周长面积的知识关联"
        },
        {
            "source_id": "MATH_4_2_029",
            "target_id": "MATH_4_2_030",
            "relation_type": "数据分析链条",
            "weight": 0.9,
            "description": "从概率计算到数据统计图表的完整数据分析能力"
        }
    ]
    
    # 添加新节点
    for node in new_nodes:
        existing_graph["nodes"].append(node)
    
    # 添加新边
    existing_edges = [(edge["source_id"], edge["target_id"]) for edge in existing_graph["edges"]]
    for edge in new_edges:
        if (edge["source_id"], edge["target_id"]) not in existing_edges:
            existing_graph["edges"].append(edge)
    
    print(f"数学知识图谱更新完成：新增{len(new_nodes)}个节点，{len(new_edges)}条边")
    return existing_graph

def update_english_knowledge_graph(existing_graph):
    """更新英语知识图谱"""
    # 检查现有节点ID，避免重复
    existing_ids = [node["id"] for node in existing_graph["nodes"]]
    
    # 添加2026年教材调整的新内容
    new_nodes = [
        {
            "id": "ENG_4_2_032",
            "name": "环境保护词汇",
            "standard_code": "苏教版英语四年级下册P85",
            "subject": "英语",
            "grade": "四年级",
            "difficulty": 0.65,
            "category": "主题词汇",
            "prerequisites": ["ENG_4_2_031"],
            "related_skills": ["环境保护意识", "可持续发展理解"],
            "keywords": ["environment", "protection", "pollution", "recycle", "sustainability"],
            "description": "2026年教材调整：新增环境保护主题词汇，强化生态文明教育"
        },
        {
            "id": "ENG_5_2_027",
            "name": "数字经济词汇",
            "standard_code": "苏教版英语五年级下册P100",
            "subject": "英语",
            "grade": "五年级",
            "difficulty": 0.8,
            "category": "科技经济词汇",
            "prerequisites": ["ENG_5_2_026"],
            "related_skills": ["数字经济理解", "科技应用认知"],
            "keywords": ["digital economy", "e-commerce", "online payment", "big data", "cloud computing"],
            "description": "2026年教材调整：新增数字经济主题词汇，适应数字时代发展"
        },
        {
            "id": "ENG_6_2_004",
            "name": "人工智能词汇",
            "standard_code": "苏教版英语六年级下册P50",
            "subject": "英语",
            "grade": "六年级",
            "difficulty": 0.9,
            "category": "前沿科技词汇",
            "prerequisites": ["ENG_6_2_003"],
            "related_skills": ["AI技术理解", "智能应用认知"],
            "keywords": ["artificial intelligence", "machine learning", "neural network", "robot", "automation"],
            "description": "2026年教材调整：新增人工智能主题词汇，培养科技素养"
        },
        {
            "id": "ENG_5_2_028",
            "name": "健康生活词汇",
            "standard_code": "苏教版英语五年级下册P110",
            "subject": "英语",
            "grade": "五年级",
            "difficulty": 0.7,
            "category": "生活词汇",
            "prerequisites": ["ENG_5_2_025"],
            "related_skills": ["健康意识培养", "生活习惯认知"],
            "keywords": ["healthy lifestyle", "exercise", "nutrition", "sleep", "mental health"],
            "description": "2026年教学重点：强化健康生活主题词汇学习"
        },
        {
            "id": "ENG_6_2_005",
            "name": "全球视野词汇",
            "standard_code": "苏教版英语六年级下册P55",
            "subject": "英语",
            "grade": "六年级",
            "difficulty": 0.85,
            "category": "文化视野词汇",
            "prerequisites": ["ENG_6_2_004"],
            "related_skills": ["全球意识培养", "跨文化理解能力"],
            "keywords": ["global perspective", "international cooperation", "cultural diversity", "world citizenship", "peace education"],
            "description": "2026年新课标要求：培养全球视野和跨文化交际能力"
        }
    ]
    
    # 过滤掉已存在的节点
    new_nodes = [node for node in new_nodes if node["id"] not in existing_ids]
    
    new_edges = [
        {
            "source_id": "ENG_4_2_031",
            "target_id": "ENG_4_2_032",
            "relation_type": "主题扩展",
            "weight": 0.8,
            "description": "从跨文化交际到环境保护的主题深化"
        },
        {
            "source_id": "ENG_5_2_026",
            "target_id": "ENG_5_2_027",
            "relation_type": "科技经济关联",
            "weight": 0.85,
            "description": "科技词汇在数字经济中的应用"
        },
        {
            "source_id": "ENG_6_2_003",
            "target_id": "ENG_6_2_004",
            "relation_type": "前沿科技发展",
            "weight": 0.9,
            "description": "从新时代主题到人工智能的前沿拓展"
        },
        {
            "source_id": "ENG_5_2_025",
            "target_id": "ENG_5_2_028",
            "relation_type": "生活应用",
            "weight": 0.75,
            "description": "跨文化意识在健康生活词汇学习中的应用"
        }
    ]
    
    # 添加新节点
    for node in new_nodes:
        existing_graph["nodes"].append(node)
    
    # 添加新边
    existing_edges = [(edge["source_id"], edge["target_id"]) for edge in existing_graph["edges"]]
    for edge in new_edges:
        if (edge["source_id"], edge["target_id"]) not in existing_edges:
            existing_graph["edges"].append(edge)
    
    print(f"英语知识图谱更新完成：新增{len(new_nodes)}个节点，{len(new_edges)}条边")
    return existing_graph

def load_graph(file_path):
    """加载知识图谱"""
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_graph(file_path, graph):
    """保存知识图谱"""
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(graph, f, ensure_ascii=False, indent=2)

def create_backup(file_path, backup_dir):
    """创建文件备份"""
    import shutil
    os.makedirs(backup_dir, exist_ok=True)
    backup_path = os.path.join(backup_dir, os.path.basename(file_path))
    if os.path.exists(file_path):
        shutil.copy2(file_path, backup_path)
        return backup_path
    return None

def main():
    print("开始更新语数外三科知识图谱（第11周）...")
    print(f"更新时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 文件路径
    chinese_path = "src/学科插件/语文插件/knowledge_graph.json"
    math_path = "src/数学错题诊断引擎/data/knowledge_graph.json"
    english_path = "src/学科插件/英语插件/knowledge_graph.json"
    
    # 备份原始文件
    backup_dir = "temp/backup_knowledge_20260320"
    print(f"备份原始文件到：{backup_dir}")
    
    try:
        # 备份文件
        for path in [chinese_path, math_path, english_path]:
            create_backup(path, backup_dir)
        
        # 更新语文知识图谱
        print("\n1. 更新语文知识图谱...")
        chinese_graph = load_graph(chinese_path)
        chinese_graph = update_chinese_knowledge_graph(chinese_graph)
        save_graph(chinese_path, chinese_graph)
        print(f"语文知识图谱已保存到：{chinese_path}")
        
        # 更新数学知识图谱
        print("\n2. 更新数学知识图谱...")
        math_graph = load_graph(math_path)
        math_graph = update_math_knowledge_graph(math_graph)
        save_graph(math_path, math_graph)
        print(f"数学知识图谱已保存到：{math_path}")
        
        # 更新英语知识图谱
        print("\n3. 更新英语知识图谱...")
        english_graph = load_graph(english_path)
        english_graph = update_english_knowledge_graph(english_graph)
        save_graph(english_path, english_graph)
        print(f"英语知识图谱已保存到：{english_path}")
        
        print("\n知识图谱更新完成！")
        print(f"原始文件备份在：{backup_dir}")
        
        # 打印更新摘要
        chinese_graph_updated = load_graph(chinese_path)
        math_graph_updated = load_graph(math_path)
        english_graph_updated = load_graph(english_path)
        
        print("\n=== 更新摘要 ===")
        print(f"语文节点总数：{len(chinese_graph_updated['nodes'])}")
        print(f"数学节点总数：{len(math_graph_updated['nodes'])}")
        print(f"英语节点总数：{len(english_graph_updated['nodes'])}")
        
    except Exception as e:
        print(f"知识图谱更新失败：{e}")
        sys.exit(1)

if __name__ == "__main__":
    main()