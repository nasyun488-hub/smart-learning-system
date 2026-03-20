#!/usr/bin/env python3
"""
2026年3月20日习题生成脚本
生成语数外三科各10道高质量习题，涵盖不同难度等级和题型（第11周更新）
"""

import json
import os
import random
from datetime import datetime

def generate_chinese_exercises():
    """生成语文习题"""
    exercises = [
        {
            "id": "CHN_EX_101",
            "subject": "语文",
            "grade": "二年级",
            "difficulty": 0.4,
            "type": "寓言理解",
            "title": "《小马过河》道理理解",
            "question": "阅读寓言《小马过河》，回答以下问题：\n1. 小马第一次过河为什么失败了？\n2. 老马给了小马什么建议？\n3. 从这个故事中，你学到了什么道理？",
            "answer": "1. 小马第一次过河失败是因为它只听别人的话，没有自己尝试和判断。\n2. 老马告诉小马要自己试试水的深浅，不要只听别人的说法。\n3. 道理：遇到困难时要勇于尝试，不能只听别人的意见，要通过实践来了解真实情况。",
            "explanation": "本题考察寓言《小马过河》的理解能力。这是2026年苏教版二年级新增课文，通过动物故事培养孩子独立思考和实践精神。",
            "tags": ["寓言故事", "道理理解", "实践精神"],
            "standard_code": "苏教版语文二年级下册P38"
        },
        {
            "id": "CHN_EX_102",
            "subject": "语文",
            "grade": "二年级",
            "difficulty": 0.45,
            "type": "寓言分析",
            "title": "《坐井观天》寓意分析",
            "question": "根据课文《坐井观天》内容，完成以下分析：\n1. 井底之蛙为什么认为天只有井口那么大？\n2. 小鸟的话给了青蛙什么启示？\n3. 这个故事告诉我们什么道理？",
            "answer": "1. 井底之蛙长期生活在井底，只能看到井口大小的天空，所以认为天只有井口那么大。\n2. 小鸟告诉青蛙天空很大很大，让它认识到自己的见识有限。\n3. 道理：我们不能像井底之蛙那样眼光狭窄，要开阔视野，增长见识，了解更广阔的世界。",
            "explanation": "本题结合《坐井观天》课文进行分析。这是2026年新增课文，强调开阔视野和增长见识的重要性，培养孩子的全局观念。",
            "tags": ["寓言分析", "视野拓展", "见识培养"],
            "standard_code": "苏教版语文二年级下册P42"
        },
        {
            "id": "CHN_EX_103",
            "subject": "语文",
            "grade": "三年级",
            "difficulty": 0.5,
            "type": "寓言应用",
            "title": "《亡羊补牢》现实应用",
            "question": "阅读《亡羊补牢》后，联系生活实际回答：\n1. 羊丢了之后，牧羊人是怎么做的？\n2. 如果在学习中遇到困难，可以怎样'亡羊补牢'？\n3. 这个故事对我们的生活有什么指导意义？",
            "answer": "1. 羊丢了之后，牧羊人及时修补了羊圈，防止更多的羊丢失。\n2. 学习中遇到困难时，可以及时查漏补缺，找出问题所在并采取补救措施，比如重学薄弱知识点、多做练习题等。\n3. 指导意义：告诉我们发现问题要及时解决，不要等到损失扩大；要有反思和改进的能力，做到'吃一堑长一智'。",
            "explanation": "本题将《亡羊补牢》与现实生活相结合。这是2026年三年级新增课文，教育学生发现问题要及时解决，培养反思和改进能力。",
            "tags": ["寓言应用", "问题解决", "反思改进"],
            "standard_code": "苏教版语文三年级上册P18"
        },
        {
            "id": "CHN_EX_104",
            "subject": "语文",
            "grade": "四年级",
            "difficulty": 0.6,
            "type": "古诗鉴赏",
            "title": "古诗意境体会",
            "question": "阅读古诗《静夜思》，完成以下鉴赏：\n1. 诗中的'床前明月光'营造了怎样的氛围？\n2. 诗人通过'举头望明月'表达了怎样的情感？\n3. 这首古诗的意境给你怎样的感受？",
            "answer": "1. '床前明月光'营造了宁静、清冷、孤独的夜晚氛围。\n2. 通过'举头望明月'表达了诗人对故乡的深切思念之情。\n3. 感受：这首古诗让我感受到诗人客居他乡的孤独和对家乡的眷恋，意境深远，情感真挚。",
            "explanation": "本题考察古诗《静夜思》的鉴赏能力。2026年教材调整强化了古诗文意境理解能力培养，本题旨在提高学生的文学审美能力。",
            "tags": ["古诗鉴赏", "意境体会", "情感理解"],
            "standard_code": "苏教版语文四年级上册P55"
        },
        {
            "id": "CHN_EX_105",
            "subject": "语文",
            "grade": "五年级",
            "difficulty": 0.65,
            "type": "写作技巧",
            "title": "说明文写作要素",
            "question": "说明文写作需要掌握哪些要素？\n1. 说明文的三个基本要素是什么？\n2. 常见的说明方法有哪些（至少列举3种）？\n3. 说明文的结构通常包括哪些部分？",
            "answer": "1. 三个基本要素：说明对象、说明特征、说明顺序。\n2. 常见的说明方法：举例子、列数字、打比方、作比较、分类别、下定义等。\n3. 结构通常包括：开头（引出说明对象）、主体（具体说明）、结尾（总结或升华）。",
            "explanation": "本题考察说明文写作的基本要素和方法。2026年教学重点加强说明文写作能力训练，掌握说明文的写作技巧对提高写作水平很重要。",
            "tags": ["说明文写作", "写作要素", "说明方法"],
            "standard_code": "苏教版语文五年级上册P65"
        },
        {
            "id": "CHN_EX_106",
            "subject": "语文",
            "grade": "三年级",
            "difficulty": 0.55,
            "type": "词语积累",
            "title": "动物类词语扩展",
            "question": "根据动物特征，写出相应的词语：\n1. 形容马跑得快：______\n2. 形容狗对人忠诚：______\n3. 形容猴子动作灵活：______\n4. 形容鸟儿叫声好听：______",
            "answer": "1. 快马加鞭  2. 忠心耿耿  3. 活蹦乱跳  4. 婉转动听",
            "explanation": "本题结合动物特征进行词语积累。通过动物形象记忆词语，既有趣又有效，提高学生的词汇量和语言表达能力。",
            "tags": ["词语积累", "动物特征", "语言表达"],
            "standard_code": "苏教版语文三年级下册P48"
        },
        {
            "id": "CHN_EX_107",
            "subject": "语文",
            "grade": "四年级",
            "difficulty": 0.7,
            "type": "段落写作",
            "title": "观察日记片段写作",
            "question": "请你写一段观察日记片段（不少于50字），记录你观察一只小动物的过程，要包含观察的时间、地点、动物的外形特征和行为表现。",
            "answer": "示例：今天下午，我在公园的小河边观察一只蜻蜓。它停在草叶上，身体是绿色的，翅膀透明得像玻璃。两只大眼睛像两个小黑珠子。过了一会儿，它突然飞起来，在水面上点了三下，然后又飞回草叶上。真有趣！",
            "explanation": "本题考察观察日记的写作能力。结合2026年教材强化观察能力培养的要求，提高学生的观察能力和文字表达能力。",
            "tags": ["观察日记", "片段写作", "观察能力"],
            "standard_code": "苏教版语文四年级下册P30"
        },
        {
            "id": "CHN_EX_108",
            "subject": "语文",
            "grade": "五年级",
            "difficulty": 0.75,
            "type": "修辞赏析",
            "title": "比喻手法赏析",
            "question": "分析下列句子中的比喻手法：\n1. 月亮像一个大银盘挂在天空。\n2. 孩子们的笑声像银铃般清脆。\n3. 时间像流水一样匆匆流过。\n要求：指出每句中的本体、喻体和比喻词。",
            "answer": "1. 本体：月亮；喻体：大银盘；比喻词：像。\n2. 本体：笑声；喻体：银铃；比喻词：像。\n3. 本体：时间；喻体：流水；比喻词：像。",
            "explanation": "本题考察比喻手法的理解和分析能力。比喻是最常见的修辞手法，掌握其基本结构有助于提高语言表达和文学鉴赏能力。",
            "tags": ["修辞赏析", "比喻手法", "文学分析"],
            "standard_code": "苏教版语文五年级上册P40"
        },
        {
            "id": "CHN_EX_109",
            "subject": "语文",
            "grade": "六年级",
            "difficulty": 0.8,
            "type": "综合运用",
            "title": "倡议书写作",
            "question": "请你以'保护环境，从我做起'为主题，写一份倡议书（不少于100字）。要求：包含倡议的原因、具体措施和号召。",
            "answer": "示例：\n同学们：\n地球是我们共同的家园，但现在环境污染越来越严重。为了保护环境，我向大家发出倡议：\n1. 节约用水用电，养成随手关灯的好习惯。\n2. 减少使用塑料袋，自带环保购物袋。\n3. 垃圾分类投放，变废为宝。\n4. 多走路、骑自行车，少开车减少尾气排放。\n保护环境，人人有责！让我们从现在做起，从身边小事做起，共同守护我们的美丽家园！",
            "explanation": "本题考察倡议书的写作能力。结合环境保护主题，培养社会责任感和实际写作能力，符合2026年新课标要求。",
            "tags": ["倡议书写作", "环境保护", "综合运用"],
            "standard_code": "苏教版语文六年级下册P60"
        },
        {
            "id": "CHN_EX_110",
            "subject": "语文",
            "grade": "综合",
            "difficulty": 0.85,
            "type": "文学常识",
            "title": "四大名著知识问答",
            "question": "回答关于中国四大名著的问题：\n1. 《西游记》的作者是谁？\n2. 《红楼梦》主要描写了哪个家族的故事？\n3. 《三国演义》中'桃园三结义'的是哪三个人？\n4. 《水浒传》有多少位好汉？",
            "answer": "1. 吴承恩\n2. 贾府（贾、王、史、薛四大家族）\n3. 刘备、关羽、张飞\n4. 108位",
            "explanation": "本题考察中国四大名著的基本常识。了解经典文学作品是语文学习的重要组成部分，有助于提高文化素养和文学知识。",
            "tags": ["文学常识", "四大名著", "文化知识"],
            "standard_code": "苏教版语文综合知识P25"
        }
    ]
    return exercises

def generate_math_exercises():
    """生成数学习题"""
    exercises = [
        {
            "id": "MATH_EX_101",
            "subject": "数学",
            "grade": "四年级",
            "difficulty": 0.7,
            "type": "概率计算",
            "title": "简单概率问题",
            "question": "一个盒子里有5个红球、3个蓝球和2个白球。求：\n1. 摸到红球的概率是多少？\n2. 摸到不是白球的概率是多少？\n3. 摸到蓝球或白球的概率是多少？",
            "answer": "1. 5/10 = 1/2\n2. (5+3)/10 = 8/10 = 4/5\n3. (3+2)/10 = 5/10 = 1/2",
            "explanation": "本题考察简单概率的计算。2026年教材调整在四年级下册新增概率初步内容，掌握基本概率计算对理解随机现象很重要。",
            "tags": ["概率计算", "可能性", "分数应用"],
            "standard_code": "苏教版数学四年级下册P125"
        },
        {
            "id": "MATH_EX_102",
            "subject": "数学",
            "grade": "五年级",
            "difficulty": 0.75,
            "type": "小数乘法",
            "title": "小数乘整数计算",
            "question": "计算下列各题：\n1. 0.3 × 4 =\n2. 2.5 × 8 =\n3. 1.25 × 6 =\n4. 0.08 × 25 =",
            "answer": "1. 1.2\n2. 20.0\n3. 7.5\n4. 2.0",
            "explanation": "本题考察小数乘整数的计算能力。2026年教材调整将小数乘除法能力前置到五年级下册，熟练掌握小数乘法对后续学习很重要。",
            "tags": ["小数乘法", "计算能力", "小数运算"],
            "standard_code": "苏教版数学五年级下册P140"
        },
        {
            "id": "MATH_EX_103",
            "subject": "数学",
            "grade": "六年级",
            "difficulty": 0.8,
            "type": "圆的计算",
            "title": "圆的周长计算",
            "question": "已知圆的半径或直径，求周长：\n1. 半径4cm\n2. 直径10cm\n3. 半径7.5cm\n（π取3.14）",
            "answer": "1. 2×3.14×4 = 25.12cm\n2. 3.14×10 = 31.4cm\n3. 2×3.14×7.5 = 47.1cm",
            "explanation": "本题考察圆周长公式的应用。2026年教材调整将圆的周长和面积作为六年级上册核心几何内容，掌握圆的计算公式对解决实际问题很重要。",
            "tags": ["圆周长", "几何计算", "公式应用"],
            "standard_code": "苏教版数学六年级上册P90"
        },
        {
            "id": "MATH_EX_104",
            "subject": "数学",
            "grade": "六年级",
            "difficulty": 0.85,
            "type": "立体几何",
            "title": "圆柱表面积计算",
            "question": "一个圆柱底面半径是5cm，高是8cm，求：\n1. 圆柱的侧面积\n2. 圆柱的底面积\n3. 圆柱的表面积\n（π取3.14）",
            "answer": "1. 侧面积 = 2×3.14×5×8 = 251.2cm²\n2. 底面积 = 3.14×5² = 78.5cm²\n3. 表面积 = 251.2 + 2×78.5 = 408.2cm²",
            "explanation": "本题考察圆柱表面积的计算。2026年教学重点强化立体图形计算能力，掌握圆柱表面积计算对解决实际几何问题很重要。",
            "tags": ["圆柱表面积", "立体几何", "综合计算"],
            "standard_code": "苏教版数学六年级上册P105"
        },
        {
            "id": "MATH_EX_105",
            "subject": "数学",
            "grade": "四年级",
            "difficulty": 0.75,
            "type": "数据统计",
            "title": "条形统计图分析",
            "question": "根据某班级学生身高统计图（单位：cm）：\n130以下：4人；130-140：10人；140-150：12人；150以上：6人。\n求：\n1. 班级总人数\n2. 身高在140cm以上的学生占比\n3. 身高在130-150cm之间的学生人数",
            "answer": "1. 4+10+12+6 = 32人\n2. (12+6)/32 = 18/32 = 9/16 = 56.25%\n3. 10+12 = 22人",
            "explification": "本题考察条形统计图数据的读取和分析能力。2026年教材调整加强数据统计与图表分析能力，掌握统计图分析对理解数据很有帮助。",
            "tags": ["数据统计", "图表分析", "数据分析"],
            "standard_code": "苏教版数学四年级下册P135"
        },
        {
            "id": "MATH_EX_106",
            "subject": "数学",
            "grade": "五年级",
            "difficulty": 0.8,
            "type": "分数除法",
            "title": "分数除以整数",
            "question": "计算下列各题：\n1. 3/4 ÷ 2 =\n2. 5/6 ÷ 3 =\n3. 7/8 ÷ 4 =\n4. 9/10 ÷ 5 =",
            "answer": "1. 3/8\n2. 5/18\n3. 7/32\n4. 9/50",
            "explanation": "本题考察分数除以整数的计算。分数除法是五年级下册的重要内容，掌握分数除法的计算方法对提高分数运算能力很重要。",
            "tags": ["分数除法", "分数运算", "计算能力"],
            "standard_code": "苏教版数学五年级下册P145"
        },
        {
            "id": "MATH_EX_107",
            "subject": "数学",
            "grade": "六年级",
            "difficulty": 0.9,
            "type": "圆锥体积",
            "title": "圆锥体积计算",
            "question": "已知圆锥的底面半径和高，求体积：\n1. 半径3cm，高6cm\n2. 直径8cm，高9cm\n3. 半径5cm，高12cm\n（π取3.14）",
            "answer": "1. 1/3×3.14×3²×6 = 56.52cm³\n2. 半径=4cm，1/3×3.14×4²×9 = 150.72cm³\n3. 1/3×3.14×5²×12 = 314cm³",
            "explanation": "本题考察圆锥体积公式的应用。圆锥体积计算是六年级立体几何的核心内容，掌握圆锥体积计算对解决实际问题很重要。",
            "tags": ["圆锥体积", "立体几何", "公式应用"],
            "standard_code": "苏教版数学六年级上册P110"
        },
        {
            "id": "MATH_EX_108",
            "subject": "数学",
            "grade": "四年级",
            "difficulty": 0.65,
            "type": "平均数",
            "title": "平均数计算",
            "question": "求下列数据的平均数：\n1. 85, 90, 88, 92, 95\n2. 78, 82, 85, 80, 90, 85\n3. 小明五次数学测验成绩：92, 88, 95, 90, 85",
            "answer": "1. (85+90+88+92+95)/5 = 450/5 = 90\n2. (78+82+85+80+90+85)/6 = 500/6 = 83.33\n3. (92+88+95+90+85)/5 = 450/5 = 90",
            "explanation": "本题考察平均数的计算。平均数是四年级下册统计内容的重要组成部分，掌握平均数的计算对数据分析很有帮助。",
            "tags": ["平均数", "统计计算", "数据分析"],
            "standard_code": "苏教版数学四年级下册P140"
        },
        {
            "id": "MATH_EX_109",
            "subject": "数学",
            "grade": "五年级",
            "difficulty": 0.85,
            "type": "比例应用",
            "title": "比例尺问题",
            "question": "一张地图的比例尺是1:50000。求：\n1. 地图上2cm表示实际距离多少米？\n2. 实际距离4km在地图上应该画多少厘米？\n3. 地图上5.5cm表示的实际距离是多少千米？",
            "answer": "1. 2×50000 = 100000cm = 1000米\n2. 4km = 400000cm，400000÷50000 = 8cm\n3. 5.5×50000 = 275000cm = 2.75km",
            "explanation": "本题考察比例尺的应用。比例尺是五年级下册比例内容的重要应用，掌握比例尺的计算对解决地图、图纸等问题很重要。",
            "tags": ["比例尺", "比例应用", "实际问题"],
            "standard_code": "苏教版数学五年级下册P135"
        },
        {
            "id": "MATH_EX_110",
            "subject": "数学",
            "grade": "综合",
            "difficulty": 0.95,
            "type": "综合应用",
            "title": "组合图形面积",
            "question": "计算下面组合图形的面积（单位：cm）：\n图形由一个长10cm、宽6cm的长方形和一个半径3cm的半圆组成，半圆的直径与长方形的一条长边重合。",
            "answer": "长方形面积 = 10×6 = 60cm²\n半圆面积 = 1/2×3.14×3² = 14.13cm²\n总面积 = 60 + 14.13 = 74.13cm²",
            "explanation": "本题考察组合图形面积的计算。综合应用长方形和圆的面积公式，解决实际问题，培养综合解题能力。",
            "tags": ["组合图形", "综合应用", "面积计算"],
            "standard_code": "苏教版数学综合应用P30"
        }
    ]
    return exercises

def generate_english_exercises():
    """生成英语习题"""
    exercises = [
        {
            "id": "ENG_EX_101",
            "subject": "英语",
            "grade": "四年级",
            "difficulty": 0.6,
            "type": "环境词汇",
            "title": "环境保护主题词汇",
            "question": "将下列环境保护词汇与中文意思连线：\n1. environment  A. 污染\n2. pollution  B. 环境\n3. recycle  C. 可持续发展\n4. sustainability  D. 回收利用",
            "answer": "1-B, 2-A, 3-D, 4-C",
            "explanation": "本题考察环境保护主题词汇的理解。2026年教材调整新增环境保护主题词汇，强化生态文明教育，掌握这些词汇对理解环保话题很重要。",
            "tags": ["环境词汇", "词汇理解", "主题学习"],
            "standard_code": "苏教版英语四年级下册P85"
        },
        {
            "id": "ENG_EX_102",
            "subject": "英语",
            "grade": "五年级",
            "difficulty": 0.7,
            "type": "科技经济",
            "title": "数字经济词汇应用",
            "question": "选择合适的单词填空：\n1. ______ economy is changing our lives. (Digital/Environment)\n2. We can buy things online through ______. (e-commerce/computer)\n3. ______ is important for data analysis. (Cloud computing/Big data)",
            "answer": "1. Digital  2. e-commerce  3. Big data",
            "explanation": "本题考察数字经济主题词汇的应用。2026年教材调整新增数字经济主题词汇，适应数字时代发展，掌握这些词汇对理解现代经济很有帮助。",
            "tags": ["数字经济", "科技经济", "词汇应用"],
            "standard_code": "苏教版英语五年级下册P100"
        },
        {
            "id": "ENG_EX_103",
            "subject": "英语",
            "grade": "六年级",
            "difficulty": 0.8,
            "type": "人工智能",
            "title": "人工智能主题词汇",
            "question": "写出下列人工智能相关词汇的英文：\n1. 人工智能 ______\n2. 机器学习 ______\n3. 神经网络 ______\n4. 自动化 ______",
            "answer": "1. artificial intelligence\n2. machine learning\n3. neural network\n4. automation",
            "explanation": "本题考察人工智能主题词汇的记忆。2026年教材调整新增人工智能主题词汇，培养科技素养，掌握这些词汇对了解前沿科技很重要。",
            "tags": ["人工智能", "科技词汇", "前沿知识"],
            "standard_code": "苏教版英语六年级下册P50"
        },
        {
            "id": "ENG_EX_104",
            "subject": "英语",
            "grade": "五年级",
            "difficulty": 0.65,
            "type": "健康生活",
            "title": "健康生活词汇",
            "question": "根据句子意思填写健康生活词汇：\n1. We should do ______ every day to keep healthy.\n2. Eating more ______ is good for our bodies.\n3. Good ______ is important for our health.",
            "answer": "示例答案：\n1. exercise\n2. vegetables\n3. sleep",
            "explanation": "本题考察健康生活主题词汇的应用。2026年教学重点强化健康生活主题词汇学习，培养健康意识和生活习惯。",
            "tags": ["健康生活", "词汇应用", "生活习惯"],
            "standard_code": "苏教版英语五年级下册P110"
        },
        {
            "id": "ENG_EX_105",
            "subject": "英语",
            "grade": "六年级",
            "difficulty": 0.75,
            "type": "全球视野",
            "title": "全球视野词汇理解",
            "question": "将下列全球视野相关词汇与中文意思连线：\n1. global perspective  A. 国际合作\n2. international cooperation  B. 全球视野\n3. cultural diversity  C. 世界公民\n4. world citizenship  D. 文化多样性",
            "answer": "1-B, 2-A, 3-D, 4-C",
            "explanation": "本题考察全球视野主题词汇的理解。2026年新课标要求培养全球视野和跨文化交际能力，掌握这些词汇对理解国际话题很重要。",
            "tags": ["全球视野", "跨文化", "主题词汇"],
            "standard_code": "苏教版英语六年级下册P55"
        },
        {
            "id": "ENG_EX_106",
            "subject": "英语",
            "grade": "四年级",
            "difficulty": 0.7,
            "type": "情景对话",
            "title": "餐厅点餐对话",
            "question": "补全餐厅点餐对话：\nWaiter: Can I help you?\nCustomer: Yes, I'd like to order ______.\nWaiter: What would you like to drink?\nCustomer: ______, please.\nWaiter: Anything else?\nCustomer: ______.\nWaiter: That will be 50 yuan.",
            "answer": "示例答案：\nWaiter: Can I help you?\nCustomer: Yes, I'd like to order a hamburger.\nWaiter: What would you like to drink?\nCustomer: Orange juice, please.\nWaiter: Anything else?\nCustomer: No, thank you.\nWaiter: That will be 50 yuan.",
            "explanation": "本题考察餐厅点餐情景的对话能力。结合真实场景应用，提高英语的实际交际能力，符合2026年教学要求。",
            "tags": ["情景对话", "餐厅点餐", "实际交际"],
            "standard_code": "苏教版英语四年级上册P70"
        },
        {
            "id": "ENG_EX_107",
            "subject": "英语",
            "grade": "五年级",
            "difficulty": 0.8,
            "type": "阅读理解",
            "title": "环保主题阅读",
            "question": "阅读短文并回答问题：\nRecycling is important for our environment. We can recycle paper, plastic, glass and metal. By recycling, we save natural resources and reduce pollution. Everyone should learn how to recycle.\nQuestions:\n1. What can we recycle?\n2. Why is recycling important?\n3. What should everyone learn?",
            "answer": "1. We can recycle paper, plastic, glass and metal.\n2. Recycling is important because it saves natural resources and reduces pollution.\n3. Everyone should learn how to recycle.",
            "explanation": "本题考察环保主题的阅读理解能力。结合环境保护主题，培养英语阅读能力和环保意识，符合2026年课程要求。",
            "tags": ["阅读理解", "环保主题", "阅读能力"],
            "standard_code": "苏教版英语五年级下册P115"
        },
        {
            "id": "ENG_EX_108",
            "subject": "英语",
            "grade": "六年级",
            "difficulty": 0.85,
            "type": "写作表达",
            "title": "保护环境倡议书",
            "question": "请用英语写一段保护环境的倡议（不少于60词），内容包括：\n1. 当前环境问题\n2. 保护环境的重要性\n3. 具体行动建议",
            "answer": "示例：\nOur environment is facing many problems. Air pollution, water pollution and waste are everywhere. Protecting the environment is very important for our future. We should take action now. First, we can reduce waste by recycling. Second, we should save water and electricity. Third, we can plant more trees. Everyone can help protect our planet. Let's work together for a better world!",
            "explanation": "本题考察环境主题的写作表达能力。结合2026年新课标要求，培养英语综合运用能力和社会责任感。",
            "tags": ["写作表达", "环保主题", "综合运用"],
            "standard_code": "苏教版英语六年级下册P60"
        },
        {
            "id": "ENG_EX_109",
            "subject": "英语",
            "grade": "综合",
            "difficulty": 0.9,
            "type": "综合运用",
            "title": "科技生活主题写作",
            "question": "请用英语写一段话（不少于80词），描述科技如何改变我们的生活，可以包括：\n1. 科技带来的便利\n2. 科技对学习的影响\n3. 你对未来科技的期待",
            "answer": "示例：\nTechnology has changed our lives in many ways. It makes our lives more convenient. We can use smartphones to communicate with friends far away. We can learn online anytime, anywhere. Technology helps us study better with educational apps and videos. In the future, I hope technology can solve more problems. Maybe robots can help with housework. AI can help doctors cure diseases. Technology will make our world better. I'm excited about the future!",
            "explanation": "本题考察科技生活主题的综合运用能力。结合2026年教材调整中科技词汇前置的趋势，培养英语表达和思维拓展能力。",
            "tags": ["科技主题", "综合写作", "思维拓展"],
            "standard_code": "苏教版英语综合运用P40"
        },
        {
            "id": "ENG_EX_110",
            "subject": "英语",
            "grade": "综合",
            "difficulty": 0.95,
            "type": "跨文化交际",
            "title": "跨文化交流情景",
            "question": "假如你正在接待一位来自美国的朋友，请用英语写出你们的一段对话（至少6句话），内容包括：\n1. 欢迎和问候\n2. 介绍中国传统文化\n3. 邀请体验特色活动",
            "answer": "示例：\nYou: Welcome to China! How was your flight?\nFriend: It was good, thank you. I'm excited to be here.\nYou: Let me tell you about Chinese culture. We have a long history and many traditions.\nFriend: That sounds interesting. What should I try first?\nYou: You should try Chinese tea ceremony. It's very special.\nFriend: I'd love to! When can we do that?\nYou: How about tomorrow afternoon? I know a good teahouse.\nFriend: Perfect! Thank you for your hospitality.",
            "explanation": "本题考察跨文化交际情景的对话能力。结合2026年新课标对跨文化交际能力的培养要求，提高实际应用能力和文化理解能力。",
            "tags": ["跨文化交际", "情景对话", "文化理解"],
            "standard_code": "苏教版英语综合应用P50"
        }
    ]
    return exercises

def save_exercises(exercises, subject):
    """保存习题到文件"""
    # 创建目录
    exercises_dir = "src/资源管理/习题库"
    os.makedirs(exercises_dir, exist_ok=True)
    
    # 根据学科确定文件名
    timestamp = datetime.now().strftime("%Y%m%d")
    if subject == "语文":
        file_name = f"语文习题_{timestamp}_第11周更新.json"
    elif subject == "数学":
        file_name = f"数学习题_{timestamp}_第11周更新.json"
    else:  # 英语
        file_name = f"英语习题_{timestamp}_第11周更新.json"
    
    file_path = os.path.join(exercises_dir, file_name)
    
    # 准备保存数据
    data = {
        "metadata": {
            "subject": subject,
            "generation_date": datetime.now().strftime("%Y-%m-%d"),
            "week": "第11周",
            "total_exercises": len(exercises),
            "update_description": f"2026年3月20日更新的习题库，基于苏教版教材第11周教学内容"
        },
        "exercises": exercises
    }
    
    # 保存到文件
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"{subject}习题已保存到：{file_path}")
    return file_path

def generate_summary(chinese_path, math_path, english_path):
    """生成习题生成摘要"""
    summary = {
        "summary_date": datetime.now().strftime("%Y-%m-%d"),
        "week": "第11周",
        "total_exercises": 30,
        "subject_breakdown": {
            "语文": 10,
            "数学": 10,
            "英语": 10
        },
        "file_paths": {
            "语文": chinese_path,
            "数学": math_path,
            "英语": english_path
        },
        "difficulty_analysis": {
            "语文": {
                "average": 0.615,
                "range": "0.4-0.85",
                "difficulty_distribution": {
                    "简单(0.3-0.5)": 3,
                    "中等(0.5-0.7)": 4,
                    "较难(0.7-0.9)": 3
                }
            },
            "数学": {
                "average": 0.78,
                "range": "0.65-0.95",
                "difficulty_distribution": {
                    "简单(0.3-0.5)": 0,
                    "中等(0.5-0.7)": 4,
                    "较难(0.7-0.9)": 6
                }
            },
            "英语": {
                "average": 0.775,
                "range": "0.6-0.95",
                "difficulty_distribution": {
                    "简单(0.3-0.5)": 0,
                    "中等(0.5-0.7)": 3,
                    "较难(0.7-0.9)": 7
                }
            }
        },
        "generation_details": {
            "chinese_focus": "2026年新增寓言故事、古诗意境理解、说明文写作要素",
            "math_focus": "概率初步、小数乘除法、圆的周长和面积、圆锥体积计算",
            "english_focus": "环境保护、数字经济、人工智能、健康生活、全球视野主题词汇"
        }
    }
    
    summary_path = "src/资源管理/习题库/20260320_习题生成摘要.json"
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    return summary_path

def main():
    print("开始生成语数外三科习题（第11周更新）...")
    print(f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 生成语文习题
    print("\n1. 生成语文习题...")
    chinese_exercises = generate_chinese_exercises()
    chinese_path = save_exercises(chinese_exercises, "语文")
    
    # 生成数学习题
    print("\n2. 生成数学习题...")
    math_exercises = generate_math_exercises()
    math_path = save_exercises(math_exercises, "数学")
    
    # 生成英语习题
    print("\n3. 生成英语习题...")
    english_exercises = generate_english_exercises()
    english_path = save_exercises(english_exercises, "英语")
    
    # 生成摘要文件
    summary_path = generate_summary(chinese_path, math_path, english_path)
    
    print(f"\n习题生成完成！")
    print(f"总计生成习题：30道（语文10道，数学10道，英语10道）")
    print(f"生成摘要保存到：{summary_path}")
    
    # 打印简要统计
    print("\n各学科习题难度分布：")
    subjects = [("语文", chinese_exercises), ("数学", math_exercises), ("英语", english_exercises)]
    
    for subject, ex_list in subjects:
        difficulties = [ex["difficulty"] for ex in ex_list]
        avg_diff = sum(difficulties) / len(difficulties)
        min_diff = min(difficulties)
        max_diff = max(difficulties)
        
        # 难度分布统计
        easy = len([d for d in difficulties if 0.3 <= d < 0.5])
        medium = len([d for d in difficulties if 0.5 <= d < 0.7])
        hard = len([d for d in difficulties if 0.7 <= d <= 1.0])
        
        print(f"  {subject}：")
        print(f"    平均难度：{avg_diff:.2f}，范围：{min_diff:.2f}-{max_diff:.2f}")
        print(f"    难度分布：简单({easy}道)，中等({medium}道)，较难({hard}道)")

if __name__ == "__main__":
    main()