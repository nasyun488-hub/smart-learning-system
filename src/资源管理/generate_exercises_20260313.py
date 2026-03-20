#!/usr/bin/env python3
"""
2026年3月13日习题生成脚本
生成语数外三科各10道高质量习题，涵盖不同难度等级和题型
"""

import json
import os
from datetime import datetime

def generate_chinese_exercises():
    """生成语文习题"""
    exercises = [
        {
            "id": "CHN_EX_001",
            "subject": "语文",
            "grade": "三年级",
            "difficulty": 0.3,
            "type": "阅读理解",
            "title": "《会摇尾巴的狼》寓言理解",
            "question": "阅读《会摇尾巴的狼》这篇寓言，回答以下问题：\n1. 故事中的狼为什么假装会摇尾巴？\n2. 从这个故事中，你学到了什么道理？\n3. 如果你是故事中的小羊，你会怎么做？",
            "answer": "1. 狼假装会摇尾巴是为了欺骗小羊，让小羊相信它不是凶恶的狼，从而接近小羊。\n2. 道理：不要被表面现象所迷惑，要认清事物的本质；遇到陌生人要提高警惕。\n3. 如果我是小羊，我会保持安全距离，不轻易相信陌生人的话，及时寻求大人的帮助。",
            "explanation": "本题考察寓言阅读的理解能力。《会摇尾巴的狼》是2026年苏教版新增课文，通过动物寓言形式，培养孩子的安全意识和辨别能力。",
            "tags": ["寓言", "阅读理解", "安全常识"],
            "standard_code": "苏教版语文三年级下册P15"
        },
        {
            "id": "CHN_EX_002",
            "subject": "语文",
            "grade": "三年级",
            "difficulty": 0.4,
            "type": "词语理解",
            "title": "科学观察词汇积累",
            "question": "根据课文《石蜂》内容，完成以下词语练习：\n1. 写出描写观察的词语（至少3个）：\n2. 写出描写昆虫行为的词语（至少3个）：\n3. 用'仔细观察'造一个句子：",
            "answer": "1. 观察、注视、查看、审视\n2. 爬行、飞舞、筑巢、觅食\n3. 示例：法布尔仔细观察石蜂的筑巢行为，记录下了详细的过程。",
            "explanation": "本题结合《石蜂》课文，积累科学观察相关词汇，培养语言表达能力。课文选自法布尔的《昆虫记》，强调实证精神和科学态度。",
            "tags": ["词语积累", "科学词汇", "句式练习"],
            "standard_code": "苏教版语文三年级下册P22"
        },
        {
            "id": "CHN_EX_003",
            "subject": "语文",
            "grade": "三年级",
            "difficulty": 0.5,
            "type": "想象作文",
            "title": "《胡萝卜先生的长胡子》续写",
            "question": "阅读《胡萝卜先生的长胡子》课文后，请你发挥想象力续写故事：\n胡萝卜先生的长胡子还有哪些有趣的用途？请写出一个新的故事段落（100字左右）。",
            "answer": "胡萝卜先生发现他的长胡子还可以当跳绳！小朋友们看到了，纷纷围过来一起跳绳。胡萝卜先生的胡子很有弹性，跳起来特别带劲。后来，胡萝卜先生又用胡子做了秋千，让小朋友们轮流玩耍。大家都说胡萝卜先生的胡子真是个宝贝！",
            "explanation": "本题考察想象力和写作能力。《胡萝卜先生的长胡子》是2026年新增课文，作为习作例文，旨在强化学生的想象训练和创意表达。",
            "tags": ["想象作文", "续写练习", "创意表达"],
            "standard_code": "苏教版语文三年级下册P28"
        },
        {
            "id": "CHN_EX_004",
            "subject": "语文",
            "grade": "三年级",
            "difficulty": 0.45,
            "type": "自然观察",
            "title": "《友雀》细节描写",
            "question": "阅读课文《友雀》，回答以下问题：\n1. 作者是如何描写友雀的外形的？\n2. 友雀的生活习性有哪些特点？\n3. 这篇课文表达了作者怎样的情感？",
            "answer": "1. 作者从羽毛颜色、体型大小、喙的形状等方面细致描写了友雀的外形特征。\n2. 友雀喜欢群居，常在屋檐下筑巢，叫声清脆，主要以谷物为食。\n3. 课文表达了作者对友雀的喜爱之情，以及对自然生命的尊重和关怀。",
            "explanation": "本题考察自然观察类课文的阅读理解能力。《友雀》是2026年新增课文，培养孩子的观察能力和对自然的热爱。",
            "tags": ["自然观察", "细节描写", "情感理解"],
            "standard_code": "苏教版语文三年级下册P35"
        },
        {
            "id": "CHN_EX_005",
            "subject": "语文",
            "grade": "三年级",
            "difficulty": 0.55,
            "type": "环境描写",
            "title": "《暴风雨来临之前》氛围营造",
            "question": "阅读课文《暴风雨来临之前》，分析作者如何营造紧张的氛围：\n1. 文中描写了哪些自然景象？\n2. 作者使用了哪些修辞手法？\n3. 这样的描写给你怎样的感受？",
            "answer": "1. 描写了乌云密布、闪电划破天空、狂风呼啸、树叶飞舞等景象。\n2. 使用了比喻（如乌云像黑色的棉花）、拟人（狂风在怒吼）、排比等修辞手法。\n3. 这样的描写让我感受到暴风雨来临前的紧张和压抑，同时也感受到自然的威力。",
            "explanation": "本题考察环境描写手法的理解。《暴风雨来临之前》是2026年新增课文，学习如何通过文字营造特定的氛围和情感。",
            "tags": ["环境描写", "修辞手法", "氛围营造"],
            "standard_code": "苏教版语文三年级下册P42"
        },
        {
            "id": "CHN_EX_006",
            "subject": "语文",
            "grade": "二年级",
            "difficulty": 0.4,
            "type": "情感理解",
            "title": "《我不是最弱小的》价值观培养",
            "question": "阅读课文《我不是最弱小的》，回答以下问题：\n1. 故事中的哥哥为什么要保护弟弟？\n2. 从这个故事中，你学到了什么道理？\n3. 如果你看到有人需要帮助，你会怎么做？",
            "answer": "1. 哥哥保护弟弟是因为他认识到自己有责任照顾弱小的人，体现了关爱和保护弱小的精神。\n2. 道理：我们要有关爱他人的心，保护弱小是每个人的责任；真正的强大不是欺负别人，而是保护需要帮助的人。\n3. 如果我看到有人需要帮助，我会主动伸出援手，尽自己所能提供帮助。",
            "explanation": "本题结合低年级课文进行价值观培养。《我不是最弱小的》是2026年二年级新增课文，传递关爱和保护弱小的价值观念。",
            "tags": ["情感教育", "价值观培养", "阅读理解"],
            "standard_code": "苏教版语文二年级下册P22"
        },
        {
            "id": "CHN_EX_007",
            "subject": "语文",
            "grade": "二年级",
            "difficulty": 0.45,
            "type": "传统文化",
            "title": "《大禹治水》传统文化理解",
            "question": "阅读课文《大禹治水》，完成以下练习：\n1. 大禹治水的故事发生在哪个朝代？\n2. 大禹在治水过程中体现了哪些优秀品质？\n3. 从这个故事中，你感受到了怎样的精神力量？",
            "answer": "1. 大禹治水的故事发生在远古时期，禹是夏朝的开国君主。\n2. 体现了公而忘私、勇于担当、坚持不懈、聪明智慧等优秀品质。\n3. 感受到了中华民族勤劳勇敢、智慧坚韧的精神力量，以及为人民服务的高尚情怀。",
            "explanation": "本题考察传统文化课文的理解。《大禹治水》是2026年二年级新增课文，学习传统文化和民族精神。",
            "tags": ["传统文化", "民族精神", "阅读理解"],
            "standard_code": "苏教版语文二年级下册P30"
        },
        {
            "id": "CHN_EX_008",
            "subject": "语文",
            "grade": "四年级",
            "difficulty": 0.6,
            "type": "词语搭配",
            "title": "词语搭配专项练习",
            "question": "选择合适的词语填空：\n1. ( )的阳光洒在大地上。\n   A. 温暖  B. 寒冷  C. 刺眼\n2. 小鸟在树上( )地歌唱。\n   A. 欢快  B. 悲伤  C. 低沉\n3. 老师( )地讲解着课文。\n   A. 仔细  B. 马虎  C. 粗心",
            "answer": "1. A  2. A  3. A",
            "explanation": "本题考察词语搭配能力。根据语境选择合适的修饰词，提高语言表达的准确性和生动性。",
            "tags": ["词语搭配", "语境理解", "选择题"],
            "standard_code": "苏教版语文四年级下册P12"
        },
        {
            "id": "CHN_EX_009",
            "subject": "语文",
            "grade": "五年级",
            "difficulty": 0.7,
            "type": "修辞手法",
            "title": "修辞手法辨析",
            "question": "判断下列句子使用的修辞手法：\n1. 风儿轻轻地抚摸着柳树的枝条。\n2. 教室里静得连一根针掉在地上都能听见。\n3. 难道我们不应该保护环境吗？",
            "answer": "1. 拟人  2. 夸张  3. 反问",
            "explanation": "本题考察常见修辞手法的辨析能力。掌握比喻、拟人、夸张、反问等修辞手法的特点和应用。",
            "tags": ["修辞手法", "语句分析", "判断练习"],
            "standard_code": "苏教版语文五年级上册P22"
        },
        {
            "id": "CHN_EX_010",
            "subject": "语文",
            "grade": "六年级",
            "difficulty": 0.75,
            "type": "综合运用",
            "title": "综合语言运用",
            "question": "根据以下情境写一段话（不少于80字）：\n学校组织植树活动，你和同学们一起种下了一棵小树苗。请你描写植树的过程，并表达对小树苗成长的期待。",
            "answer": "今天学校组织植树活动，我们小组领到了一棵小树苗。我们先挖了一个深深的坑，小心翼翼地把树苗放进去，然后填土、浇水。看着挺立的小树苗，我心里充满了期待。我希望它能茁壮成长，将来长成参天大树，为校园增添一片绿荫。我们会经常来看它，照顾它，和小树一起成长。",
            "explanation": "本题考察综合语言运用能力。结合生活情境，进行叙述、描写和情感表达，培养语言的实际应用能力。",
            "tags": ["综合运用", "情境写作", "语言表达"],
            "standard_code": "苏教版语文六年级下册P55"
        }
    ]
    return exercises

def generate_math_exercises():
    """生成数学习题"""
    exercises = [
        {
            "id": "MATH_EX_001",
            "subject": "数学",
            "grade": "四年级",
            "difficulty": 0.6,
            "type": "小数概念",
            "title": "小数的意义理解",
            "question": "1. 把0.5改写成用百分之一作单位的数是（ ）。\n2. 把7/10改写成小数是（ ）。\n3. 0.8里面有（ ）个0.1，有（ ）个0.01。",
            "answer": "1. 0.50  2. 0.7  3. 8，80",
            "explanation": "本题考察小数的基本概念。小数是十进制分数的一种表现形式，掌握小数与分数的互化，理解小数的计数单位。",
            "tags": ["小数概念", "分数互化", "计数单位"],
            "standard_code": "苏教版数学四年级下册P85"
        },
        {
            "id": "MATH_EX_002",
            "subject": "数学",
            "grade": "四年级",
            "difficulty": 0.65,
            "type": "小数性质",
            "title": "小数的性质应用",
            "question": "判断下列说法是否正确：\n1. 小数的末尾添上0或者去掉0，小数的大小不变。（ ）\n2. 0.5和0.50的大小相等，计数单位也相同。（ ）\n3. 把0.08改写成三位小数是0.080。（ ）",
            "answer": "1. √  2. ×  3. √",
            "explanation": "本题考察小数的基本性质：小数的末尾添上0或去掉0，小数的大小不变。但计数单位可能发生变化。",
            "tags": ["小数性质", "判断练习", "计数单位"],
            "standard_code": "苏教版数学四年级下册P85"
        },
        {
            "id": "MATH_EX_003",
            "subject": "数学",
            "grade": "四年级",
            "difficulty": 0.7,
            "type": "小数比较",
            "title": "小数的大小比较",
            "question": "在○里填上\"＞\"\"＜\"或\"＝\"：\n1. 0.7 ○ 0.70\n2. 3.25 ○ 3.205\n3. 0.98 ○ 0.9\n4. 5.01 ○ 5.1",
            "answer": "1. ＝  2. ＞  3. ＞  4. ＜",
            "explanation": "本题考察小数的大小比较方法。先比较整数部分，整数部分相同再比较小数部分，从十分位开始依次比较。",
            "tags": ["小数比较", "大小关系", "填空题"],
            "standard_code": "苏教版数学四年级下册P90"
        },
        {
            "id": "MATH_EX_004",
            "subject": "数学",
            "grade": "四年级",
            "difficulty": 0.75,
            "type": "小数加法",
            "title": "小数的加法计算",
            "question": "计算下列各题：\n1. 0.8 + 0.2 = \n2. 3.25 + 1.75 = \n3. 5.6 + 2.4 = \n4. 0.99 + 0.01 =",
            "answer": "1. 1.0  2. 5.00  3. 8.0  4. 1.00",
            "explanation": "本题考察小数加法的计算能力。注意小数点对齐，满十进一，结果化简等计算要点。",
            "tags": ["小数加法", "计算能力", "基本运算"],
            "standard_code": "苏教版数学四年级下册P95"
        },
        {
            "id": "MATH_EX_005",
            "subject": "数学",
            "grade": "四年级",
            "difficulty": 0.8,
            "type": "小数减法",
            "title": "小数的减法计算",
            "question": "计算下列各题：\n1. 1.5 - 0.5 = \n2. 4.3 - 1.7 = \n3. 6.8 - 2.4 = \n4. 3.01 - 0.99 =",
            "answer": "1. 1.0  2. 2.6  3. 4.4  4. 2.02",
            "explanation": "本题考察小数减法的计算能力。注意小数点对齐，退一当十，结果化简等计算要点。",
            "tags": ["小数减法", "计算能力", "基本运算"],
            "standard_code": "苏教版数学四年级下册P95"
        },
        {
            "id": "MATH_EX_006",
            "subject": "数学",
            "grade": "四年级",
            "difficulty": 0.7,
            "type": "百分数基础",
            "title": "百分数的读写与意义",
            "question": "1. 读出下列百分数：75%（ ），120%（ ），0.5%（ ）\n2. 写出下列百分数：百分之三十六（ ），百分之零点八（ ）\n3. 65%表示（ ），100%表示（ ）。",
            "answer": "1. 百分之七十五，百分之一百二十，百分之零点五\n2. 36%，0.8%\n3. 把单位\"1\"平均分成100份，取其中的65份；表示一个整体或单位\"1\"",
            "explanation": "本题考察百分数的基本概念。百分数表示一个数是另一个数的百分之几，掌握百分数的读写方法和实际意义。",
            "tags": ["百分数概念", "读写练习", "意义理解"],
            "standard_code": "苏教版数学四年级下册P105"
        },
        {
            "id": "MATH_EX_007",
            "subject": "数学",
            "grade": "四年级",
            "difficulty": 0.75,
            "type": "比例初步",
            "title": "比例概念的理解",
            "question": "1. 写出比例的意义：\n2. 判断4：6和2：3是否成比例，并说明理由：\n3. 如果a：b = 3：4，b：c = 2：5，求a：b：c =",
            "answer": "1. 表示两个比相等的式子叫做比例。\n2. 是成比例，因为4：6 = 2：3，两个比的比值相等。\n3. a：b：c = 3：4：10",
            "explanation": "本题考察比例的基本概念。比例是两个比相等的式子，掌握比例的意义、判断方法和比例的性质。",
            "tags": ["比例概念", "比例性质", "综合运算"],
            "standard_code": "苏教版数学四年级下册P115"
        },
        {
            "id": "MATH_EX_008",
            "subject": "数学",
            "grade": "五年级",
            "difficulty": 0.8,
            "type": "分数乘法",
            "title": "分数乘法的计算",
            "question": "计算下列各题：\n1. 2/3 × 3/4 = \n2. 5/6 × 12 = \n3. 3/8 × 4/9 = \n4. 7 × 2/5 =",
            "answer": "1. 1/2  2. 10  3. 1/6  4. 14/5或2又4/5",
            "explanation": "本题考察分数乘法的计算能力。掌握分数乘分数、分数乘整数的计算方法，注意约分和结果化简。",
            "tags": ["分数乘法", "计算能力", "分数运算"],
            "standard_code": "苏教版数学五年级下册P120"
        },
        {
            "id": "MATH_EX_009",
            "subject": "数学",
            "grade": "五年级",
            "difficulty": 0.85,
            "type": "正反比例",
            "title": "正比例和反比例的判断",
            "question": "判断下列各题中的两种量是否成比例，成什么比例：\n1. 速度一定，路程和时间\n2. 单价一定，总价和数量\n3. 长方形的面积一定，长和宽\n4. 圆的周长和直径",
            "answer": "1. 成正比例  2. 成正比例  3. 成反比例  4. 成正比例",
            "explanation": "本题考察正比例和反比例的判断能力。掌握两种相关联的量，一种量变化，另一种量也随着变化的规律。",
            "tags": ["正比例", "反比例", "判断练习"],
            "standard_code": "苏教版数学五年级下册P130"
        },
        {
            "id": "MATH_EX_010",
            "subject": "数学",
            "grade": "六年级",
            "difficulty": 0.9,
            "type": "圆柱圆锥",
            "title": "圆柱圆锥的计算",
            "question": "1. 一个圆柱的底面半径是3cm，高是5cm，求它的表面积和体积。\n2. 一个圆锥的底面直径是8cm，高是6cm，求它的体积。\n3. 一个圆柱和一个圆锥等底等高，圆柱的体积比圆锥大36立方厘米，求圆柱的体积。",
            "answer": "1. 表面积：150.72cm²，体积：141.3cm³\n2. 体积：100.48cm³\n3. 圆柱体积：54立方厘米",
            "explanation": "本题考察圆柱和圆锥的计算能力。掌握圆柱表面积和体积公式、圆锥体积公式，以及等底等高圆柱和圆锥的体积关系。",
            "tags": ["圆柱圆锥", "立体几何", "综合应用"],
            "standard_code": "苏教版数学六年级上册P75"
        }
    ]
    return exercises

def generate_english_exercises():
    """生成英语习题"""
    exercises = [
        {
            "id": "ENG_EX_001",
            "subject": "英语",
            "grade": "三年级",
            "difficulty": 0.3,
            "type": "词汇记忆",
            "title": "颜色类单词拼写",
            "question": "根据图片和首字母提示，写出正确的颜色单词：\n1. r__ (红色苹果)\n2. b__ (蓝色天空)\n3. y__ (黄色香蕉)\n4. g__ (绿色草地)",
            "answer": "1. red  2. blue  3. yellow  4. green",
            "explanation": "本题考察基础颜色词汇的拼写能力。掌握常见颜色的英文表达，培养基础词汇记忆能力。",
            "tags": ["颜色词汇", "拼写练习", "基础词汇"],
            "standard_code": "苏教版英语三年级上册P8"
        },
        {
            "id": "ENG_EX_002",
            "subject": "英语",
            "grade": "三年级",
            "difficulty": 0.35,
            "type": "日常用语",
            "title": "问候语情景应用",
            "question": "根据情景选择正确的问候语：\n1. 早上见到老师，应该说：\n   A. Good afternoon  B. Good morning  C. Good night\n2. 放学时和同学告别，应该说：\n   A. Hello  B. Goodbye  C. Thank you\n3. 得到帮助后，应该说：\n   A. Sorry  B. You're welcome  C. Thank you",
            "answer": "1. B  2. B  3. C",
            "explanation": "本题考察日常问候用语的实际应用。掌握不同场合的礼貌用语，培养实际交际能力。",
            "tags": ["问候用语", "情景选择", "日常交际"],
            "standard_code": "苏教版英语三年级下册P5"
        },
        {
            "id": "ENG_EX_003",
            "subject": "英语",
            "grade": "四年级",
            "difficulty": 0.5,
            "type": "家庭词汇",
            "title": "家庭成员单词填空",
            "question": "根据句子意思，填写正确的家庭成员单词：\n1. My father's father is my ______.\n2. My mother's sister is my ______.\n3. My father and mother are my ______.\n4. My brother's daughter is my ______.",
            "answer": "1. grandfather  2. aunt  3. parents  4. niece",
            "explanation": "本题考察家庭成员相关词汇的应用。掌握家庭关系的基本表达，培养词汇的实际运用能力。",
            "tags": ["家庭词汇", "单词填空", "词汇应用"],
            "standard_code": "苏教版英语四年级上册P8"
        },
        {
            "id": "ENG_EX_004",
            "subject": "英语",
            "grade": "四年级",
            "difficulty": 0.55,
            "type": "情景对话",
            "title": "购物情景对话",
            "question": "补全对话：\nA: Can I help you?\nB: Yes, I'd like to buy a ______.\nA: What color do you like?\nB: I like ______.\nA: Here you are.\nB: How much is it?\nA: It's ______ dollars.\nB: Thank you.",
            "answer": "示例答案：\nA: Can I help you?\nB: Yes, I'd like to buy a book.\nA: What color do you like?\nB: I like blue.\nA: Here you are.\nB: How much is it?\nA: It's 20 dollars.\nB: Thank you.",
            "explanation": "本题考察购物情景下的对话能力。掌握基本的购物用语和数字表达，培养实际交际能力。",
            "tags": ["情景对话", "购物用语", "交际能力"],
            "standard_code": "苏教版英语四年级下册P10"
        },
        {
            "id": "ENG_EX_005",
            "subject": "英语",
            "grade": "四年级",
            "difficulty": 0.6,
            "type": "口语应用",
            "title": "真实场景口语表达",
            "question": "根据情景写出合适的英语表达：\n1. 在餐厅点餐：\n2. 问路去图书馆：\n3. 询问天气情况：",
            "answer": "1. I'd like to order a hamburger and a cup of coffee.\n2. Excuse me, how can I get to the library?\n3. What's the weather like today?",
            "explanation": "本题考察真实场景下的口语表达能力。掌握日常生活常用表达，培养英语实际应用能力。",
            "tags": ["口语表达", "情景应用", "实际交际"],
            "standard_code": "苏教版英语四年级上册P70"
        },
        {
            "id": "ENG_EX_006",
            "subject": "英语",
            "grade": "四年级",
            "difficulty": 0.65,
            "type": "文化词汇",
            "title": "跨文化交际词汇",
            "question": "写出下列文化词汇的英文：\n1. 春节 ______\n2. 中秋节 ______\n3. 端午节 ______\n4. 元宵节 ______",
            "answer": "1. Spring Festival  2. Mid-Autumn Festival  3. Dragon Boat Festival  4. Lantern Festival",
            "explanation": "本题考察中国文化相关词汇的英文表达。增强文化自信，培养跨文化交际能力。",
            "tags": ["文化词汇", "跨文化交际", "词汇积累"],
            "standard_code": "苏教版英语四年级下册P80"
        },
        {
            "id": "ENG_EX_007",
            "subject": "英语",
            "grade": "五年级",
            "difficulty": 0.7,
            "type": "科技词汇",
            "title": "科技类单词学习",
            "question": "将下列科技词汇与中文意思连线：\n1. robot  A. 人工智能\n2. computer  B. 机器人\n3. internet  C. 计算机\n4. artificial intelligence  D. 互联网",
            "answer": "1-B, 2-C, 3-D, 4-A",
            "explanation": "本题考察科技类基础词汇的理解和记忆。适应2026年教材调整中科技词汇前置的趋势。",
            "tags": ["科技词汇", "单词记忆", "词汇理解"],
            "standard_code": "苏教版英语五年级下册P95"
        },
        {
            "id": "ENG_EX_008",
            "subject": "英语",
            "grade": "五年级",
            "difficulty": 0.75,
            "type": "文化意识",
            "title": "文化意识培养",
            "question": "根据所学知识回答：\n1. 西方国家的感恩节通常在几月？\n2. 圣诞节的传统活动有哪些？\n3. 中国的春节有哪些特色活动？",
            "answer": "1. 十一月\n2. 装饰圣诞树、互赠礼物、吃圣诞大餐、唱圣诞歌等\n3. 贴春联、放鞭炮、吃团圆饭、给压岁钱、舞龙舞狮等",
            "explanation": "本题考察中西文化差异的理解。培养跨文化交际意识，增强对不同文化的尊重和理解。",
            "tags": ["文化意识", "跨文化理解", "知识问答"],
            "standard_code": "苏教版英语五年级下册P90"
        },
        {
            "id": "ENG_EX_009",
            "subject": "英语",
            "grade": "六年级",
            "difficulty": 0.8,
            "type": "主题词汇",
            "title": "新时代主题词汇",
            "question": "用下列词语各造一个句子：\n1. environment (环境)\n2. innovation (创新)\n3. sustainability (可持续性)",
            "answer": "示例答案：\n1. We should protect our environment.\n2. Innovation is important for development.\n3. Sustainability is the key to our future.",
            "explanation": "本题考察新时代主题词汇的应用。掌握与时代发展相关的英语表达，提高综合语言运用能力。",
            "tags": ["主题词汇", "造句练习", "综合运用"],
            "standard_code": "苏教版英语六年级下册P45"
        },
        {
            "id": "ENG_EX_010",
            "subject": "英语",
            "grade": "六年级",
            "difficulty": 0.85,
            "type": "综合表达",
            "title": "综合语言运用",
            "question": "请用英语写一段话（不少于60词），介绍你最喜欢的一个中国传统节日，包括节日名称、时间、主要活动和你的感受。",
            "answer": "示例答案：\nMy favorite traditional Chinese festival is the Mid-Autumn Festival. It usually falls on the 15th day of the 8th lunar month. On this day, families gather together to admire the full moon. We eat delicious mooncakes and share stories. I love this festival because it brings our family closer. The round mooncakes symbolize reunion and happiness. I enjoy the sweet taste of mooncakes and the warm atmosphere. The Mid-Autumn Festival is a special time for all Chinese people.",
            "explanation": "本题考察综合语言运用能力。结合传统文化主题，进行叙述、描写和情感表达，培养英语的实际应用能力。",
            "tags": ["综合运用", "主题写作", "语言表达"],
            "standard_code": "苏教版英语六年级下册P55"
        }
    ]
    return exercises

def save_exercises(exercises, subject):
    """保存习题到文件"""
    # 创建目录
    exercises_dir = "src/资源管理/习题库"
    os.makedirs(exercises_dir, exist_ok=True)
    
    # 根据学科确定文件名
    if subject == "语文":
        file_name = f"语文习题_2026年春新增.json"
    elif subject == "数学":
        file_name = f"数学习题_2026年春调整.json"
    else:  # 英语
        file_name = f"英语习题_2026年春调整.json"
    
    file_path = os.path.join(exercises_dir, file_name)
    
    # 准备保存数据
    data = {
        "metadata": {
            "subject": subject,
            "generation_date": datetime.now().strftime("%Y-%m-%d"),
            "total_exercises": len(exercises),
            "update_description": "2026年3月13日更新的习题库，基于苏教版教材调整"
        },
        "exercises": exercises
    }
    
    # 保存到文件
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"{subject}习题已保存到：{file_path}")
    return file_path

def main():
    print("开始生成语数外三科习题...")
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
    summary = {
        "summary_date": datetime.now().strftime("%Y-%m-%d"),
        "total_exercises": 30,
        "subject_breakdown": {
            "语文": len(chinese_exercises),
            "数学": len(math_exercises),
            "英语": len(english_exercises)
        },
        "file_paths": {
            "语文": chinese_path,
            "数学": math_path,
            "英语": english_path
        },
        "generation_details": {
            "chinese_focus": "2026年新增课文的理解与应用",
            "math_focus": "小数、百分数、比例等前置知识的掌握",
            "english_focus": "真实场景应用与跨文化交际能力培养"
        }
    }
    
    summary_path = "src/资源管理/习题库/20260313_习题生成摘要.json"
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    print(f"\n习题生成完成！")
    print(f"总计生成习题：30道（语文10道，数学10道，英语10道）")
    print(f"生成摘要保存到：{summary_path}")
    
    # 打印简要统计
    print("\n各学科习题难度分布：")
    for subject, exercises in [("语文", chinese_exercises), ("数学", math_exercises), ("英语", english_exercises)]:
        difficulties = [ex["difficulty"] for ex in exercises]
        avg_diff = sum(difficulties) / len(difficulties)
        print(f"  {subject}：平均难度 {avg_diff:.2f}，范围 {min(difficulties):.2f}-{max(difficulties):.2f}")

if __name__ == "__main__":
    main()