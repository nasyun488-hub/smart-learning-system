#!/usr/bin/env python3
"""
知识点库更新脚本
基于2026年春季苏教版教材调整，更新语数外学科知识点库
"""

import json
import os
from datetime import datetime

def load_json_file(filepath):
    """加载JSON文件"""
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def save_json_file(filepath, data):
    """保存JSON文件"""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def update_chinese_knowledge_graph():
    """更新语文知识点库"""
    print("更新语文知识点库...")
    
    # 加载现有知识图谱
    graph_file = "src/学科插件/语文插件/knowledge_graph.json"
    existing_data = load_json_file(graph_file)
    
    if not existing_data:
        print(f"未找到文件: {graph_file}")
        return
    
    nodes = existing_data.get("nodes", [])
    edges = existing_data.get("edges", [])
    
    # 基于2026年春季教材调整，新增知识点
    new_nodes = [
        {
            "id": "CHI_3_2_020",
            "name": "寓言辨伪智慧",
            "standard_code": "苏教版语文三年级下册P15",
            "subject": "语文",
            "grade": "三年级",
            "difficulty": 0.5,
            "prerequisites": ["CHI_3_1_005"],
            "related_skills": ["阅读理解", "批判性思维"],
            "keywords": ["会摇尾巴的狼", "寓言", "辨伪", "智慧"]
        },
        {
            "id": "CHI_3_2_021",
            "name": "科学观察实证",
            "standard_code": "苏教版语文三年级下册P22",
            "subject": "语文",
            "grade": "三年级",
            "difficulty": 0.6,
            "prerequisites": ["CHI_3_1_008"],
            "related_skills": ["科学观察", "实证精神"],
            "keywords": ["石蜂", "法布尔", "科学观察", "昆虫记"]
        },
        {
            "id": "CHI_3_2_022",
            "name": "想象训练与创作",
            "standard_code": "苏教版语文三年级下册P30",
            "subject": "语文",
            "grade": "三年级",
            "difficulty": 0.4,
            "prerequisites": ["CHI_3_1_012"],
            "related_skills": ["想象力", "创意写作"],
            "keywords": ["胡萝卜先生的长胡子", "想象训练", "习作例文"]
        },
        {
            "id": "CHI_4_2_015",
            "name": "高阶思维训练",
            "standard_code": "苏教版语文四年级下册P40",
            "subject": "语文",
            "grade": "四年级",
            "difficulty": 0.7,
            "prerequisites": ["CHI_4_1_010"],
            "related_skills": ["逻辑思维", "分析能力"],
            "keywords": ["语文园地", "思维训练", "综合能力"]
        }
    ]
    
    # 添加新节点
    for new_node in new_nodes:
        if not any(node["id"] == new_node["id"] for node in nodes):
            nodes.append(new_node)
            print(f"添加语文知识点: {new_node['name']}")
    
    # 添加关联边
    new_edges = [
        {"from": "CHI_3_1_005", "to": "CHI_3_2_020", "type": "prerequisite"},
        {"from": "CHI_3_1_008", "to": "CHI_3_2_021", "type": "prerequisite"},
        {"from": "CHI_3_1_012", "to": "CHI_3_2_022", "type": "prerequisite"},
        {"from": "CHI_4_1_010", "to": "CHI_4_2_015", "type": "prerequisite"}
    ]
    
    for new_edge in new_edges:
        if not any(edge["from"] == new_edge["from"] and edge["to"] == new_edge["to"] for edge in edges):
            edges.append(new_edge)
    
    # 保存更新后的知识图谱
    existing_data["nodes"] = nodes
    existing_data["edges"] = edges
    save_json_file(graph_file, existing_data)
    
    print(f"语文知识点库更新完成，当前共 {len(nodes)} 个节点，{len(edges)} 条边")

def update_math_knowledge_graph():
    """更新数学知识点库"""
    print("更新数学知识点库...")
    
    # 加载现有知识图谱
    graph_file = "src/数学错题诊断引擎/data/knowledge_graph.json"
    existing_data = load_json_file(graph_file)
    
    if not existing_data:
        print(f"未找到文件: {graph_file}")
        return
    
    nodes = existing_data.get("nodes", [])
    
    # 基于2026年春季教材调整，新增知识点（四、五年级内容前移）
    new_nodes = [
        # 四年级新增小数内容（原五年级上）
        {
            "id": "MATH_4_2_025",
            "name": "小数的意义和性质",
            "standard_code": "苏教版数学四年级下册P85",
            "subject": "数学",
            "grade": "四年级",
            "difficulty": 0.7,
            "prerequisites": ["MATH_4_1_015"],
            "related_skills": ["小数读写", "小数比较", "小数性质"],
            "description": "2026年春教材调整：原五年级上册内容前移至四年级下册"
        },
        {
            "id": "MATH_4_2_026",
            "name": "小数加法和减法",
            "standard_code": "苏教版数学四年级下册P95",
            "subject": "数学",
            "grade": "四年级",
            "difficulty": 0.8,
            "prerequisites": ["MATH_4_2_025"],
            "related_skills": ["小数加法", "小数减法", "进位退位"],
            "description": "2026年春教材调整：小数计算能力的第一道关键线"
        },
        # 五年级新增内容（原六年级上）
        {
            "id": "MATH_5_2_020",
            "name": "长方体和正方体",
            "standard_code": "苏教版数学五年级下册P110",
            "subject": "数学",
            "grade": "五年级",
            "difficulty": 0.9,
            "prerequisites": ["MATH_5_1_018"],
            "related_skills": ["立体图形", "表面积", "体积计算"],
            "description": "2026年春教材调整：原六年级上册重难点内容提前"
        },
        {
            "id": "MATH_5_2_021",
            "name": "分数乘法",
            "standard_code": "苏教版数学五年级下册P125",
            "subject": "数学",
            "grade": "五年级",
            "difficulty": 0.85,
            "prerequisites": ["MATH_5_1_016"],
            "related_skills": ["分数乘整数", "分数乘分数", "约分计算"],
            "description": "2026年春教材调整：为六年级分数除法打下基础"
        },
        # 三年级新增实操要求
        {
            "id": "MATH_3_2_015",
            "name": "垂线与平行线作图",
            "standard_code": "苏教版数学三年级下册P65",
            "subject": "数学",
            "grade": "三年级",
            "difficulty": 0.6,
            "prerequisites": ["MATH_3_1_020"],
            "related_skills": ["尺规作图", "几何直观", "空间想象"],
            "description": "2026年春教材调整：几何门槛提高，增加实操要求"
        }
    ]
    
    # 添加新节点
    for new_node in new_nodes:
        if not any(node["id"] == new_node["id"] for node in nodes):
            nodes.append(new_node)
            print(f"添加数学知识点: {new_node['name']}")
    
    # 保存更新后的知识图谱
    existing_data["nodes"] = nodes
    save_json_file(graph_file, existing_data)
    
    print(f"数学知识点库更新完成，当前共 {len(nodes)} 个节点")

def update_english_knowledge_graph():
    """更新英语知识点库"""
    print("更新英语知识点库...")
    
    # 加载现有知识图谱
    graph_file = "src/学科插件/英语插件/knowledge_graph.json"
    existing_data = load_json_file(graph_file)
    
    if not existing_data:
        print(f"未找到文件: {graph_file}")
        return
    
    nodes = existing_data.get("nodes", [])
    
    # 基于2026年教育政策调整，新增素养导向内容
    new_nodes = [
        {
            "id": "ENG_4_2_030",
            "name": "真实场景口语应用",
            "standard_code": "苏教版英语四年级下册P75",
            "subject": "英语",
            "grade": "四年级",
            "difficulty": 0.6,
            "category": "口语交际",
            "prerequisites": ["ENG_4_1_025"],
            "related_skills": ["听力理解", "口语表达", "情景反应"],
            "keywords": ["shopping", "asking for directions", "daily conversation"],
            "description": "2026年教育政策：强调英语工具属性，注重真实场景运用"
        },
        {
            "id": "ENG_5_2_025",
            "name": "跨文化交际意识",
            "standard_code": "苏教版英语五年级下册P90",
            "subject": "英语",
            "grade": "五年级",
            "difficulty": 0.7,
            "category": "文化意识",
            "prerequisites": ["ENG_5_1_020"],
            "related_skills": ["文化理解", "交际策略", "多元视角"],
            "keywords": ["culture", "customs", "festivals", "communication"],
            "description": "新课标要求：培养跨文化交际能力，增强文化自信"
        },
        {
            "id": "ENG_6_2_020",
            "name": "人工智能英语应用",
            "standard_code": "苏教版英语六年级下册P105",
            "subject": "英语",
            "grade": "六年级",
            "difficulty": 0.75,
            "category": "科技英语",
            "prerequisites": ["ENG_6_1_015"],
            "related_skills": ["科技词汇", "说明文阅读", "技术交流"],
            "keywords": ["AI", "technology", "innovation", "digital"],
            "description": "教育数字化转型：融入人工智能通识教育内容"
        }
    ]
    
    # 添加新节点
    for new_node in new_nodes:
        if not any(node["id"] == new_node["id"] for node in nodes):
            nodes.append(new_node)
            print(f"添加英语知识点: {new_node['name']}")
    
    # 保存更新后的知识图谱
    existing_data["nodes"] = nodes
    save_json_file(graph_file, existing_data)
    
    print(f"英语知识点库更新完成，当前共 {len(nodes)} 个节点")

def create_exercise_resources():
    """创建习题资源库"""
    print("创建习题资源库...")
    
    # 创建资源目录
    resources_dir = "src/资源管理/习题库"
    os.makedirs(resources_dir, exist_ok=True)
    
    # 语文习题（10道）
    chinese_exercises = {
        "subject": "语文",
        "grade": "三年级",
        "exercises": [
            {
                "id": "CHI_EX_001",
                "title": "《会摇尾巴的狼》阅读理解",
                "question": "故事中的狼为什么要摇尾巴？它想达到什么目的？",
                "answer": "狼摇尾巴是为了假装成狗，骗取山羊的信任，以便吃掉山羊。",
                "explanation": "通过分析寓言中角色的行为动机，理解辨伪智慧的重要性。",
                "difficulty": 0.5,
                "type": "阅读理解",
                "keywords": ["寓言", "辨伪", "动机分析"]
            },
            {
                "id": "CHI_EX_002",
                "title": "法布尔《石蜂》科学观察",
                "question": "从文章中找出三个体现法布尔科学观察精神的细节描写。",
                "answer": "1. 详细记录石蜂筑巢的时间规律；2. 精确描述石蜂采集材料的过程；3. 观察石蜂遇到困难时的应对方式。",
                "explanation": "培养科学实证精神，学习如何从文本中提取关键信息。",
                "difficulty": 0.6,
                "type": "信息提取",
                "keywords": ["科学观察", "细节描写", "实证精神"]
            },
            {
                "id": "CHI_EX_003",
                "title": "《胡萝卜先生的长胡子》续写",
                "question": "胡萝卜先生的长胡子还能用来做什么？请发挥想象力续写一个片段。",
                "answer": "（参考）胡萝卜先生的长胡子被小鸟妈妈借去编织鸟巢，既柔软又结实，小鸟宝宝们住得非常舒适。",
                "explanation": "训练想象力和创意写作能力，培养文学创作兴趣。",
                "difficulty": 0.4,
                "type": "创意写作",
                "keywords": ["想象力", "续写", "创意表达"]
            },
            {
                "id": "CHI_EX_004",
                "title": "高阶思维训练：观点论证",
                "question": "你认为《会摇尾巴的狼》这个故事在当今社会有什么现实意义？",
                "answer": "（参考）在信息爆炸的时代，我们需要辨伪智慧识别虚假信息，不轻易被表面现象所迷惑。",
                "explanation": "培养批判性思维和社会洞察力，将文学学习与现实生活结合。",
                "difficulty": 0.7,
                "type": "观点论证",
                "keywords": ["批判性思维", "现实意义", "社会洞察"]
            },
            {
                "id": "CHI_EX_005",
                "title": "自然观察类文本分析",
                "question": "比较《石蜂》和《暴风雨来临之前》两篇文章的观察角度有什么不同？",
                "answer": "《石蜂》采用微观、持续的跟踪观察；《暴风雨来临之前》采用宏观、瞬间的场景捕捉。",
                "explanation": "学习不同观察方法的运用，提高文本分析能力。",
                "difficulty": 0.65,
                "type": "比较分析",
                "keywords": ["观察角度", "文本比较", "分析方法"]
            },
            {
                "id": "CHI_EX_006",
                "title": "寓言寓意提炼",
                "question": "用一句话概括《会摇尾巴的狼》的核心寓意。",
                "answer": "不要被表面现象迷惑，要看清事物的本质。",
                "explanation": "训练归纳概括能力，掌握寓言阅读的核心方法。",
                "difficulty": 0.45,
                "type": "归纳概括",
                "keywords": ["寓意提炼", "概括能力", "核心思想"]
            },
            {
                "id": "CHI_EX_007",
                "title": "科学词汇理解",
                "question": "解释文中'筑巢''采集''观察'三个科学术语的含义。",
                "answer": "筑巢：动物建造住所的行为；采集：收集所需材料的过程；观察：有目的、有计划地察看记录。",
                "explanation": "掌握科学文本中的专业词汇，提高科学阅读能力。",
                "difficulty": 0.5,
                "type": "词汇理解",
                "keywords": ["科学术语", "词汇解释", "专业理解"]
            },
            {
                "id": "CHI_EX_008",
                "title": "文本结构分析",
                "question": "分析《石蜂》一文的结构特点。",
                "answer": "采用'现象观察-过程记录-结论分析'的三段式结构，逻辑清晰。",
                "explanation": "学习科学文本的结构特点，掌握文本组织方式。",
                "difficulty": 0.55,
                "type": "结构分析",
                "keywords": ["文本结构", "组织方式", "逻辑分析"]
            },
            {
                "id": "CHI_EX_009",
                "title": "情感态度把握",
                "question": "从《会摇尾巴的狼》中分析作者对狼和山羊的情感态度。",
                "answer": "对狼：批判、讽刺其虚伪狡诈；对山羊：同情其善良但缺乏判断力。",
                "explanation": "培养文学鉴赏中的情感分析能力，理解作者意图。",
                "difficulty": 0.6,
                "type": "情感分析",
                "keywords": ["情感态度", "作者意图", "文学鉴赏"]
            },
            {
                "id": "CHI_EX_010",
                "title": "综合应用：读后感写作",
                "question": "选择本学期新学的一篇课文，写一篇300字左右的读后感。",
                "answer": "（参考）《石蜂》让我明白科学观察需要耐心和细致，生活中处处有学问等待我们发现。",
                "explanation": "综合运用阅读理解和写作能力，实现学以致用。",
                "difficulty": 0.7,
                "type": "综合写作",
                "keywords": ["读后感", "综合应用", "学以致用"]
            }
        ]
    }
    
    # 数学习题（10道）
    math_exercises = {
        "subject": "数学",
        "grade": "四年级",
        "exercises": [
            {
                "id": "MATH_EX_001",
                "title": "小数意义理解",
                "question": "0.25表示什么意思？请用分数和图示两种方式说明。",
                "answer": "0.25表示25/100或1/4，图示：将一个正方形分成100份，取其中25份。",
                "explanation": "理解小数的分数含义，建立数形结合思想。",
                "difficulty": 0.6,
                "type": "概念理解",
                "keywords": ["小数意义", "分数表示", "数形结合"]
            },
            {
                "id": "MATH_EX_002",
                "title": "小数比较大小",
                "question": "比较0.35、0.305、0.4、0.350的大小，并按从大到小排列。",
                "answer": "0.4 > 0.35 = 0.350 > 0.305",
                "explanation": "掌握小数比较的方法，注意末尾零不影响大小。",
                "difficulty": 0.5,
                "type": "计算比较",
                "keywords": ["小数比较", "大小排列", "末尾零"]
            },
            {
                "id": "MATH_EX_003",
                "title": "小数加法计算",
                "question": "计算：3.25 + 1.78 + 0.45 = ?",
                "answer": "5.48",
                "explanation": "小数加法要对齐小数点，注意进位规则。",
                "difficulty": 0.55,
                "type": "计算题",
                "keywords": ["小数加法", "进位规则", "小数点对齐"]
            },
            {
                "id": "MATH_EX_004",
                "title": "小数减法应用",
                "question": "小明有15.6元，买书花了8.75元，还剩多少钱？",
                "answer": "6.85元",
                "explanation": "小数减法在实际生活中的应用，注意借位规则。",
                "difficulty": 0.5,
                "type": "应用题",
                "keywords": ["小数减法", "实际问题", "借位规则"]
            },
            {
                "id": "MATH_EX_005",
                "title": "垂线作图",
                "question": "过直线外一点P，作已知直线l的垂线。",
                "answer": "（作图步骤）1. 以P为圆心，适当长为半径画弧交直线l于A、B两点；2. 分别以A、B为圆心，大于AB/2的相同长度为半径画弧，两弧交于点Q；3. 连接PQ，即为所求垂线。",
                "explanation": "掌握尺规作垂线的基本方法，培养几何作图能力。",
                "difficulty": 0.65,
                "type": "作图题",
                "keywords": ["垂线作图", "尺规作图", "几何技能"]
            },
            {
                "id": "MATH_EX_006",
                "title": "平行线判定",
                "question": "根据图形，判断哪两条直线是平行线，并说明理由。",
                "answer": "（根据具体图形）直线a∥直线b，因为同位角相等（或内错角相等，或同旁内角互补）。",
                "explanation": "掌握平行线的判定方法，培养几何推理能力。",
                "difficulty": 0.7,
                "type": "推理题",
                "keywords": ["平行线判定", "几何推理", "角的关系"]
            },
            {
                "id": "MATH_EX_007",
                "title": "长方体表面积",
                "question": "一个长方体长8cm、宽5cm、高3cm，求它的表面积。",
                "answer": "158cm²",
                "explanation": "长方体表面积=2×(长×宽+长×高+宽×高)",
                "difficulty": 0.6,
                "type": "计算题",
                "keywords": ["长方体", "表面积", "公式应用"]
            },
            {
                "id": "MATH_EX_008",
                "title": "分数乘法概念",
                "question": "3/5 × 2/3 表示什么意思？请用图示说明。",
                "answer": "表示将整体平均分成5份取3份，再将其平均分成3份取2份，结果相当于整体的6/15或2/5。",
                "explanation": "理解分数乘法的意义，建立分数运算的直观理解。",
                "difficulty": 0.75,
                "type": "概念理解",
                "keywords": ["分数乘法", "意义理解", "图示说明"]
            },
            {
                "id": "MATH_EX_009",
                "title": "综合应用题",
                "question": "学校长方形操场长75.5米，宽48.3米，小明绕操场跑3圈，一共跑了多少米？",
                "answer": "743.4米",
                "explanation": "先求操场周长：(75.5+48.3)×2=247.8米，再乘3圈。",
                "difficulty": 0.65,
                "type": "综合应用题",
                "keywords": ["周长计算", "小数运算", "实际问题"]
            },
            {
                "id": "MATH_EX_010",
                "title": "几何综合题",
                "question": "在长方形ABCD中，AB=6cm，BC=4cm，过点C作CE⊥BD于E，求CE的长度。",
                "answer": "2.4cm",
                "explanation": "利用相似三角形或面积法求解，BD=√(6²+4²)=√52，三角形BCD面积=½×6×4=12，CE=2×面积÷BD。",
                "difficulty": 0.8,
                "type": "几何综合题",
                "keywords": ["几何综合", "相似三角形", "面积法"]
            }
        ]
    }
    
    # 英语习题（10道）
    english_exercises = {
        "subject": "英语",
        "grade": "五年级",
        "exercises": [
            {
                "id": "ENG_EX_001",
                "title": "真实场景对话",
                "question": "在商店购物时，如何用英语询问价格和尺寸？请编写一段对话。",
                "answer": "A: Excuse me, how much is this T-shirt? B: It's 25 dollars. A: What sizes do you have? B: We have small, medium and large.",
                "explanation": "培养实际交际能力，掌握购物场景常用表达。",
                "difficulty": 0.5,
                "type": "情景对话",
                "keywords": ["购物场景", "询问价格", "实用英语"]
            },
            {
                "id": "ENG_EX_002",
                "title": "跨文化节日理解",
                "question": "比较中国的春节和西方的圣诞节有哪些相似和不同之处？",
                "answer": "相似：家庭团聚、传统食物、互赠礼物；不同：春节注重拜年、红包，圣诞节有圣诞老人、圣诞树。",
                "explanation": "培养跨文化意识，理解不同文化的节日传统。",
                "difficulty": 0.6,
                "type": "文化比较",
                "keywords": ["跨文化", "节日比较", "文化理解"]
            },
            {
                "id": "ENG_EX_003",
                "title": "人工智能词汇",
                "question": "解释以下科技词汇：AI, algorithm, data science, machine learning",
                "answer": "AI: 人工智能；algorithm: 算法；data science: 数据科学；machine learning: 机器学习。",
                "explanation": "掌握科技英语词汇，适应教育数字化转型。",
                "difficulty": 0.55,
                "type": "词汇理解",
                "keywords": ["科技词汇", "人工智能", "专业术语"]
            },
            {
                "id": "ENG_EX_004",
                "title": "听力理解训练",
                "question": "听一段关于天气的对话，回答问题：明天天气如何？建议带什么？",
                "answer": "明天有雨，建议带伞和雨衣。",
                "explanation": "提高听力理解能力，掌握关键信息提取技巧。",
                "difficulty": 0.5,
                "type": "听力训练",
                "keywords": ["听力理解", "信息提取", "实用场景"]
            },
            {
                "id": "ENG_EX_005",
                "title": "口语表达训练",
                "question": "请用英语介绍你的家乡，包括位置、特色和推荐游览的地方。",
                "answer": "My hometown is Nanjing, it's the capital of Jiangsu province. It's famous for its history, delicious food like duck blood soup, and beautiful places like Confucius Temple and Purple Mountain.",
                "explanation": "培养口语表达能力，学习如何有条理地介绍事物。",
                "difficulty": 0.6,
                "type": "口语表达",
                "keywords": ["口语介绍", "家乡描述", "表达训练"]
            },
            {
                "id": "ENG_EX_006",
                "title": "阅读理解：科技短文",
                "question": "阅读关于机器学习的短文，回答：机器学习的主要应用领域有哪些？",
                "answer": "图像识别、语音识别、自然语言处理、推荐系统、自动驾驶等。",
                "explanation": "提高科技英语阅读能力，了解前沿技术应用。",
                "difficulty": 0.65,
                "type": "科技阅读",
                "keywords": ["科技阅读", "机器学习", "应用领域"]
            },
            {
                "id": "ENG_EX_007",
                "title": "写作训练：邮件写作",
                "question": "给你的外国笔友写一封电子邮件，介绍你最近参加的一次学校活动。",
                "answer": "Dear Tom, Last week our school held a science fair. I made a model robot. It was fun! How are things with you? Best, Li Ming",
                "explanation": "掌握英语邮件写作格式，培养书面交际能力。",
                "difficulty": 0.55,
                "type": "写作训练",
                "keywords": ["邮件写作", "书面表达", "交际能力"]
            },
            {
                "id": "ENG_EX_008",
                "title": "语法训练：时态应用",
                "question": "用适当时态填空：I ______ (study) English for three years. Next month I ______ (take) an English test.",
                "answer": "have been studying, will take",
                "explanation": "掌握现在完成进行时和一般将来时的用法区别。",
                "difficulty": 0.6,
                "type": "语法训练",
                "keywords": ["时态应用", "语法训练", "现在完成进行时"]
            },
            {
                "id": "ENG_EX_009",
                "title": "综合能力：项目介绍",
                "question": "假设你要参加英语演讲比赛，请准备一段关于环保的2分钟演讲。",
                "answer": "Good morning everyone. Today I want to talk about protecting our environment. We can reduce plastic use, recycle waste, and plant more trees. Every small action counts!",
                "explanation": "培养综合语言运用能力，包括演讲技巧和内容组织。",
                "difficulty": 0.7,
                "type": "综合训练",
                "keywords": ["演讲训练", "综合能力", "环保主题"]
            },
            {
                "id": "ENG_EX_010",
                "title": "文化交际：礼仪差异",
                "question": "中西方在餐桌礼仪上有哪些主要区别？请列举三条。",
                "answer": "1. 中国用筷子，西方用刀叉；2. 中国喜欢共餐，西方喜欢分餐；3. 中国注重敬酒，西方注重碰杯礼仪。",
                "explanation": "了解文化差异，提高跨文化交际能力。",
                "difficulty": 0.6,
                "type": "文化交际",
                "keywords": ["文化差异", "餐桌礼仪", "跨文化交际"]
            }
        ]
    }
    
    # 保存习题资源
    save_json_file(f"{resources_dir}/语文习题库_三年级.json", chinese_exercises)
    save_json_file(f"{resources_dir}/数学习题库_四年级.json", math_exercises)
    save_json_file(f"{resources_dir}/英语习题库_五年级.json", english_exercises)
    
    print(f"习题资源库创建完成，共创建：")
    print(f"  - 语文习题：10道（三年级）")
    print(f"  - 数学习题：10道（四年级）") 
    print(f"  - 英语习题：10道（五年级）")

def main():
    """主函数"""
    print("=" * 60)
    print("小学生语数外智能伴学系统 - 知识点库更新")
    print(f"更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # 更新知识点库
    update_chinese_knowledge_graph()
    print("-" * 40)
    
    update_math_knowledge_graph()
    print("-" * 40)
    
    update_english_knowledge_graph()
    print("-" * 40)
    
    # 创建习题资源
    create_exercise_resources()
    print("-" * 40)
    
    print("所有更新任务完成！")
    print("=" * 60)

if __name__ == "__main__":
    main()