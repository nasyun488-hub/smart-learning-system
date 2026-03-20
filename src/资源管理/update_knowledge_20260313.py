#!/usr/bin/env python3
"""
2026年3月13日知识点库更新脚本
基于2026年苏教版教材调整，更新语数外三科知识图谱
"""

import json
import os
from datetime import datetime

def update_chinese_knowledge_graph(existing_graph):
    """更新语文知识图谱"""
    # 添加2026年春教材调整的新课文节点
    new_nodes = [
        {
            "id": "CHN_3_2_022",
            "name": "胡萝卜先生的长胡子",
            "standard_code": "苏教版语文三年级下册P28",
            "subject": "语文",
            "grade": "三年级",
            "difficulty": 0.55,
            "category": "想象作文",
            "prerequisites": ["CHN_3_2_020"],
            "related_skills": ["想象力培养", "作文构思"],
            "keywords": ["胡萝卜先生", "长胡子", "想象", "创意写作"],
            "description": "2026年春新增课文，强化想象训练，变为习作例文"
        },
        {
            "id": "CHN_3_2_023",
            "name": "友雀",
            "standard_code": "苏教版语文三年级下册P35",
            "subject": "语文",
            "grade": "三年级",
            "difficulty": 0.5,
            "category": "自然观察",
            "prerequisites": ["CHN_3_2_021"],
            "related_skills": ["自然观察", "细节描写"],
            "keywords": ["友雀", "鸟类", "自然", "观察"],
            "description": "2026年春新增自然观察类内容"
        },
        {
            "id": "CHN_3_2_024",
            "name": "暴风雨来临之前",
            "standard_code": "苏教版语文三年级下册P42",
            "subject": "语文",
            "grade": "三年级",
            "difficulty": 0.6,
            "category": "自然环境描写",
            "prerequisites": ["CHN_3_2_021"],
            "related_skills": ["环境描写", "情感渲染"],
            "keywords": ["暴风雨", "自然环境", "描写", "氛围"],
            "description": "2026年春新增自然观察类内容"
        },
        {
            "id": "CHN_3_2_025",
            "name": "我不是最弱小的",
            "standard_code": "苏教版语文二年级下册P22",
            "subject": "语文",
            "grade": "二年级",
            "difficulty": 0.45,
            "category": "情感教育",
            "prerequisites": [],
            "related_skills": ["情感理解", "价值观培养"],
            "keywords": ["弱小", "保护", "情感", "责任"],
            "description": "2026年春新增课文，传递保护弱小的观念"
        },
        {
            "id": "CHN_3_2_026",
            "name": "大禹治水",
            "standard_code": "苏教版语文二年级下册P30",
            "subject": "语文",
            "grade": "二年级",
            "difficulty": 0.5,
            "category": "传统文化",
            "prerequisites": [],
            "related_skills": ["传统文化", "奉献精神"],
            "keywords": ["大禹", "治水", "传统文化", "奉献"],
            "description": "2026年春新增课文，展现奉献精神"
        }
    ]
    
    new_edges = [
        {
            "source_id": "CHN_3_2_020",
            "target_id": "CHN_3_2_022",
            "relation_type": "课文关联",
            "weight": 0.7,
            "description": "从寓言辨伪到想象作文的进阶"
        },
        {
            "source_id": "CHN_3_2_021",
            "target_id": "CHN_3_2_023",
            "relation_type": "课文关联",
            "weight": 0.6,
            "description": "从科学观察到自然描写的延伸"
        },
        {
            "source_id": "CHN_3_2_021",
            "target_id": "CHN_3_2_024",
            "relation_type": "课文关联",
            "weight": 0.7,
            "description": "科学观察在环境描写中的应用"
        }
    ]
    
    # 添加新节点
    for node in new_nodes:
        if node["id"] not in [n["id"] for n in existing_graph["nodes"]]:
            existing_graph["nodes"].append(node)
    
    # 添加新边
    for edge in new_edges:
        if edge not in existing_graph["edges"]:
            existing_graph["edges"].append(edge)
    
    print(f"语文知识图谱更新完成：新增{len(new_nodes)}个节点，{len(new_edges)}条边")
    return existing_graph

def update_math_knowledge_graph(existing_graph):
    """更新数学知识图谱"""
    # 添加2026年春教材调整的新节点
    new_nodes = [
        {
            "id": "MATH_4_2_027",
            "name": "百分数基础",
            "standard_code": "苏教版数学四年级下册P105",
            "subject": "数学",
            "grade": "四年级",
            "difficulty": 0.75,
            "prerequisites": ["MATH_4_2_025"],
            "related_skills": ["百分数概念", "百分数读写", "百分数与小数的互化"],
            "description": "2026年春教材调整：四年级下册新增百分数基础内容"
        },
        {
            "id": "MATH_4_2_028",
            "name": "比例初步",
            "standard_code": "苏教版数学四年级下册P115",
            "subject": "数学",
            "grade": "四年级",
            "difficulty": 0.8,
            "prerequisites": ["MATH_4_2_027"],
            "related_skills": ["比例概念", "比例计算", "比例应用"],
            "description": "2026年春教材调整：比例知识前置到四年级"
        },
        {
            "id": "MATH_5_2_021",
            "name": "分数乘法",
            "standard_code": "苏教版数学五年级下册P120",
            "subject": "数学",
            "grade": "五年级",
            "difficulty": 0.85,
            "prerequisites": ["MATH_5_1_019"],
            "related_skills": ["分数乘整数", "分数乘分数", "分数混合运算"],
            "description": "2026年春教材调整：原六年级内容前置到五年级"
        },
        {
            "id": "MATH_5_2_022",
            "name": "正比例和反比例",
            "standard_code": "苏教版数学五年级下册P130",
            "subject": "数学",
            "grade": "五年级",
            "difficulty": 0.9,
            "prerequisites": ["MATH_4_2_028"],
            "related_skills": ["正比例判断", "反比例判断", "比例应用题"],
            "description": "2026年春教材调整：比例难点前移至五年级"
        },
        {
            "id": "MATH_6_1_001",
            "name": "圆柱和圆锥",
            "standard_code": "苏教版数学六年级上册P75",
            "subject": "数学",
            "grade": "六年级",
            "difficulty": 0.95,
            "prerequisites": ["MATH_5_2_020"],
            "related_skills": ["圆柱表面积", "圆柱体积", "圆锥体积"],
            "description": "2026年教材调整：六年级上册核心内容"
        }
    ]
    
    new_edges = [
        {
            "source_id": "MATH_4_2_025",
            "target_id": "MATH_4_2_027",
            "relation_type": "前置知识点",
            "weight": 0.8,
            "description": "小数知识与百分数基础的关联"
        },
        {
            "source_id": "MATH_4_2_027",
            "target_id": "MATH_4_2_028",
            "relation_type": "进阶关系",
            "weight": 0.85,
            "description": "百分数基础是学习比例的前提"
        },
        {
            "source_id": "MATH_5_2_020",
            "target_id": "MATH_5_2_021",
            "relation_type": "应用关系",
            "weight": 0.7,
            "description": "立体几何知识在分数计算中的应用"
        },
        {
            "source_id": "MATH_4_2_028",
            "target_id": "MATH_5_2_022",
            "relation_type": "进阶关系",
            "weight": 0.9,
            "description": "从比例初步到正反比例的深入"
        }
    ]
    
    # 添加新节点
    for node in new_nodes:
        if node["id"] not in [n["id"] for n in existing_graph["nodes"]]:
            existing_graph["nodes"].append(node)
    
    # 添加新边
    for edge in new_edges:
        if edge not in existing_graph["edges"]:
            existing_graph["edges"].append(edge)
    
    print(f"数学知识图谱更新完成：新增{len(new_nodes)}个节点，{len(new_edges)}条边")
    return existing_graph

def update_english_knowledge_graph(existing_graph):
    """更新英语知识图谱"""
    # 添加2026年教材调整的新内容
    new_nodes = [
        {
            "id": "ENG_4_2_031",
            "name": "跨文化交际词汇",
            "standard_code": "苏教版英语四年级下册P80",
            "subject": "英语",
            "grade": "四年级",
            "difficulty": 0.65,
            "category": "文化词汇",
            "prerequisites": ["ENG_4_2_030"],
            "related_skills": ["文化理解", "交际策略"],
            "keywords": ["culture", "customs", "festivals", "tradition"],
            "description": "2026年教材调整：强化跨文化交际意识培养"
        },
        {
            "id": "ENG_5_2_026",
            "name": "科技词汇前置",
            "standard_code": "苏教版英语五年级下册P95",
            "subject": "英语",
            "grade": "五年级",
            "difficulty": 0.75,
            "category": "科技词汇",
            "prerequisites": ["ENG_5_2_025"],
            "related_skills": ["科技阅读", "技术理解"],
            "keywords": ["ai", "robot", "computer", "technology"],
            "description": "2026年教材调整：科技词汇前置到五年级"
        },
        {
            "id": "ENG_6_2_003",
            "name": "新时代主题词汇",
            "standard_code": "苏教版英语六年级下册P45",
            "subject": "英语",
            "grade": "六年级",
            "difficulty": 0.85,
            "category": "主题词汇",
            "prerequisites": ["ENG_6_1_002"],
            "related_skills": ["主题阅读", "综合表达"],
            "keywords": ["environment", "sustainability", "innovation", "globalization"],
            "description": "2026年教材调整：增加新时代主题词汇学习"
        },
        {
            "id": "ENG_4_1_030",
            "name": "真实场景对话应用",
            "standard_code": "苏教版英语四年级上册P70",
            "subject": "英语",
            "grade": "四年级",
            "difficulty": 0.6,
            "category": "口语应用",
            "prerequisites": ["ENG_4_1_025"],
            "related_skills": ["情景对话", "实际应用"],
            "keywords": ["shopping dialogue", "restaurant conversation", "daily communication"],
            "description": "2026年教学重点：强化英语在真实场景中的应用能力"
        }
    ]
    
    new_edges = [
        {
            "source_id": "ENG_4_2_030",
            "target_id": "ENG_4_2_031",
            "relation_type": "进阶关系",
            "weight": 0.8,
            "description": "从基础口语到跨文化交际的进阶"
        },
        {
            "source_id": "ENG_5_2_025",
            "target_id": "ENG_5_2_026",
            "relation_type": "应用关系",
            "weight": 0.75,
            "description": "文化意识在科技词汇学习中的应用"
        },
        {
            "source_id": "ENG_4_1_025",
            "target_id": "ENG_4_1_030",
            "relation_type": "进阶关系",
            "weight": 0.7,
            "description": "从基础对话到真实场景应用的提升"
        }
    ]
    
    # 添加新节点
    for node in new_nodes:
        if node["id"] not in [n["id"] for n in existing_graph["nodes"]]:
            existing_graph["nodes"].append(node)
    
    # 添加新边
    for edge in new_edges:
        if edge not in existing_graph["edges"]:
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

def main():
    print("开始更新语数外三科知识图谱...")
    print(f"更新时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 文件路径
    chinese_path = "src/学科插件/语文插件/knowledge_graph.json"
    math_path = "src/数学错题诊断引擎/data/knowledge_graph.json"
    english_path = "src/学科插件/英语插件/knowledge_graph.json"
    
    # 备份原始文件
    backup_dir = "temp/backup_knowledge_20260313"
    os.makedirs(backup_dir, exist_ok=True)
    
    import shutil
    for path in [chinese_path, math_path, english_path]:
        if os.path.exists(path):
            shutil.copy2(path, os.path.join(backup_dir, os.path.basename(path)))
    
    # 更新语文知识图谱
    print("\n1. 更新语文知识图谱...")
    try:
        chinese_graph = load_graph(chinese_path)
        chinese_graph = update_chinese_knowledge_graph(chinese_graph)
        save_graph(chinese_path, chinese_graph)
        print(f"语文知识图谱已保存到：{chinese_path}")
    except Exception as e:
        print(f"语文知识图谱更新失败：{e}")
    
    # 更新数学知识图谱
    print("\n2. 更新数学知识图谱...")
    try:
        math_graph = load_graph(math_path)
        math_graph = update_math_knowledge_graph(math_graph)
        save_graph(math_path, math_graph)
        print(f"数学知识图谱已保存到：{math_path}")
    except Exception as e:
        print(f"数学知识图谱更新失败：{e}")
    
    # 更新英语知识图谱
    print("\n3. 更新英语知识图谱...")
    try:
        english_graph = load_graph(english_path)
        english_graph = update_english_knowledge_graph(english_graph)
        save_graph(english_path, english_graph)
        print(f"英语知识图谱已保存到：{english_path}")
    except Exception as e:
        print(f"英语知识图谱更新失败：{e}")
    
    print("\n知识图谱更新完成！")
    print(f"原始文件备份在：{backup_dir}")

if __name__ == "__main__":
    main()