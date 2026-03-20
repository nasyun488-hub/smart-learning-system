"""
历史学科插件使用示例
展示历史插件的核心功能使用方法
"""

import sys
import os
import json
from typing import Dict, List

# 添加插件路径到系统路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

def demo_basic_functionality():
    """演示历史插件基本功能"""
    print("=" * 60)
    print("历史学科插件功能演示")
    print("=" * 60)
    
    try:
        # 导入历史插件
        from src.学科插件.历史插件.history_plugin import HistoryPlugin
        
        # 创建插件实例
        print("1. 创建历史插件实例...")
        history_plugin = HistoryPlugin()
        print(f"   插件ID: {history_plugin.plugin_id}")
        print(f"   学科名称: {history_plugin.subject_name}")
        print(f"   版本: {history_plugin.version}")
        
        # 获取知识图谱
        print("\n2. 获取三年级历史知识图谱...")
        kg_grade3 = history_plugin.get_knowledge_graph("三年级")
        print(f"   节点数量: {len(kg_grade3.get('nodes', []))}")
        print(f"   边数量: {len(kg_grade3.get('edges', []))}")
        
        # 显示部分节点信息
        print("   前3个节点:")
        for i, node in enumerate(kg_grade3.get('nodes', [])[:3]):
            print(f"     {i+1}. {node.get('label', '')} ({node.get('period', '')})")
        
        # 获取四年级知识图谱
        print("\n3. 获取四年级历史知识图谱...")
        kg_grade4 = history_plugin.get_knowledge_graph("四年级")
        print(f"   节点数量: {len(kg_grade4.get('nodes', []))}")
        
        # 生成练习题
        print("\n4. 生成历史练习题...")
        exercises = history_plugin.generate_exercises(difficulty=0.5, count=3)
        print(f"   生成了{len(exercises)}道题目:")
        for i, exercise in enumerate(exercises):
            print(f"     {i+1}. {exercise.get('type', '')}: {exercise.get('question', '')[:50]}...")
        
        # 评估答案示例
        print("\n5. 评估历史答案...")
        student_answer = "秦统一中国发生在公元前221年，建立了我国第一个统一的多民族封建国家。"
        standard_answer = "公元前221年，秦王嬴政灭六国，建立秦朝，开创了我国统一多民族封建国家的新纪元。"
        evaluation = history_plugin.evaluate_answer(student_answer, standard_answer)
        print(f"   学生答案: {student_answer[:50]}...")
        print(f"   得分: {evaluation.get('score', 0)}")
        print(f"   反馈: {evaluation.get('feedback', '')}")
        
        # 演示时间线分析功能
        print("\n6. 演示时间线分析功能...")
        timeline_start = history_plugin.start_timeline_analysis(
            student_id="student_001",
            topic="中国古代统一王朝的兴衰"
        )
        print(f"   分析ID: {timeline_start.get('analysis_id')}")
        print(f"   当前步骤: {timeline_start.get('current_step')}")
        print(f"   指导: {timeline_start.get('guidance', '')}")
        
        # 提交一个历史事件
        event_data = {
            "label": "秦统一中国",
            "time": "公元前221年",
            "location": "咸阳",
            "description": "秦王嬴政灭六国，完成统一，建立秦朝",
            "key_figures": ["秦始皇嬴政"]
        }
        
        event_result = history_plugin.submit_event(
            analysis_id=timeline_start.get('analysis_id'),
            event=event_data
        )
        print(f"   提交事件评估: {event_result.get('event_evaluation', {}).get('feedback', '')}")
        
        print("\n" + "=" * 60)
        print("演示完成！历史插件功能正常。")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"演示过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        return False

def demo_advanced_features():
    """演示高级功能"""
    print("\n" + "=" * 60)
    print("历史插件高级功能演示")
    print("=" * 60)
    
    try:
        from src.学科插件.历史插件.history_plugin import HistoryPlugin
        
        plugin = HistoryPlugin()
        
        # 获取完整知识图谱
        print("1. 获取完整历史知识图谱摘要...")
        full_kg = plugin.get_knowledge_graph()
        summary = full_kg.get("grade_summary", {})
        print(f"   总节点数: {summary.get('total_nodes', 0)}")
        print(f"   总边数: {summary.get('total_edges', 0)}")
        print(f"   可用年级: {', '.join(summary.get('available_grades', []))}")
        
        # 演示不同难度的题目生成
        print("\n2. 不同难度题目生成演示:")
        difficulties = [0.2, 0.5, 0.8]
        for difficulty in difficulties:
            exercises = plugin.generate_exercises(difficulty=difficulty, count=2)
            print(f"   难度{difficulty}: {len(exercises)}道题目")
            for exercise in exercises:
                print(f"     - {exercise.get('type', '')}: {exercise.get('question', '')[:40]}...")
        
        # 演示评估量规使用
        print("\n3. 历史评估量规结构:")
        rubrics = plugin.assessment_rubrics
        if rubrics:
            thinking_rubrics = rubrics.get("historical_thinking_rubrics", [])
            print(f"   评估维度数量: {len(thinking_rubrics)}")
            for rubric in thinking_rubrics:
                print(f"     - {rubric.get('dimension', '')}: {rubric.get('weight', 0)}权重")
        
        # 演示插件配置
        print("\n4. 插件配置演示:")
        config = plugin.config
        print(f"   时间线分析启用: {config.get('timeline_analysis_enabled', False)}")
        print(f"   最大事件连接数: {config.get('max_event_connections', 0)}")
        print(f"   评估权重: {config.get('assessment_weights', {})}")
        
        print("\n" + "=" * 60)
        print("高级功能演示完成！")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"高级功能演示错误: {e}")
        return False

def demo_integration_with_system():
    """演示与主系统的集成"""
    print("\n" + "=" * 60)
    print("与主系统集成演示")
    print("=" * 60)
    
    try:
        # 模拟主系统的插件管理器
        class MockPluginRegistry:
            def __init__(self):
                self.plugins = {}
            
            def register_plugin(self, plugin_instance):
                self.plugins[plugin_instance.plugin_id] = plugin_instance
                print(f"   已注册插件: {plugin_instance.plugin_id}")
            
            def get_plugin(self, subject_name, grade=None):
                for plugin in self.plugins.values():
                    if plugin.subject_name == subject_name:
                        if grade:
                            # 检查插件是否支持该年级
                            if grade in plugin.config.get("supported_grades", []):
                                return plugin
                        else:
                            return plugin
                return None
        
        print("1. 模拟插件注册过程...")
        registry = MockPluginRegistry()
        
        from src.学科插件.历史插件.history_plugin import HistoryPlugin
        history_plugin = HistoryPlugin()
        registry.register_plugin(history_plugin)
        
        print("\n2. 模拟系统请求历史插件...")
        plugin = registry.get_plugin("历史", "四年级")
        if plugin:
            print(f"   成功获取历史插件，版本: {plugin.version}")
            
            # 演示实际使用
            kg = plugin.get_knowledge_graph("四年级")
            print(f"   获取四年级知识图谱，包含{len(kg.get('nodes', []))}个节点")
            
            # 生成练习题
            exercises = plugin.generate_exercises(difficulty=0.6, count=2)
            print(f"   生成{len(exercises)}道练习题")
            
            # 评估答案
            evaluation = plugin.evaluate_answer(
                "商朝的主要特征是青铜器和甲骨文",
                "商朝以高超的青铜铸造技术和成熟的甲骨文字体系著称"
            )
            print(f"   评估得分: {evaluation.get('score', 0)}")
        
        print("\n" + "=" * 60)
        print("集成演示完成！")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"集成演示错误: {e}")
        return False

def save_demo_output():
    """保存演示输出到文件"""
    output_file = "history_plugin_demo_output.md"
    
    import io
    from contextlib import redirect_stdout
    
    f = io.StringIO()
    with redirect_stdout(f):
        demo_basic_functionality()
        demo_advanced_features()
        demo_integration_with_system()
    
    output_content = f.getvalue()
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# 历史学科插件演示输出\n\n")
        f.write("## 演示时间\n")
        f.write(f"{datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}\n\n")
        f.write("## 演示内容\n\n")
        f.write(output_content)
    
    print(f"演示输出已保存到: {output_file}")
    return output_file

if __name__ == "__main__":
    print("历史学科插件演示程序")
    print("开始演示...\n")
    
    # 执行演示
    success1 = demo_basic_functionality()
    success2 = demo_advanced_features()
    success3 = demo_integration_with_system()
    
    if success1 and success2 and success3:
        print("\n所有演示均成功完成！")
        
        # 可选：保存输出到文件
        try:
            save_demo_output()
        except:
            pass
        
        print("\n历史插件已准备好与主系统集成。")
    else:
        print("\n演示过程中出现一些问题，请检查插件实现。")