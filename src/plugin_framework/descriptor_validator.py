"""
插件框架 - 描述符验证器
验证插件描述符文件格式，检查依赖，验证入口类
"""

import json
import importlib
import sys
import re
from typing import Dict, List, Tuple, Optional, Any
from pathlib import Path


# 插件描述符JSON Schema（来自设计报告）
PLUGIN_DESCRIPTOR_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "SubjectPluginDescriptor",
    "type": "object",
    "required": [
        "plugin_id",
        "subject_name",
        "version",
        "entry_point",
        "supported_grades"
    ],
    "properties": {
        "plugin_id": {
            "type": "string",
            "pattern": "^[a-z_]+_[a-z0-9]+_v[0-9]+(?:\\\\.[0-9]+)*$",
            "description": "唯一插件标识符，格式：学科_版本标识_v版本号"
        },
        "subject_name": {
            "type": "string",
            "enum": ["语文", "数学", "英语", "科学", "历史", "地理", "音乐", "美术"],
            "description": "学科名称"
        },
        "version": {
            "type": "string",
            "pattern": "^[0-9]+\\\\.[0-9]+\\\\.[0-9]+$",
            "description": "语义化版本号"
        },
        "entry_point": {
            "type": "string",
            "description": "插件主类导入路径，如：plugins.science.SciencePlugin"
        },
        "supported_grades": {
            "type": "array",
            "items": {
                "type": "string",
                "enum": ["一年级", "二年级", "三年级", "四年级", "五年级", "六年级"]
            },
            "minItems": 1,
            "description": "支持的年级列表"
        },
        "dependencies": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "module": {
                        "type": "string",
                        "description": "依赖模块名"
                    },
                    "version": {
                        "type": "string",
                        "description": "版本要求"
                    }
                }
            },
            "description": "插件依赖的其他模块"
        },
        "config_schema": {
            "type": "object",
            "description": "插件配置的JSON Schema"
        },
        "description": {
            "type": "string",
            "description": "插件功能描述"
        },
        "author": {
            "type": "string",
            "description": "作者信息"
        },
        "license": {
            "type": "string",
            "description": "许可证类型"
        }
    }
}


class DescriptorValidationError(Exception):
    """描述符验证错误"""
    pass


class DependencyError(Exception):
    """依赖检查错误"""
    pass


class PluginDescriptorValidator:
    """插件描述符验证器"""
    
    def __init__(self, schema: Optional[Dict] = None):
        self.schema = schema or PLUGIN_DESCRIPTOR_SCHEMA
        self._schema_validator = None
    
    def validate_descriptor_data(self, descriptor_data: Dict) -> Dict:
        """验证描述符数据"""
        # 检查必需字段
        required_fields = ["plugin_id", "subject_name", "version", 
                          "entry_point", "supported_grades"]
        for field in required_fields:
            if field not in descriptor_data:
                raise DescriptorValidationError(f"缺少必需字段: {field}")
        
        # 验证插件ID格式
        self._validate_plugin_id(descriptor_data.get("plugin_id"))
        
        # 验证版本号格式
        self._validate_version(descriptor_data.get("version"))
        
        # 验证学科名称
        valid_subjects = ["语文", "数学", "英语", "科学", "历史", "地理", "音乐", "美术"]
        subject_name = descriptor_data.get("subject_name")
        if subject_name not in valid_subjects:
            raise DescriptorValidationError(f"无效的学科名称: {subject_name}")
        
        # 验证年级列表
        supported_grades = descriptor_data.get("supported_grades", [])
        valid_grades = ["一年级", "二年级", "三年级", "四年级", "五年级", "六年级"]
        # 验证年级列表不能为空
        if not supported_grades:
            raise DescriptorValidationError("supported_grades不能为空")

        for grade in supported_grades:
            if grade not in valid_grades:
                raise DescriptorValidationError(f"无效的年级: {grade}")
        
        return descriptor_data
    
    def validate_descriptor_file(self, descriptor_path: str) -> Dict:
        """验证描述符文件"""
        path = Path(descriptor_path)
        if not path.exists():
            raise DescriptorValidationError(f"描述符文件不存在: {descriptor_path}")
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                descriptor_data = json.load(f)
        except json.JSONDecodeError as e:
            raise DescriptorValidationError(f"不是有效的JSON: {e}")
        
        return self.validate_descriptor_data(descriptor_data)
    
    def _validate_plugin_id(self, plugin_id: str):
        """验证插件ID格式"""
        pattern = r"^[a-z_]+_[a-z0-9]+_v[0-9]+(?:\.[0-9]+)*$"
        if not re.match(pattern, plugin_id):
            raise DescriptorValidationError(
                f"插件ID格式错误: {plugin_id}，应匹配模式: {pattern}"
            )
    
    def _validate_version(self, version: str):
        """验证版本号格式"""
        pattern = r"^[0-9]+\.[0-9]+\.[0-9]+$"
        if not re.match(pattern, version):
            raise DescriptorValidationError(
                f"版本号格式错误: {version}，应匹配语义化版本号格式: X.Y.Z"
            )
    
    def check_dependencies(self, dependencies: List[Dict]) -> List[Tuple[bool, str]]:
        """检查依赖是否满足"""
        results = []
        for dep in dependencies:
            module_name = dep.get("module")
            version_req = dep.get("version", "")
            
            try:
                module = importlib.import_module(module_name)
                ok = True
                msg = f"模块{module_name}存在"
            except ImportError:
                ok = False
                msg = f"模块{module_name}不存在"
            
            results.append((ok, msg))
        
        return results
    
    def validate_entry_point(self, descriptor_data: Dict, plugin_dir: Optional[str] = None) -> type:
        """验证入口类"""
        entry_point = descriptor_data.get("entry_point")
        if not entry_point:
            raise DescriptorValidationError("entry_point字段为空")
        
        try:
            module_name, class_name = entry_point.rsplit(".", 1)
        except ValueError:
            raise DescriptorValidationError(f"无效的entry_point格式: {entry_point}")
        
        # 如果提供了插件目录，添加到系统路径
        if plugin_dir:
            sys.path.insert(0, plugin_dir)
        
        try:
            module = importlib.import_module(module_name)
            plugin_class = getattr(module, class_name)
            return plugin_class
        except (ImportError, AttributeError) as e:
            raise DescriptorValidationError(f"无法导入入口类{entry_point}: {e}")
        finally:
            if plugin_dir and plugin_dir in sys.path:
                sys.path.remove(plugin_dir)
