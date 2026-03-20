"""
插件框架 - 集成测试
验证插件框架与现有系统的兼容性
"""

import sys
import tempfile
import json
import os
from pathlib import Path


def create_test_environment():
    """创建测试环境"""
    # 创建临时目录
    temp_dir = tempfile.mkdtemp(prefix="plugin_integration_test_")
    
    # 创建插件目录结构
    plugins_dir = Path(temp_dir) / "plugins"
    plugins_dir.mkdir()
    
    configs_dir = Path(temp_dir) / "configs"
    configs_dir.mkdir()
    
    # 创建现有系统的模拟环境
    system_dir = Path(temp_dir) / "system"
    system_dir.mkdir()
    
    # 模拟现有系统的知识图谱模块
    knowledge_graph_code = '''
"""
模拟现有系统的知识图谱模块
"""
from typing import Dict, List

class KnowledgeGraph:
    def __init__(self):
        self.nodes = {}
        self.edges = {}
    
    def add_node(self, node_id: str, data: Dict):
        self.nodes[node_id] = data
    
    def get_node(self, node_id: str) -> Dict:
        return self.nodes.get(node_id, {})
    
    def query(self, pattern: Dict) -> List[Dict]:
        return list(self.nodes.values())
'''
    
    kg_file = system_dir / "knowledge_graph.py"
    kg_file.write_text(knowledge_graph_code)
    
    # 模拟现有系统的IRT引擎
    irt_engine_code = '''
"""
模拟现有系统的IRT引擎
"""
from typing import Dict

class IRTEngine:
    def __init__(self):
        self.learning_rate = 0.1
    
    def update_ability(self, student_id: str, question_id: str, 
                      correct: bool) -> float:
        return 0.5
    
    def get_difficulty(self, question_id: str) -> float:
        return 0.5
'''
    
    irt_file = system_dir / "irt_engine.py"
    irt_file.write_text(irt_engine_code)
    
    return temp_dir, plugins_dir, configs_dir, system_dir


def create_integration_plugin(plugins_dir: Path, system_dir: Path) -> str:
    """创建集成测试插件"""
    plugin_dir = plugins_dir / "integration_plugin"
    plugin_dir.mkdir()
    
    # 描述符文件
    descriptor = {
        "plugin_id": "integration_math_v1.0.0",
        "subject_name": "数学",
        "version": "1.0.0",
        "entry_point": "integration_plugin.MathIntegrationPlugin",
        "supported_grades": ["三年级", "四年级"],
        "dependencies": [
            {
                "module": "knowledge_graph",
                "version": ""
            },
            {
                "module": "irt_engine",
                "version": ""
            }
        ],
        "config_schema": {
            "type": "object",
            "properties": {
                "integration_test": {
                    "type": "boolean",
                    "default": True
                }
            }
        },
        "description": "集成测试插件，验证与现有系统的兼容性",
        "author": "集成测试团队",
        "license": "MIT"
    }
    
    descriptor_file = plugin_dir / "descriptor.json"
    with open(descriptor_file, 'w', encoding='utf-8') as f:
        json.dump(descriptor, f, indent=2)
    
    # 插件实现 - 集成现有系统模块
    plugin_code = f'''
"""
集成测试插件
验证插件框架与现有系统的兼容性
"""
import sys
import os

# 添加模拟系统目录到Python路径
sys.path.insert(0, r"{system_dir}")

from src.plugin_framework.base_plugin import SubjectPlugin
from typing import Dict, List, Optional

try:
    import knowledge_graph
    import irt_engine
    SYSTEM_MODULES_AVAILABLE = True
except ImportError:
    SYSTEM_MODULES_AVAILABLE = False


class MathIntegrationPlugin(SubjectPlugin):
    """数学集成测试插件"""
    
    def __init__(self, subject_name: str = "数学", version: str = "1.0.0"):
        super().__init__(
            plugin_id="integration_math_v1.0.0",
            subject_name=subject_name,
            version=version
        )
        
        # 尝试集成现有系统模块
        self.kg = None
        self.irt = None
        
        if SYSTEM_MODULES_AVAILABLE:
            try:
                self.kg = knowledge_graph.KnowledgeGraph()
                self.irt = irt_engine.IRTEngine()
                self.integration_successful = True
            except Exception:
                self.integration_successful = False
        else:
            self.integration_successful = False
    
    def get_knowledge_graph(self, grade: Optional[str] = None) -> Dict:
        """获取知识图谱，集成现有系统"""
        if self.kg:
            # 使用现有系统的知识图谱
            return {{
                "integration": "successful",
                "system_module": "knowledge_graph",
                "nodes_count": len(self.kg.nodes)
            }}
        else:
            return {{"integration": "failed", "reason": "模块不可用"}}
    
    def generate_exercises(self, difficulty: float, count: int = 10) -> List[Dict]:
        """生成练习题，集成现有系统IRT引擎"""
        exercises = []
        
        for i in range(min(count, 5)):
            exercise = {{
                "question_id": f"INTEGRATION_Q_{{i}}",
                "type": "integration_test",
                "stem": f"集成测试题目 {{i+1}}，难度 {{difficulty}}",
                "difficulty": difficulty,
                "integration_status": self.integration_successful,
                "system_irt_available": bool(self.irt)
            }}
            exercises.append(exercise)
        
        return exercises
    
    def evaluate_answer(self, student_answer: str, standard_answer: str) -> Dict:
        """评估答案，集成现有系统"""
        if self.irt:
            # 使用现有系统的IRT引擎
            ability = self.irt.update_ability("test_student", "test_question", 
                                            student_answer == standard_answer)
            return {{
                "score": 100 if student_answer == standard_answer else 0,
                "ability_estimate": ability,
                "integration": "successful"
            }}
        else:
            return {{
                "score": 100 if student_answer == standard_answer else 0,
                "integration": "simulated"
            }}
    
    def on_load(self) -> bool:
        """插件加载回调"""
        return True
    
    def on_unload(self) -> bool:
        """插件卸载回调"""
        return True
'''
    
    plugin_file = plugin_dir / "integration_plugin.py"
    with open(plugin_file, 'w', encoding='utf-8') as f:
        f.write(plugin_code)
    
    return str(descriptor_file)


def run_integration_tests() -> bool:
    """运行集成测试"""
    import shutil
    
    print("开始插件框架集成测试...")
    print("-" * 40)
    
    temp_dir = None
    
    try:
        # 创建测试环境
        temp_dir, plugins_dir, configs_dir, system_dir = create_test_environment()
        
        print(f"✓ 创建测试环境: {temp_dir}")
        
        # 创建集成测试插件
        descriptor_path = create_integration_plugin(plugins_dir, system_dir)
        print(f"✓ 创建集成测试插件")
        
        # 导入插件框架
        sys.path.insert(0, str(Path(__file__).parent.parent.parent))
        
        from src.plugin_framework.plugin_registry import PluginRegistry
        
        # 创建注册中心
        registry = PluginRegistry(
            plugins_base_dir=str(plugins_dir),
            config_base_dir=str(configs_dir)
        )
        
        print("✓ 初始化插件注册中心")
        
        # 测试1: 注册插件
        try:
            plugin_id = registry.register_plugin(descriptor_path)
            print(f"✓ 插件注册成功: {plugin_id}")
        except Exception as e:
            print(f"✗ 插件注册失败: {e}")
            return False
        
        # 测试2: 加载插件
        try:
            success = registry.load_plugin(plugin_id)
            if success:
                print(f"✓ 插件加载成功")
            else:
                print(f"✗ 插件加载失败")
                return False
        except Exception as e:
            print(f"✗ 插件加载异常: {e}")
            return False
        
        # 测试3: 获取插件实例
        try:
            plugin = registry.get_plugin("数学", "三年级")
            if plugin:
                print(f"✓ 获取插件实例成功")
                print(f"  插件类型: {type(plugin).__name__}")
                print(f"  学科: {plugin.subject_name}")
            else:
                print(f"✗ 获取插件实例失败")
                return False
        except Exception as e:
            print(f"✗ 获取插件实例异常: {e}")
            return False
        
        # 测试4: 测试插件功能
        try:
            # 测试知识图谱获取
            kg_data = plugin.get_knowledge_graph()
            print(f"✓ 知识图谱获取: {kg_data.get('integration', 'unknown')}")
            
            # 测试练习题生成
            exercises = plugin.generate_exercises(0.6, 3)
            print(f"✓ 生成练习题: {len(exercises)} 道")
            
            # 测试答案评估
            evaluation = plugin.evaluate_answer("答案", "答案")
            print(f"✓ 答案评估得分: {evaluation.get('score', 'N/A')}")
            
        except Exception as e:
            print(f"✗ 插件功能测试失败: {e}")
            return False
        
        # 测试5: 配置管理
        try:
            new_config = {"integration_test": True, "new_setting": "value"}
            success = registry.update_plugin_config(plugin_id, new_config)
            if success:
                print(f"✓ 插件配置更新成功")
            else:
                print(f"✗ 插件配置更新失败")
                return False
        except Exception as e:
            print(f"✗ 插件配置管理异常: {e}")
            return False
        
        # 测试6: 插件列表
        try:
            plugins = registry.list_plugins()
            if len(plugins) > 0:
                print(f"✓ 插件列表获取成功: {len(plugins)} 个插件")
            else:
                print(f"✗ 插件列表为空")
                return False
        except Exception as e:
            print(f"✗ 插件列表获取异常: {e}")
            return False
        
        # 测试7: 插件扫描
        try:
            registered = registry.scan_plugins()
            if len(registered) > 0:
                print(f"✓ 插件扫描成功: {len(registered)} 个插件")
            else:
                print(f"✗ 插件扫描未发现插件")
        except Exception as e:
            print(f"✗ 插件扫描异常: {e}")
            return False
        
        # 测试8: 插件卸载
        try:
            success = registry.unload_plugin(plugin_id)
            if success:
                print(f"✓ 插件卸载成功")
            else:
                print(f"✗ 插件卸载失败")
                return False
        except Exception as e:
            print(f"✗ 插件卸载异常: {e}")
            return False
        
        # 测试9: 插件注销
        try:
            success = registry.unregister_plugin(plugin_id)
            if success:
                print(f"✓ 插件注销成功")
            else:
                print(f"✗ 插件注销失败")
                return False
        except Exception as e:
            print(f"✗ 插件注销异常: {e}")
            return False
        
        print("-" * 40)
        print("🎉 所有集成测试通过！")
        
        return True
        
    except Exception as e:
        print(f"✗ 集成测试过程异常: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        # 清理临时目录
        if temp_dir and os.path.exists(temp_dir):
            try:
                shutil.rmtree(temp_dir)
                print(f"✓ 清理测试环境")
            except:
                pass


if __name__ == "__main__":
    success = run_integration_tests()
    sys.exit(0 if success else 1)