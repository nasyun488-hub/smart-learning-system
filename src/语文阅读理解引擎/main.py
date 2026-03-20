#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语文阅读理解引擎主模块
整合文本理解、情感分析、作文批改功能，提供端到端演示
"""

import os
import sys
import json

# 添加当前目录到模块搜索路径，解决相对导入问题
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from text_understanding import TextUnderstanding
from sentiment_analysis import SentimentAnalyzer
from essay_grading import EssayGrader

class ChineseReadingComprehensionEngine:
    """语文阅读理解引擎主类"""
    
    def __init__(self, knowledge_base_path=None):
        """初始化引擎，加载知识库"""
        self.text_analyzer = TextUnderstanding()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.essay_grader = EssayGrader()
        
        # 加载知识库
        self.knowledge_base = []
        if knowledge_base_path and os.path.exists(knowledge_base_path):
            with open(knowledge_base_path, 'r', encoding='utf-8') as f:
                self.knowledge_base = json.load(f)
            print(f"知识库加载成功，共{len(self.knowledge_base)}篇课文")
        else:
            print("警告：未找到知识库文件，使用内置示例课文")
            self._load_default_knowledge()
    
    def _load_default_knowledge(self):
        """加载默认课文知识库"""
        self.knowledge_base = [
            {
                "id": "CHN_EX_1",
                "title": "长城和运河",
                "author": "佚名",
                "genre": "现代散文",
                "grade": "三年级下册",
                "textbook": "苏教版",
                "new_words": ["蜿蜒", "盘旋", "巨龙", "奇迹", "创造", "不朽"],
                "key_sentences": [
                    "长城像一条巨龙，在崇山峻岭之间蜿蜒盘旋。",
                    "运河像一条绸带，在大地上闪闪发光。"
                ],
                "main_idea": "通过描绘长城和运河的雄伟景象，赞美了中国古代劳动人民的智慧和创造力，表达了民族自豪感。",
                "emotional_tone": "自豪、赞美",
                "difficulty": 0.6
            },
            {
                "id": "CHN_EX_2",
                "title": "美丽的南沙群岛",
                "author": "佚名",
                "genre": "写景散文",
                "grade": "三年级下册",
                "textbook": "苏教版",
                "new_words": ["浩瀚", "星罗棋布", "瑰丽", "璀璨", "富饶", "宝藏"],
                "key_sentences": [
                    "南沙群岛位于祖国的最南端，是南海中一颗璀璨的明珠。",
                    "这里的海水清澈见底，鱼儿在水中自由自在地游来游去。"
                ],
                "main_idea": "描绘南沙群岛的美丽风光和丰富资源，表达对祖国大好河山的热爱之情，增强爱国主义情感。",
                "emotional_tone": "热爱、赞美",
                "difficulty": 0.5
            }
        ]
    
    def analyze_article(self, article_text, article_title=None):
        """分析单篇文章"""
        print(f"\n{'='*60}")
        print(f"文章分析: {article_title if article_title else '未命名文章'}")
        print(f"{'='*60}")
        
        # 1. 文本理解分析
        print("\n1. 文本理解分析:")
        text_result = self.text_analyzer.analyze_text(article_text)
        
        print(f"  分词示例: {' | '.join(text_result['tokens'][:15])}...")
        print(f"  实体识别:")
        for entity_type, entities in text_result['entities'].items():
            print(f"    {entity_type}: {', '.join(entities[:5])}")
        
        print(f"  关键句提取:")
        for i, sent in enumerate(text_result['key_sentences'], 1):
            print(f"    {i}. {sent}")
        
        print(f"  中心思想: {text_result['main_idea']}")
        
        # 2. 情感分析
        print("\n2. 情感分析:")
        sentiment_result = self.sentiment_analyzer.analyze_emotional_intensity(article_text)
        
        print(f"  情感标签: {sentiment_result['sentiment_label']}")
        print(f"  情感得分: {sentiment_result['sentiment_score']:.3f}")
        print(f"  置信度: {sentiment_result['confidence']:.3f}")
        print(f"  情感强度: {sentiment_result['intensity_level']} ({sentiment_result['emotional_intensity']:.3f})")
        print(f"  积极词汇得分: {sentiment_result['positive_score']}")
        print(f"  消极词汇得分: {sentiment_result['negative_score']}")
        
        # 3. 文章质量评估（模拟作文批改）
        print("\n3. 文章质量评估:")
        grading_result = self.essay_grader.grade_essay(article_text, topic=article_title)
        
        print(f"  综合评分: {grading_result['total_score']}/10")
        print(f"  维度分数:")
        for dim, score in grading_result['dimension_scores'].items():
            print(f"    {dim}: {score}/10")
        
        print(f"  主要建议:")
        for i, suggestion in enumerate(grading_result['feedback']['overall'][:3], 1):
            print(f"    {i}. {suggestion}")
        
        return {
            'text_understanding': text_result,
            'sentiment_analysis': sentiment_result,
            'essay_grading': grading_result
        }
    
    def demonstrate_knowledge_base(self):
        """演示知识库中的课文分析"""
        if not self.knowledge_base:
            print("知识库为空")
            return
        
        print(f"\n{'='*60}")
        print(f"苏教版语文课文分析演示 (共{len(self.knowledge_base)}篇)")
        print(f"{'='*60}")
        
        # 为每篇课文创建示例文本
        article_texts = {
            "长城和运河": """
            长城像一条巨龙，在崇山峻岭之间蜿蜒盘旋。它东起山海关，西到嘉峪关，全长一万多里。
            站在长城上，踏着脚下的方砖，扶着墙上的条石，很自然地想起古代修筑长城的劳动人民来。
            单看这数不清的条石，一块有两三千斤重，那时候没有火车、汽车，没有起重机，就靠着无数的肩膀无数的手，一步一步地抬上这陡峭的山岭。
            多少劳动人民的血汗和智慧，才凝结成这前不见头、后不见尾的万里长城。
            
            运河像一条绸带，在大地上闪闪发光。它北起北京，南到杭州，全长一千多公里。
            运河两岸，绿树成荫，鲜花盛开，船只往来如梭，呈现出一派繁忙的景象。
            这是古代劳动人民创造的又一大奇迹。
            """,
            "美丽的南沙群岛": """
            南沙群岛位于祖国的最南端，是南海中一颗璀璨的明珠。
            这里海水清澈见底，鱼儿在水中自由自在地游来游去。海底的珊瑚五彩缤纷，形态各异。
            海面上，海鸥翱翔，浪花飞舞，构成了一幅美丽的画卷。
            
            南沙群岛不仅风景秀丽，而且资源丰富。这里有丰富的渔业资源和矿产资源。
            勤劳的渔民在这里捕鱼，收获着大海的馈赠。
            南沙群岛是我们祖国的宝岛，我们要好好保护它。
            """,
            "庐山的云雾": """
            庐山的云雾千姿百态，瞬息万变。
            清晨，乳白色的云雾从山谷中升起，像一层薄纱笼罩着群山。
            转眼间，云雾变成了一条条玉带，缠绕在山腰间。
            不一会儿，云雾又变成了一朵朵浪花，在山峰间翻滚。
            
            站在庐山之巅，仿佛置身于仙境之中。
            云雾时而像奔腾的骏马，时而像温顺的绵羊，时而像威武的雄狮。
            这神奇的景象让人流连忘返，赞叹不已。
            """,
            "微笑着承受一切": """
            她是一个坚强的女孩，总是用微笑面对生活中的一切困难。
            记得有一次，她不小心摔倒了，膝盖擦破了皮，鲜血直流。
            但是她并没有哭，而是微笑着站起来，说："没关系，一点小伤而已。"
            
            妈妈生病住院了，她每天放学后都去医院照顾妈妈。
            虽然很累，但她总是微笑着给妈妈讲故事，逗妈妈开心。
            她说："微笑是最好的良药，能让妈妈早日康复。"
            
            真正的坚强不是没有眼泪，而是含着眼泪依然微笑。
            她的微笑感染了身边的每一个人。
            """,
            "花瓣飘香": """
            清晨，我在公园里散步，看到一个小女孩在花丛边。
            她小心地摘下一片带露水的花瓣，双手捧着，飞快地跑远了。
            几天后，我又见到了她。我问她为什么只摘花瓣。
            她低着头不好意思地说："我舍不得把整朵花都摘了..."
            
            小女孩告诉我，妈妈生病了，她想摘些花瓣送给妈妈。
            花瓣摸上去像绒布一样，闻起来有淡淡的清香，妈妈会高兴的。
            
            我被小女孩的孝心感动了。第二天，我买了两盆月季花，
            一盆送给了小女孩，另一盆放在我母亲的阳台上。
            """
        }
        
        all_results = []
        for article in self.knowledge_base:
            title = article['title']
            if title in article_texts:
                text = article_texts[title]
                result = self.analyze_article(text, title)
                all_results.append((title, result))
            else:
                print(f"\n警告：未找到课文'{title}'的示例文本")
        
        return all_results
    
    def grade_student_essay(self, essay_text, topic="我的作文"):
        """批改学生作文（独立功能）"""
        print(f"\n{'='*60}")
        print(f"学生作文批改: {topic}")
        print(f"{'='*60}")
        
        result = self.essay_grader.grade_essay(essay_text, topic)
        
        print(f"作文统计:")
        print(f"  字数: {result['statistics']['word_count']}")
        print(f"  句数: {result['statistics']['sentence_count']}")
        print(f"  段落数: {result['statistics']['paragraph_count']}")
        print(f"  平均句长: {result['statistics']['avg_sentence_length']}字")
        
        print(f"\n综合评分: {result['total_score']}/10")
        print(f"各维度分数:")
        for dim, score in result['dimension_scores'].items():
            print(f"  {dim}: {score}/10")
        
        print(f"\n详细反馈:")
        for category, feedback in result['feedback'].items():
            if feedback and category != 'overall':
                print(f"\n{category}:")
                if isinstance(feedback, list):
                    for item in feedback[:2]:  # 每类显示2条
                        print(f"  • {item}")
                else:
                    print(f"  {feedback}")
        
        print(f"\n总体评价:")
        for item in result['feedback']['overall'][:3]:
            print(f"  • {item}")
        
        return result


# 主函数：端到端演示
def main():
    """主演示函数"""
    print("="*60)
    print("小学生语文阅读理解引擎原型演示")
    print("="*60)
    
    # 初始化引擎
    # 尝试加载知识库文件
    knowledge_path = "../../data/语文教材/sujiao_third_grade.json"
    engine = ChineseReadingComprehensionEngine(knowledge_path)
    
    # 演示1：分析知识库中的课文
    print("\n演示1：苏教版语文课文综合分析")
    print("-"*40)
    article_results = engine.demonstrate_knowledge_base()
    
    # 演示2：批改学生作文示例
    print("\n\n演示2：学生作文批改示例")
    print("-"*40)
    
    student_essay = """
    我最喜欢的人是妈妈。她有一双明亮的眼睛，总是温柔地看着我。
    
    妈妈每天都很忙。早上，她早早起床为我做早餐。然后送我去上学。
    晚上，她还要检查我的作业，帮我复习功课。有时候我遇到难题，妈妈会耐心地教我。
    
    记得有一次，我考试没考好，心里很难过。妈妈没有批评我，而是鼓励我说：
    "失败是成功之母，只要努力，下次一定能考好。"她的话让我重新有了信心。
    
    妈妈的爱像阳光一样温暖。我要好好学习，长大后报答妈妈。
    """
    
    grading_result = engine.grade_student_essay(student_essay, topic="我最喜欢的人")
    
    # 演示3：交互式分析（可选）
    print("\n\n演示3：自定义文本分析")
    print("-"*40)
    
    custom_text = input("请输入要分析的文本（或直接回车使用示例文本）: ")
    if not custom_text.strip():
        custom_text = "春天来了，万物复苏。小草从土里探出头来，花儿绽开了笑脸。"
        print(f"使用示例文本: {custom_text}")
    
    custom_result = engine.analyze_article(custom_text, "自定义文本")
    
    print("\n" + "="*60)
    print("演示完成！")
    print("="*60)
    
    # 保存演示结果（可选）
    output_data = {
        'article_analyses': [
            {
                'title': title,
                'text_understanding': result['text_understanding'],
                'sentiment_analysis': result['sentiment_analysis'],
                'essay_grading_total_score': result['essay_grading']['total_score']
            }
            for title, result in article_results
        ],
        'student_essay_grading': grading_result
    }
    
    # 保存到文件
    output_path = "demo_results.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)
    
    print(f"演示结果已保存到: {output_path}")
    
    return output_data


if __name__ == "__main__":
    main()