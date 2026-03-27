"""
插件框架 - 插件注册中心测试
"""

import unittest
import json
import tempfile
import shutil
from pathlib import Path

from .test_base import PluginFrameworkTestCase
from src.plugin_framework.plugin_registry import PluginRegistry
from src.plugin_framework.base_plugin import SubjectPlugin


class TestPluginRegistry(PluginFrameworkTestCase):
    """插件注册中心测试"""
    
    def setUp(self):
        super().setUp()
        
        # 创建测试插件目录结构
        self.plugins_dir = Path(self.temp_dir) / "plugins"
        self.plugins_dir.mkdir()
        
        self.config_dir = Path(self.temp_dir) / "configs"
        
        # 创建注册中心
        self.registry = PluginRegistry(
            auto_scan=False,
            plugins_base_dir=str(self.plugins_dir),
            config_base_dir=str(self.config_dir)
        )
        
        # 创建测试插件
        self.create_test_plugin()
    
    def create_test_plugin(self):
        """创建测试插件"""
        plugin_dir = self.plugins_dir / "test_math_plugin"
        plugin_dir.mkdir()
        
        # 描述符文件
        descriptor = {
            "plugin_id": "test_math_plugin_v1.0.0",
            "subject_name": "数学",
            "version": "1.0.0",
            "entry_point": "test_math_plugin.TestMathPlugin",
            "supported_grades": ["三年级", "四年级"],
            "dependencies": [],
            "config_schema": {
                "type": "object",
                "properties": {
                    "difficulty": {
                        "type": "string",
                        "default": "中等"
                    }
                }
            },
            "description": "数学测试插件",
            "author": "测试团队",
            "license": "MIT"
        }
        
        descriptor_file = plugin_dir / "descriptor.json"
        with open(descriptor_file, 'w', encoding='utf-8') as f:
            json.dump(descriptor, f, indent=2)
        
        # 插件实现文件
        plugin_code = '''
from src.plugin_framework.base_plugin import SubjectPlugin
from typing import Dict, List, Optional

class TestMathPlugin(SubjectPlugin):
    """数学插件实现"""
    
    def __init__(self, subject_name: str = "数学", version: str = "1.0.0"):
        super().__init__(
            plugin_id="math_sujiao_v1.0.0",
            subject_name=subject_name,
            version=version
        )
    
    def get_knowledge_graph(self, grade: Optional[str] = None) -> Dict:
        return {"test": "data"}
    
    def generate_exercises(self, difficulty: float, count: int = 10) -> List[Dict]:
        return [{"question": "test"}]
    
    def evaluate_answer(self, student_answer: str, standard_answer: str) -> Dict:
        return {"score": 100}
    
    def on_load(self) -> bool:
        return True
    
    def on_unload(self) -> bool:
        return True
'''
        
        plugin_file = plugin_dir / "test_math_plugin.py"
        with open(plugin_file, 'w', encoding='utf-8') as f:
            f.write(plugin_code)
        
        self.test_plugin_descriptor = str(descriptor_file)
        self.test_plugin_id = "test_math_plugin_v1.0.0"
    
    def test_initialization(self):
        """测试初始化"""
        self.assertIsNotNone(self.registry)
        self.assertIsNotNone(self.registry.validator)
        self.assertIsNotNone(self.registry.config_manager)
    
    def test_register_plugin(self):
        """测试注册插件"""
        plugin_id = self.registry.register_plugin(self.test_plugin_descriptor)
        
        self.assertEqual(plugin_id, self.test_plugin_id)
        
        # 验证插件已注册
        plugin_info = self.registry.get_plugin_by_id(plugin_id)
        self.assertIsNotNone(plugin_info)
        self.assertEqual(plugin_info.plugin_id, plugin_id)
        self.assertEqual(plugin_info.subject_name, "数学")
    
    def test_register_duplicate_plugin(self):
        """测试注册重复插件"""
        plugin_id = self.registry.register_plugin(self.test_plugin_descriptor)
        
        with self.assertRaises(ValueError) as context:
            self.registry.register_plugin(self.test_plugin_descriptor)
        
        self.assertIn("已注册", str(context.exception))
    
    def test_register_plugin_from_dir(self):
        """测试从目录注册插件"""
        plugin_dir = Path(self.test_plugin_descriptor).parent
        plugin_id = self.registry.register_plugin_from_dir(str(plugin_dir))
        
        self.assertEqual(plugin_id, self.test_plugin_id)
    
    def test_unregister_plugin(self):
        """测试注销插件"""
        plugin_id = self.registry.register_plugin(self.test_plugin_descriptor)
        
        result = self.registry.unregister_plugin(plugin_id)
        self.assertTrue(result)
        
        # 验证插件已移除
        plugin_info = self.registry.get_plugin_by_id(plugin_id)
        self.assertIsNone(plugin_info)
    
    def test_unregister_nonexistent_plugin(self):
        """测试注销不存在的插件"""
        result = self.registry.unregister_plugin("nonexistent_plugin")
        self.assertFalse(result)
    
    def test_get_plugin(self):
        """测试获取插件实例"""
        plugin_id = self.registry.register_plugin(self.test_plugin_descriptor)
        
        # 加载插件
        self.registry.load_plugin(plugin_id)
        
        # 获取插件实例
        plugin = self.registry.get_plugin("数学", "三年级")
        
        self.assertIsNotNone(plugin)
        self.assertIsInstance(plugin, SubjectPlugin)
        self.assertEqual(plugin.subject_name, "数学")
    
    def test_get_plugin_with_version(self):
        """测试带版本要求的插件获取"""
        plugin_id = self.registry.register_plugin(self.test_plugin_descriptor)
        self.registry.load_plugin(plugin_id)
        
        # 版本完全匹配
        plugin = self.registry.get_plugin("数学", "三年级", "1.0.0")
        self.assertIsNotNone(plugin)
        
        # 版本不匹配
        plugin = self.registry.get_plugin("数学", "三年级", "2.0.0")
        self.assertIsNone(plugin)
    
    def test_get_plugin_not_found(self):
        """测试获取不存在的插件"""
        plugin = self.registry.get_plugin("不存在的学科", "三年级")
        self.assertIsNone(plugin)
    
    def test_list_plugins(self):
        """测试列出插件"""
        # 注册插件
        plugin_id = self.registry.register_plugin(self.test_plugin_descriptor)
        
        # 列出所有插件
        plugins = self.registry.list_plugins()
        
        self.assertEqual(len(plugins), 1)
        self.assertEqual(plugins[0]["plugin_id"], plugin_id)
        self.assertEqual(plugins[0]["subject_name"], "数学")
        
        # 按学科列出
        math_plugins = self.registry.list_plugins(subject_name="数学")
        self.assertEqual(len(math_plugins), 1)
        
        # 按学科和年级列出
        grade3_plugins = self.registry.list_plugins(subject_name="数学", grade="三年级")
        self.assertEqual(len(grade3_plugins), 1)
        
        # 不存在的学科
        empty_plugins = self.registry.list_plugins(subject_name="不存在的学科")
        self.assertEqual(len(empty_plugins), 0)
    
    def test_load_unload_plugin(self):
        """测试加载和卸载插件"""
        plugin_id = self.registry.register_plugin(self.test_plugin_descriptor)
        
        # 加载
        result = self.registry.load_plugin(plugin_id)
        self.assertTrue(result)
        
        plugin_info = self.registry.get_plugin_by_id(plugin_id)
        self.assertTrue(plugin_info.is_loaded())
        
        # 卸载
        result = self.registry.unload_plugin(plugin_id)
        self.assertTrue(result)
        self.assertFalse(plugin_info.is_loaded())
    
    def test_set_plugin_active(self):
        """测试设置插件活跃状态"""
        plugin_id = self.registry.register_plugin(self.test_plugin_descriptor)
        self.registry.load_plugin(plugin_id)
        
        plugin_info = self.registry.get_plugin_by_id(plugin_id)
        
        # 设置为非活跃
        result = self.registry.set_plugin_active(plugin_id, False)
        self.assertTrue(result)
        self.assertFalse(plugin_info.is_active())
        
        # 设置为活跃
        result = self.registry.set_plugin_active(plugin_id, True)
        self.assertTrue(result)
        self.assertTrue(plugin_info.is_active())
    
    def test_update_plugin_config(self):
        """测试更新插件配置"""
        plugin_id = self.registry.register_plugin(self.test_plugin_descriptor)
        
        new_config = {
            "difficulty": "困难",
            "new_setting": "value"
        }
        
        result = self.registry.update_plugin_config(plugin_id, new_config)
        self.assertTrue(result)
        
        # 验证配置已保存
        config = self.registry.config_manager.load_config(plugin_id, {})
        self.assertEqual(config["difficulty"], "困难")
        self.assertEqual(config["new_setting"], "value")
    
    def test_scan_plugins(self):
        """测试扫描插件"""
        # 扫描前应没有插件
        plugins_before = self.registry.list_plugins()
        self.assertEqual(len(plugins_before), 0)
        
        # 扫描插件
        registered = self.registry.scan_plugins()
        
        self.assertEqual(len(registered), 1)
        self.assertEqual(registered[0], self.test_plugin_id)
        
        # 扫描后应有插件
        plugins_after = self.registry.list_plugins()
        self.assertEqual(len(plugins_after), 1)
        
        # 清理：注销测试插件
        self.registry.unregister_plugin(self.test_plugin_id)
    
    def test_get_available_subjects(self):
        """测试获取可用学科"""
        plugin_id = self.registry.register_plugin(self.test_plugin_descriptor)
        
        subjects = self.registry.get_available_subjects()
        
        self.assertEqual(len(subjects), 1)
        self.assertIn("数学", subjects)
    
    def test_get_available_grades(self):
        """测试获取可用年级"""
        plugin_id = self.registry.register_plugin(self.test_plugin_descriptor)
        
        grades = self.registry.get_available_grades()
        
        self.assertIn("三年级", grades)
        self.assertIn("四年级", grades)
    
    def test_context_manager(self):
        """测试上下文管理器"""
        with PluginRegistry(
            auto_scan=False,
            plugins_base_dir=str(self.plugins_dir),
            config_base_dir=str(self.config_dir)
        ) as registry:
            
            # 如果插件已存在则先注销（可能由其他测试留下）
            existing = registry.get_plugin_by_id(self.test_plugin_id)
            if existing:
                registry.unregister_plugin(self.test_plugin_id)
            
            plugin_id = registry.register_plugin(self.test_plugin_descriptor)
            registry.load_plugin(plugin_id)
            
            self.assertIsNotNone(registry.get_plugin_by_id(plugin_id))
        
        # 上下文退出后，插件应被卸载
        # 但注册中心实例仍然存在
        self.assertIsNotNone(registry)
    
    def test_global_registry(self):
        """测试全局注册中心"""
        from src.plugin_framework.plugin_registry import (
            get_global_registry,
            register_plugin,
            get_plugin
        )
        
        # 获取全局注册中心
        global_registry = get_global_registry()
        self.assertIsNotNone(global_registry)
        
        # 同一个进程应返回相同实例
        another_ref = get_global_registry()
        self.assertIs(global_registry, another_ref)


if __name__ == "__main__":
    unittest.main()