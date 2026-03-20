#!/usr/bin/env python3
import json
import os

# 读取现有知识图谱
file_path = "src/学科插件/英语插件/knowledge_graph.json"
with open(file_path, 'r', encoding='utf-8') as f:
    data = json.load(f)

# 现有节点
existing_nodes = data["nodes"]
existing_edges = data["edges"]

# 添加新的语法节点
new_grammar_nodes = [
    {
        "id": "ENG_GRAM_001",
        "name": "冠词用法",
        "standard_code": "苏教版英语语法补充P1",
        "subject": "英语",
        "grade": "三年级",
        "difficulty": 0.4,
        "category": "语法知识",
        "prerequisites": [],
        "related_skills": ["冠词选择", "名词修饰"],
        "keywords": ["a", "an", "the"]
    },
    {
        "id": "ENG_GRAM_002",
        "name": "代词用法",
        "standard_code": "苏教版英语语法补充P2",
        "subject": "英语",
        "grade": "三年级",
        "difficulty": 0.45,
        "category": "语法知识",
        "prerequisites": ["ENG_GRAM_001"],
        "related_skills": ["人称表达", "物主表达"],
        "keywords": ["I", "you", "he", "she", "it", "we", "they", "my", "your", "his", "her"]
    },
    {
        "id": "ENG_GRAM_003",
        "name": "连词用法",
        "standard_code": "苏教版英语语法补充P3",
        "subject": "英语",
        "grade": "四年级",
        "difficulty": 0.55,
        "category": "语法知识",
        "prerequisites": ["ENG_GRAM_002"],
        "related_skills": ["句子连接", "逻辑表达"],
        "keywords": ["and", "but", "or", "so", "because", "if", "when"]
    },
    {
        "id": "ENG_GRAM_004",
        "name": "感叹句结构",
        "standard_code": "苏教版英语语法补充P4",
        "subject": "英语",
        "grade": "四年级",
        "difficulty": 0.6,
        "category": "语法知识",
        "prerequisites": ["ENG_GRAM_003"],
        "related_skills": ["情感表达", "强调表达"],
        "keywords": ["what", "how", "wow", "amazing", "wonderful"]
    },
    {
        "id": "ENG_GRAM_005",
        "name": "祈使句结构",
        "standard_code": "苏教版英语语法补充P5",
        "subject": "英语",
        "grade": "五年级",
        "difficulty": 0.65,
        "category": "语法知识",
        "prerequisites": ["ENG_GRAM_004"],
        "related_skills": ["命令表达", "请求表达"],
        "keywords": ["please", "don't", "let's", "be quiet", "stand up"]
    },
    {
        "id": "ENG_GRAM_006",
        "name": "现在完成时",
        "standard_code": "苏教版英语语法补充P6",
        "subject": "英语",
        "grade": "五年级",
        "difficulty": 0.75,
        "category": "语法知识",
        "prerequisites": ["ENG_GRAM_005"],
        "related_skills": ["完成时态", "经验表达"],
        "keywords": ["have done", "has done", "already", "yet", "ever", "never"]
    },
    {
        "id": "ENG_GRAM_007",
        "name": "过去完成时",
        "standard_code": "苏教版英语语法补充P7",
        "subject": "英语",
        "grade": "六年级",
        "difficulty": 0.85,
        "category": "语法知识",
        "prerequisites": ["ENG_GRAM_006"],
        "related_skills": ["过去完成", "时间顺序"],
        "keywords": ["had done", "before", "after", "when"]
    },
    {
        "id": "ENG_GRAM_008",
        "name": "将来完成时",
        "standard_code": "苏教版英语语法补充P8",
        "subject": "英语",
        "grade": "六年级",
        "difficulty": 0.9,
        "category": "语法知识",
        "prerequisites": ["ENG_GRAM_007"],
        "related_skills": ["将来完成", "预期表达"],
        "keywords": ["will have done", "by tomorrow", "by next week"]
    },
    {
        "id": "ENG_GRAM_009",
        "name": "被动语态",
        "standard_code": "苏教版英语语法补充P9",
        "subject": "英语",
        "grade": "六年级",
        "difficulty": 0.95,
        "category": "语法知识",
        "prerequisites": ["ENG_GRAM_008"],
        "related_skills": ["被动表达", "动作承受"],
        "keywords": ["be done", "is done", "was done", "will be done"]
    },
    {
        "id": "ENG_GRAM_010",
        "name": "条件句",
        "standard_code": "苏教版英语语法补充P10",
        "subject": "英语",
        "grade": "六年级",
        "difficulty": 1.0,
        "category": "语法知识",
        "prerequisites": ["ENG_GRAM_009"],
        "related_skills": ["条件表达", "假设情景"],
        "keywords": ["if", "would", "could", "might", "unless"]
    },
    {
        "id": "ENG_GRAM_011",
        "name": "直接引语和间接引语",
        "standard_code": "苏教版英语语法补充P11",
        "subject": "英语",
        "grade": "六年级",
        "difficulty": 1.0,
        "category": "语法知识",
        "prerequisites": ["ENG_GRAM_010"],
        "related_skills": ["引语转换", "人称变化"],
        "keywords": ["said", "told", "asked", "quotation marks", "reported speech"]
    },
    {
        "id": "ENG_GRAM_012",
        "name": "情态动词",
        "standard_code": "苏教版英语语法补充P12",
        "subject": "英语",
        "grade": "六年级",
        "difficulty": 1.0,
        "category": "语法知识",
        "prerequisites": ["ENG_GRAM_011"],
        "related_skills": ["情态表达", "语气表达"],
        "keywords": ["can", "could", "may", "might", "must", "should", "would", "ought to"]
    },
    {
        "id": "ENG_GRAM_013",
        "name": "动词不定式",
        "standard_code": "苏教版英语语法补充P13",
        "subject": "英语",
        "grade": "六年级",
        "difficulty": 1.0,
        "category": "语法知识",
        "prerequisites": ["ENG_GRAM_012"],
        "related_skills": ["不定式运用", "目的表达"],
        "keywords": ["to do", "want to", "like to", "need to", "try to", "hope to"]
    }
]

# 添加新边
new_edges = [
    {
        "source_id": "ENG_6_4_002",
        "target_id": "ENG_GRAM_001",
        "relation_type": "语法关联",
        "weight": 0.7,
        "description": "名词复数规则与冠词用法的关联"
    },
    {
        "source_id": "ENG_GRAM_001",
        "target_id": "ENG_GRAM_002",
        "relation_type": "语法进阶",
        "weight": 0.8,
        "description": "冠词用法到代词用法的进阶"
    },
    {
        "source_id": "ENG_GRAM_002",
        "target_id": "ENG_GRAM_003",
        "relation_type": "语法扩展",
        "weight": 0.8,
        "description": "代词用法到连词用法的扩展"
    },
    {
        "source_id": "ENG_GRAM_003",
        "target_id": "ENG_GRAM_004",
        "relation_type": "结构关系",
        "weight": 0.8,
        "description": "连词用法与感叹句结构的关联"
    },
    {
        "source_id": "ENG_GRAM_004",
        "target_id": "ENG_GRAM_005",
        "relation_type": "句型关系",
        "weight": 0.8,
        "description": "感叹句与祈使句的句型关联"
    },
    {
        "source_id": "ENG_GRAM_005",
        "target_id": "ENG_GRAM_006",
        "relation_type": "时态关系",
        "weight": 0.9,
        "description": "祈使句与现在完成时的关联"
    },
    {
        "source_id": "ENG_GRAM_006",
        "target_id": "ENG_GRAM_007",
        "relation_type": "时态进阶",
        "weight": 0.9,
        "description": "现在完成时到过去完成时的进阶"
    },
    {
        "source_id": "ENG_GRAM_007",
        "target_id": "ENG_GRAM_008",
        "relation_type": "时态扩展",
        "weight": 0.9,
        "description": "过去完成时到将来完成时的扩展"
    },
    {
        "source_id": "ENG_GRAM_008",
        "target_id": "ENG_GRAM_009",
        "relation_type": "语态关系",
        "weight": 0.9,
        "description": "完成时与被动语态的关联"
    },
    {
        "source_id": "ENG_GRAM_009",
        "target_id": "ENG_GRAM_010",
        "relation_type": "句型进阶",
        "weight": 0.9,
        "description": "被动语态与条件句的关联"
    },
    {
        "source_id": "ENG_GRAM_010",
        "target_id": "ENG_GRAM_011",
        "relation_type": "引语关系",
        "weight": 0.9,
        "description": "条件句与引语转换的关联"
    },
    {
        "source_id": "ENG_GRAM_011",
        "target_id": "ENG_GRAM_012",
        "relation_type": "情态关联",
        "weight": 0.9,
        "description": "引语与情态动词的关联"
    },
    {
        "source_id": "ENG_GRAM_012",
        "target_id": "ENG_GRAM_013",
        "relation_type": "动词形式",
        "weight": 0.9,
        "description": "情态动词与不定式的关联"
    }
]

# 合并节点和边
data["nodes"] = existing_nodes + new_grammar_nodes
data["edges"] = existing_edges + new_edges

# 保存更新后的文件
with open(file_path, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"知识图谱已更新: {len(data['nodes'])} 个节点, {len(data['edges'])} 条边")
print(f"语法节点数量: {len(new_grammar_nodes)}")