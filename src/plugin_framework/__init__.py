"""
插件框架包
提供插件注册、管理、配置等核心功能
"""

from .base_plugin import SubjectPlugin
from .descriptor_validator import (
    DescriptorValidationError,
    DependencyError,
    PluginDescriptorValidator
)
from .config_manager import PluginConfigManager
from .plugin_registry import (
    PluginRegistry,
    PluginInfo,
    get_global_registry,
    register_plugin,
    get_plugin
)

__version__ = "1.0.0"
__all__ = [
    "SubjectPlugin",
    "DescriptorValidationError",
    "DependencyError",
    "PluginDescriptorValidator",
    "PluginConfigManager",
    "PluginRegistry",
    "PluginInfo",
    "get_global_registry",
    "register_plugin",
    "get_plugin"
]