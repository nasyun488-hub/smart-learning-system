#!/usr/bin/env python3
"""
最小化集成测试 - 验证核心组件基本功能
"""

import sys
import os
import json
import time
import logging

# 添加路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MinimalIntegrationTest:
    """最小化集成测试"""
    
    def __init__(self):
        self.results = []
        
    def test_1_plugin_instantiation(self):
        """测试1: 插件实例化"""
        print("\n=== 测试1: 插件实例化 ===")
        try:
            # 测试科学插件
            from src.学科插件.科学插件.science_plugin import SciencePlugin
            science_plugin = SciencePlugin(
                plugin_id="science_sujiao_v1.0.0",
                subject_name="科学",
                version="1.0.0"
            )
            print("✓ 科学插件实例化成功")
            
            # 测试历史插件
            from src.学科插件.历史插件.history_plugin import HistoryPlugin
            history_plugin = HistoryPlugin(
                plugin_id="history_sujiao_v1.0.0",
                subject_name="历史",
                version="1.0.0"
            )
            print("✓ 历史插件实例化成功")
            
            return True
        except Exception as e:
            print(f"✗ 插件实例化失败: {e}")
            return False
    
    def test_2_english_agent_basic(self):
        """测试2: 英语单词学习Agent基本功能"""
        print("\n=== 测试2: 英语单词学习Agent ===")
        try:
            from src.英语单词学习Agent.irt_word_agent import EnglishWordLearningAgent
            agent = EnglishWordLearningAgent()
            
            # 基本方法检查
            methods = ['set_student_context', 'get_recommended_words', 'submit_answer']
            all_exist = all(hasattr(agent, method) for method in methods)
            
            if all_exist:
                print("✓ 英语Agent核心方法存在")
                return True
            else:
                print("✗ 英语Agent缺少某些方法")
                return False
                
        except Exception as e:
            print(f"✗ 英语Agent测试失败: {e}")
            return False
    
    def test_3_cross_disciplinary_engine(self):
        """测试3: 多学科协同引擎基本功能"""
        print("\n=== 测试3: 多学科协同引擎 ===")
        try:
            from src.多学科协同.cross_disciplinary_engine import CrossDisciplinaryEngine
            engine = CrossDisciplinaryEngine()
            
            # 检查组件
            components = ['knowledge_associator', 'question_generator', 'path_planner', 'assessment_integrator']
            all_exist = all(hasattr(engine, component) for component in components)
            
            if all_exist:
                print("✓ 协同引擎核心组件存在")
                return True
            else:
                print("✗ 协同引擎缺少某些组件")
                return False
                
        except Exception as e:
            print(f"✗ 协同引擎测试失败: {e}")
            return False
    
    def test_4_multimodal_analysis(self):
        """测试4: 多模态学情分析基本功能"""
        print("\n=== 测试4: 多模态学情分析 ===")
        try:
            from src.多模态学情分析引擎.main import MultimodalAnalyzer
            analyzer = MultimodalAnalyzer()
            
            if hasattr(analyzer, 'analyze_reading_session'):
                print("✓ 多模态分析器核心方法存在")
                return True
            else:
                print("✗ 多模态分析器缺少关键方法")
                return False
                
        except Exception as e:
            print(f"✗ 多模态分析测试失败: {e}")
            return False
    
    def test_5_plugin_registry_functionality(self):
        """测试5: 插件注册中心功能"""
        print("\n=== 测试5: 插件注册中心 ===")
        try:
            from src.plugin_framework.plugin_registry import PluginRegistry
            
            # 创建注册中心，指定正确的插件目录
            registry = PluginRegistry(plugins_base_dir="src/学科插件")
            
            # 尝试扫描插件
            plugin_ids = registry.scan_plugins()
            
            if plugin_ids:
                print(f"✓ 插件注册中心扫描到 {len(plugin_ids)} 个插件")
                print(f"  插件ID示例: {plugin_ids[:3]}")
                return True
            else:
                print("✗ 插件注册中心未扫描到插件")
                return False
                
        except Exception as e:
            print(f"✗ 插件注册中心测试失败: {e}")
            return False
    
    def run_all_tests(self):
        """运行所有测试"""
        print("=" * 60)
        print("智能伴学系统最小化集成测试")
        print("=" * 60)
        
        tests = [
            ("插件实例化", self.test_1_plugin_instantiation),
            ("英语Agent", self.test_2_english_agent_basic),
            ("协同引擎", self.test_3_cross_disciplinary_engine),
            ("多模态分析", self.test_4_multimodal_analysis),
            ("插件注册中心", self.test_5_plugin_registry_functionality),
        ]
        
        results = {}
        for test_name, test_func in tests:
            start_time = time.time()
            result = test_func()
            execution_time = time.time() - start_time
            results[test_name] = {
                "passed": result,
                "execution_time": round(execution_time, 3)
            }
            print(f"  {test_name}: {'✓' if result else '✗'} ({execution_time:.2f}s)")
        
        # 生成报告
        self.generate_report(results)
        
        return results
    
    def generate_report(self, results):
        """生成测试报告"""
        print("\n" + "=" * 60)
        print("测试报告")
        print("=" * 60)
        
        total = len(results)
        passed = sum(1 for r in results.values() if r["passed"])
        pass_rate = (passed / total * 100) if total > 0 else 0
        
        print(f"总测试项数: {total}")
        print(f"通过测试项: {passed}")
        print(f"失败测试项: {total - passed}")
        print(f"通过率: {pass_rate:.1f}%")
        
        # 详细结果
        print("\n详细结果:")
        for test_name, result in results.items():
            status = "✓ 通过" if result["passed"] else "✗ 失败"
            print(f"  {test_name}: {status} ({result['execution_time']}s)")
        
        # 问题分析与建议
        failures = [(name, result) for name, result in results.items() if not result["passed"]]
        if failures:
            print("\n问题分析:")
            for name, result in failures:
                print(f"  - {name}: 核心组件功能验证失败")
            
            print("\n改进建议:")
            print("  1. 检查插件目录配置，确保插件在正确的位置")
            print("  2. 验证各核心模块的API接口是否一致")
            print("  3. 运行单元测试，确保各模块独立功能正常")
            print("  4. 检查依赖包是否正确安装")
        else:
            print("\n✓ 所有基础测试通过，系统核心组件基本功能正常")
        
        # 保存报告
        self.save_to_file(results)
    
    def save_to_file(self, results):
        """保存测试结果到文件"""
        report_data = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "summary": {
                "total_tests": len(results),
                "passed_tests": sum(1 for r in results.values() if r["passed"]),
                "failed_tests": sum(1 for r in results.values() if not r["passed"]),
                "pass_rate": round((sum(1 for r in results.values() if r["passed"]) / len(results) * 100), 1) if results else 0
            },
            "detailed_results": results
        }
        
        # 确保目录存在
        os.makedirs("outputs/集成测试", exist_ok=True)
        
        # 保存JSON格式
        json_file = "outputs/集成测试/最小化测试报告.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)
        
        # 生成Markdown报告
        md_file = "outputs/集成测试/最小化测试报告.md"
        md_content = self.generate_markdown_report(report_data)
        
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        print(f"\n报告已保存到: {json_file} 和 {md_file}")
    
    def generate_markdown_report(self, report_data):
        """生成Markdown格式报告"""
        summary = report_data["summary"]
        
        md = "# 智能伴学系统最小化集成测试报告\n\n"
        md += f"**生成时间**: {report_data['timestamp']}\n\n"
        
        md += "## 测试概述\n\n"
        md += "本次测试验证系统核心组件的基本功能可用性，包括插件实例化、核心引擎组件检查等。\n\n"
        
        md += "## 测试统计\n\n"
        md += f"- **总测试项数**: {summary['total_tests']}\n"
        md += f"- **通过测试项**: {summary['passed_tests']}\n"
        md += f"- **失败测试项**: {summary['failed_tests']}\n"
        md += f"- **通过率**: {summary['pass_rate']}%\n\n"
        
        md += "## 详细结果\n\n"
        md += "| 测试项 | 结果 | 执行时间 |\n"
        md += "|--------|------|----------|\n"
        
        for test_name, result in report_data["detailed_results"].items():
            status = "✅ 通过" if result["passed"] else "❌ 失败"
            md += f"| {test_name} | {status} | {result['execution_time']}s |\n"
        
        md += "\n## 结论\n\n"
        
        if summary['pass_rate'] == 100:
            md += "✅ **所有基础测试通过** - 系统核心组件基本功能正常，可以进行全面集成测试。\n"
        elif summary['pass_rate'] >= 60:
            md += "⚠ **部分测试通过** - 系统基础功能基本可用，但需要修复失败项。\n"
        else:
            md += "❌ **测试失败较多** - 系统核心组件存在较多问题，需要重点修复。\n"
        
        return md


if __name__ == "__main__":
    test = MinimalIntegrationTest()
    test.run_all_tests()