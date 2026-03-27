"""
插件框架 - 描述符验证器测试
"""

import unittest
import json
from pathlib import Path

from .test_base import PluginFrameworkTestCase
from src.plugin_framework.descriptor_validator import (
    PluginDescriptorValidator,
    DescriptorValidationError
)


class TestDescriptorValidator(PluginFrameworkTestCase):
    """描述符验证器测试"""
    
    def setUp(self):
        super().setUp()
        self.validator = PluginDescriptorValidator()
        
        # 有效描述符数据
        self.valid_descriptor = {
            "plugin_id": "math_sujiao_v1.0.0",
            "subject_name": "数学",
            "version": "1.0.0",
            "entry_point": "math_plugin.MathPlugin",
            "supported_grades": ["三年级", "四年级"],
            "dependencies": [
                {
                    "module": "json",
                    "version": ""
                }
            ],
            "config_schema": {
                "type": "object",
                "properties": {
                    "difficulty": {
                        "type": "string",
                        "default": "中等"
                    }
                }
            },
            "description": "数学学科插件",
            "author": "智能伴学团队",
            "license": "Apache-2.0"
        }
    
    def test_valid_descriptor(self):
        """测试有效描述符"""
        result = self.validator.validate_descriptor_data(self.valid_descriptor)
        self.assertEqual(result["plugin_id"], "math_sujiao_v1.0.0")
        self.assertEqual(result["subject_name"], "数学")
        self.assertEqual(result["version"], "1.0.0")
    
    def test_missing_required_field(self):
        """测试缺少必需字段"""
        # 缺少plugin_id
        invalid_data = self.valid_descriptor.copy()
        del invalid_data["plugin_id"]
        
        with self.assertRaises(DescriptorValidationError) as context:
            self.validator.validate_descriptor_data(invalid_data)
        
        self.assertIn("缺少必需字段", str(context.exception))
    
    def test_invalid_plugin_id_format(self):
        """测试无效的插件ID格式"""
        invalid_data = self.valid_descriptor.copy()
        invalid_data["plugin_id"] = "invalid-id"  # 不符合格式
        
        with self.assertRaises(DescriptorValidationError) as context:
            self.validator.validate_descriptor_data(invalid_data)
        
        self.assertIn("插件ID格式错误", str(context.exception))
    
    def test_invalid_subject_name(self):
        """测试无效的学科名称"""
        invalid_data = self.valid_descriptor.copy()
        invalid_data["subject_name"] = "无效学科"
        
        with self.assertRaises(DescriptorValidationError) as context:
            self.validator.validate_descriptor_data(invalid_data)
        
        if self.validator._schema_validator:
            self.assertIn("Schema验证失败", str(context.exception))
        else:
            self.assertIn("无效的学科名称", str(context.exception))
    
    def test_invalid_version_format(self):
        """测试无效的版本号格式"""
        invalid_data = self.valid_descriptor.copy()
        invalid_data["version"] = "1.0"  # 缺少修订号
        
        with self.assertRaises(DescriptorValidationError) as context:
            self.validator.validate_descriptor_data(invalid_data)
        
        self.assertIn("版本号格式错误", str(context.exception))
    
    def test_empty_supported_grades(self):
        """测试空的年级列表"""
        invalid_data = self.valid_descriptor.copy()
        invalid_data["supported_grades"] = []
        
        with self.assertRaises(DescriptorValidationError) as context:
            self.validator.validate_descriptor_data(invalid_data)
        
        if self.validator._schema_validator:
            self.assertIn("Schema验证失败", str(context.exception))
        else:
            self.assertIn("supported_grades不能为空", str(context.exception))
    
    def test_invalid_grade(self):
        """测试无效的年级"""
        invalid_data = self.valid_descriptor.copy()
        invalid_data["supported_grades"] = ["七年级"]  # 超出小学范围
        
        with self.assertRaises(DescriptorValidationError) as context:
            self.validator.validate_descriptor_data(invalid_data)
        
        if self.validator._schema_validator:
            self.assertIn("Schema验证失败", str(context.exception))
        else:
            self.assertIn("无效的年级", str(context.exception))
    
    def test_file_validation(self):
        """测试文件验证"""
        descriptor_file = self.create_temp_descriptor(self.valid_descriptor)
        
        result = self.validator.validate_descriptor_file(descriptor_file)
        self.assertEqual(result["plugin_id"], "math_sujiao_v1.0.0")
    
    def test_invalid_json_file(self):
        """测试无效的JSON文件"""
        temp_file = Path(self.temp_dir) / "invalid.json"
        with open(temp_file, 'w', encoding='utf-8') as f:
            f.write("这不是有效的JSON")
        
        with self.assertRaises(DescriptorValidationError) as context:
            self.validator.validate_descriptor_file(str(temp_file))
        
        self.assertIn("不是有效的JSON", str(context.exception))
    
    def test_dependency_checking(self):
        """测试依赖检查"""
        dependencies = [
            {"module": "json", "version": ""},
            {"module": "os", "version": ""}
        ]
        
        results = self.validator.check_dependencies(dependencies)
        
        # json和os模块应该都存在
        self.assertEqual(len(results), 2)
        
        # 检查是否都满足
        for ok, msg in results:
            self.assertTrue(ok, f"依赖检查失败: {msg}")
    
    def test_entry_point_validation(self):
        """测试入口类验证"""
        # 创建一个简单的测试模块
        test_module_dir = Path(self.temp_dir) / "test_module"
        test_module_dir.mkdir()
        
        # 创建 __init__.py
        (test_module_dir / "__init__.py").write_text("")
        
        # 创建插件类
        plugin_code = '''# -*- coding: utf-8 -*-
class TestPlugin:
    """测试插件类"""
    pass
'''
        (test_module_dir / "test_plugin.py").write_text(plugin_code, encoding='utf-8')
        
        descriptor_data = self.valid_descriptor.copy()
        descriptor_data["entry_point"] = "test_plugin.TestPlugin"
        
        plugin_class = self.validator.validate_entry_point(
            descriptor_data,
            str(test_module_dir)
        )
        
        self.assertIsNotNone(plugin_class)
        self.assertEqual(plugin_class.__name__, "TestPlugin")
    
    def test_invalid_entry_point(self):
        """测试无效的入口类"""
        descriptor_data = self.valid_descriptor.copy()
        descriptor_data["entry_point"] = "nonexistent_module.NonexistentClass"
        
        with self.assertRaises(DescriptorValidationError) as context:
            self.validator.validate_entry_point(descriptor_data)
        
        self.assertIn("无法导入入口类", str(context.exception))


if __name__ == "__main__":
    unittest.main()