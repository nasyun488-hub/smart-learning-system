"""
插件框架 - 基础测试类
"""

import unittest
import tempfile
import json
import os
from pathlib import Path


class PluginFrameworkTestCase(unittest.TestCase):
    """插件框架测试基类"""
    
    def setUp(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp(prefix="plugin_test_")
        
    def tearDown(self):
        """测试后清理"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def create_temp_descriptor(self, data: dict) -> str:
        """
        创建临时描述符文件
        
        Args:
            data: 描述符数据
            
        Returns:
            文件路径
        """
        temp_file = Path(self.temp_dir) / "descriptor.json"
        with open(temp_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        return str(temp_file)
    
    def assertDescriptorError(self, descriptor_data: dict, expected_error: str):
        """
        断言描述符验证会抛出指定错误
        
        Args:
            descriptor_data: 描述符数据
            expected_error: 期望的错误消息（部分）
        """
        from src.plugin_framework.descriptor_validator import (
            PluginDescriptorValidator,
            DescriptorValidationError
        )
        
        validator = PluginDescriptorValidator()
        with self.assertRaises(DescriptorValidationError) as context:
            validator.validate_descriptor_data(descriptor_data)
        
        self.assertIn(expected_error, str(context.exception))