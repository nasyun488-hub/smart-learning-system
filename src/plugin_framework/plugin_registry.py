"""
插件框架 - 插件注册中心
管理插件的注册、发现、获取和生命周期
"""

import json
import logging
import os
import sys
import threading
import traceback
from pathlib import Path
from typing import Dict, List, Optional, Any, Union, Set
from datetime import datetime

from .descriptor_validator import (
    DescriptorValidationError, 
    DependencyError,
    PluginDescriptorValidator
)
from .config_manager import PluginConfigManager
from .base_plugin import SubjectPlugin


logger = logging.getLogger(__name__)


class PluginInfo:
    """插件信息封装类"""
    
    def __init__(self, 
                 plugin_id: str,
                 subject_name: str,
                 version: str,
                 entry_point: str,
                 supported_grades: List[str],
                 descriptor_data: Dict,
                 plugin_dir: Optional[str] = None):
        
        self.plugin_id = plugin_id
        self.subject_name = subject_name
        self.version = version
        self.entry_point = entry_point
        self.supported_grades = supported_grades
        self.descriptor_data = descriptor_data
        self.plugin_dir = plugin_dir
        
        # 动态加载的属性
        self._plugin_class: Optional[type] = None
        self._plugin_instance: Optional[SubjectPlugin] = None
        self._is_loaded = False
        self._is_active = False
        
        # 配置相关
        self.config_schema = descriptor_data.get("config_schema", {})
        self.dependencies = descriptor_data.get("dependencies", [])
        
    def load(self, config_manager: Optional[PluginConfigManager] = None) -> bool:
        """
        加载插件
        
        Args:
            config_manager: 配置管理器
            
        Returns:
            是否加载成功
        """
        if self._is_loaded:
            return True
        
        try:
            # 验证入口类
            validator = PluginDescriptorValidator()
            plugin_class = validator.validate_entry_point(
                self.descriptor_data, 
                self.plugin_dir
            )
            
            self._plugin_class = plugin_class
            
            # 加载配置
            config = {}
            if config_manager:
                config = config_manager.load_config(self.plugin_id, {})
            
            # 创建插件实例
            if hasattr(plugin_class, '__init__'):
                # 尝试使用标准参数构造
                self._plugin_instance = plugin_class(
                    subject_name=self.subject_name,
                    version=self.version
                )
            else:
                # 使用无参构造
                self._plugin_instance = plugin_class()
            
            # 配置插件
            if hasattr(self._plugin_instance, 'configure'):
                self._plugin_instance.configure(config)
            
            # 调用加载回调
            if hasattr(self._plugin_instance, 'on_load'):
                if not self._plugin_instance.on_load():
                    logger.error(f"插件{self.plugin_id}加载回调失败")
                    return False
            
            self._is_loaded = True
            self._is_active = True
            
            logger.info(f"插件{self.plugin_id} v{self.version} 加载成功")
            return True
            
        except Exception as e:
            logger.error(f"加载插件{self.plugin_id}失败: {e}")
            self._is_loaded = False
            self._is_active = False
            return False
    
    def unload(self) -> bool:
        """
        卸载插件
        
        Returns:
            是否卸载成功
        """
        if not self._is_loaded:
            return True
        
        try:
            # 调用卸载回调
            if self._plugin_instance and hasattr(self._plugin_instance, 'on_unload'):
                if not self._plugin_instance.on_unload():
                    logger.warning(f"插件{self.plugin_id}卸载回调失败")
            
            # 清理实例
            self._plugin_instance = None
            self._plugin_class = None
            self._is_loaded = False
            self._is_active = False
            
            logger.info(f"插件{self.plugin_id}已卸载")
            return True
            
        except Exception as e:
            logger.error(f"卸载插件{self.plugin_id}失败: {e}")
            return False
    
    def get_instance(self) -> Optional[SubjectPlugin]:
        """
        获取插件实例
        
        Returns:
            插件实例，如果未加载则返回None
        """
        return self._plugin_instance
    
    def is_loaded(self) -> bool:
        """检查插件是否已加载"""
        return self._is_loaded
    
    def is_active(self) -> bool:
        """检查插件是否活跃"""
        return self._is_active
    
    def set_active(self, active: bool) -> bool:
        """
        设置插件活跃状态
        
        Args:
            active: 是否活跃
            
        Returns:
            是否设置成功
        """
        if not self._is_loaded:
            return False
        
        if active == self._is_active:
            return True
        
        self._is_active = active
        logger.info(f"插件{self.plugin_id}状态设置为{'活跃' if active else '非活跃'}")
        return True
    
    def update_config(self, config: Dict, 
                     config_manager: Optional[PluginConfigManager] = None) -> bool:
        """
        更新插件配置
        
        Args:
            config: 新配置
            config_manager: 配置管理器
            
        Returns:
            是否更新成功
        """
        try:
            # 验证配置
            if config_manager:
                errors = config_manager.validate_config(
                    self.plugin_id, config, self.config_schema
                )
                if errors:
                    logger.error(f"插件{self.plugin_id}配置验证失败: {errors}")
                    return False
            
            # 保存配置
            if config_manager:
                if not config_manager.save_config(self.plugin_id, config):
                    return False
            
            # 更新插件实例配置
            if self._plugin_instance and hasattr(self._plugin_instance, 'configure'):
                return self._plugin_instance.configure(config)
            
            return True
            
        except Exception as e:
            logger.error(f"更新插件{self.plugin_id}配置失败: {e}")
            return False
    
    def get_info(self) -> Dict:
        """获取插件信息"""
        # 计算插件状态
        status = "unknown"
        if self._is_loaded and self._is_active:
            status = "ready"
        elif self._is_loaded and not self._is_active:
            status = "loaded"
        elif not self._is_loaded:
            status = "registered"
        
        return {
            "plugin_id": self.plugin_id,
            "subject_name": self.subject_name,
            "version": self.version,
            "supported_grades": self.supported_grades,
            "status": status,
            "is_loaded": self._is_loaded,
            "is_active": self._is_active,
            "dependencies": self.dependencies,
            "description": self.descriptor_data.get("description", ""),
            "author": self.descriptor_data.get("author", ""),
            "license": self.descriptor_data.get("license", "")
        }


class PluginRegistry:
    """插件注册中心"""
    
    def __init__(self, 
                 plugins_base_dir: str = "src/学科插件",
                 config_base_dir: str = "data/plugin_configs",
                 auto_scan: bool = True):
        """
        初始化插件注册中心
        
        Args:
            plugins_base_dir: 插件存储基础目录
            config_base_dir: 配置存储基础目录
            auto_scan: 是否自动扫描插件目录，默认为True
        """
        self.plugins_base_dir = Path(plugins_base_dir)
        self.plugins_base_dir.mkdir(parents=True, exist_ok=True)
        
        # 初始化管理器
        self.validator = PluginDescriptorValidator()
        self.config_manager = PluginConfigManager(config_base_dir)
        
        # 插件注册表 {plugin_id: PluginInfo}
        self._plugins: Dict[str, PluginInfo] = {}
        
        # 按学科索引 {subject_name: List[plugin_id]}
        self._subject_index: Dict[str, List[str]] = {}
        
        # 按年级索引 {grade: List[plugin_id]}
        self._grade_index: Dict[str, List[str]] = {}
        
        # 线程安全
        self._lock = threading.RLock()
        
        logger.info(f"插件注册中心初始化完成，插件目录: {self.plugins_base_dir}, auto_scan={auto_scan}")
        
        # 自动扫描插件
        if auto_scan:
            try:
                plugin_ids = self.scan_plugins()
                logger.info(f"自动扫描完成，注册了{len(plugin_ids)}个插件: {plugin_ids}")
            except Exception as e:
                logger.error(f"自动扫描插件失败: {e}")
    
    def register_plugin(self, descriptor_path: str) -> str:
        """
        注册新插件
        
        Args:
            descriptor_path: 插件描述符文件路径
            
        Returns:
            插件注册ID
            
        Raises:
            DescriptorValidationError: 描述符验证失败
            ValueError: 插件ID已存在
        """
        descriptor_path = Path(descriptor_path)
        
        with self._lock:
            # 验证描述符
            try:
                descriptor_data = self.validator.validate_descriptor_file(
                    str(descriptor_path)
                )
            except DescriptorValidationError as e:
                logger.error(f"描述符验证失败: {e}")
                raise
            
            plugin_id = descriptor_data["plugin_id"]
            
            # 检查插件ID是否已存在
            if plugin_id in self._plugins:
                raise ValueError(f"插件ID {plugin_id} 已注册")
            
            # 检查依赖
            dependencies = descriptor_data.get("dependencies", [])
            if dependencies:
                dep_results = self.validator.check_dependencies(dependencies)
                unmet_deps = [msg for ok, msg in dep_results if not ok]
                if unmet_deps:
                    logger.warning(f"插件{plugin_id}有未满足的依赖: {unmet_deps}")
                    # 可根据策略决定是否继续注册
            
            # 创建插件信息
            plugin_dir = str(descriptor_path.parent)
            plugin_info = PluginInfo(
                plugin_id=plugin_id,
                subject_name=descriptor_data["subject_name"],
                version=descriptor_data["version"],
                entry_point=descriptor_data["entry_point"],
                supported_grades=descriptor_data["supported_grades"],
                descriptor_data=descriptor_data,
                plugin_dir=plugin_dir
            )
            
            # 注册插件
            self._plugins[plugin_id] = plugin_info
            
            # 更新索引
            self._update_indexes(plugin_id, plugin_info)
            
            logger.info(f"插件 {plugin_id} v{descriptor_data['version']} 注册成功")
            return plugin_id
    
    def register_plugin_from_dir(self, plugin_dir: str) -> str:
        """
        从插件目录注册插件
        
        Args:
            plugin_dir: 插件目录路径
            
        Returns:
            插件注册ID
        """
        plugin_dir = Path(plugin_dir)
        descriptor_path = plugin_dir / "descriptor.json"
        
        if not descriptor_path.exists():
            raise FileNotFoundError(f"在目录 {plugin_dir} 中未找到 descriptor.json")
        
        return self.register_plugin(str(descriptor_path))
    
    def unregister_plugin(self, plugin_id: str) -> bool:
        """
        卸载并注销插件
        
        Args:
            plugin_id: 插件ID
            
        Returns:
            是否注销成功
        """
        with self._lock:
            if plugin_id not in self._plugins:
                logger.warning(f"尝试注销未注册的插件: {plugin_id}")
                return False
            
            plugin_info = self._plugins[plugin_id]
            
            # 卸载插件
            plugin_info.unload()
            
            # 清理配置
            self.config_manager.delete_config(plugin_id)
            
            # 从索引中移除
            self._remove_from_indexes(plugin_id, plugin_info)
            
            # 从注册表中移除
            del self._plugins[plugin_id]
            
            logger.info(f"插件 {plugin_id} 已注销")
            return True
    
    def get_plugin(self, 
                  subject_name: str, 
                  grade: Optional[str] = None,
                  version: Optional[str] = None) -> Optional[SubjectPlugin]:
        """
        根据学科和年级获取插件实例
        
        Args:
            subject_name: 学科名称
            grade: 年级（可选）
            version: 版本要求（可选，如"1.0.0"或">=1.0.0"）
            
        Returns:
            插件实例，如果找不到则返回None
        """
        with self._lock:
            # 查找匹配的插件
            candidate_ids = []
            
            for pid, plugin_info in self._plugins.items():
                if plugin_info.subject_name != subject_name:
                    continue
                
                # 检查年级
                if grade and grade not in plugin_info.supported_grades:
                    continue
                
                # 检查版本
                if version:
                    # 简化版本检查
                    if not self._check_version_compatibility(plugin_info.version, version):
                        continue
                
                candidate_ids.append(pid)
            
            if not candidate_ids:
                logger.warning(f"未找到匹配的插件: 学科={subject_name}, 年级={grade}")
                return None
            
            # 选择优先级：1) 已加载 2) 最新版本
            selected_id = None
            selected_plugin = None
            
            for pid in candidate_ids:
                plugin_info = self._plugins[pid]
                
                if plugin_info.is_loaded() and plugin_info.is_active():
                    # 优先使用已加载的活跃插件
                    selected_id = pid
                    selected_plugin = plugin_info
                    break
            
            if not selected_id:
                # 选择版本最新的插件
                latest_version = None
                for pid in candidate_ids:
                    plugin_info = self._plugins[pid]
                    if latest_version is None or plugin_info.version > latest_version:
                        latest_version = plugin_info.version
                        selected_id = pid
                        selected_plugin = plugin_info
            
            # 确保插件已加载
            if selected_plugin and not selected_plugin.is_loaded():
                if not selected_plugin.load(self.config_manager):
                    logger.error(f"加载插件{selected_id}失败")
                    return None
            
            return selected_plugin.get_instance() if selected_plugin else None
    
    def list_plugins(self, 
                    subject_name: Optional[str] = None,
                    grade: Optional[str] = None) -> List[Dict]:
        """
        列出所有插件或指定学科插件
        
        Args:
            subject_name: 学科名称（可选）
            grade: 年级（可选）
            
        Returns:
            插件信息列表
        """
        with self._lock:
            result = []
            
            for plugin_id, plugin_info in self._plugins.items():
                if subject_name and plugin_info.subject_name != subject_name:
                    continue
                
                if grade and grade not in plugin_info.supported_grades:
                    continue
                
                result.append(plugin_info.get_info())
            
            return result
    
    def load_plugin(self, plugin_id: str) -> bool:
        """
        加载指定插件
        
        Args:
            plugin_id: 插件ID
            
        Returns:
            是否加载成功
        """
        with self._lock:
            if plugin_id not in self._plugins:
                logger.error(f"插件 {plugin_id} 未注册")
                return False
            
            plugin_info = self._plugins[plugin_id]
            return plugin_info.load(self.config_manager)
    
    def unload_plugin(self, plugin_id: str) -> bool:
        """
        卸载指定插件
        
        Args:
            plugin_id: 插件ID
            
        Returns:
            是否卸载成功
        """
        with self._lock:
            if plugin_id not in self._plugins:
                logger.error(f"插件 {plugin_id} 未注册")
                return False
            
            plugin_info = self._plugins[plugin_id]
            return plugin_info.unload()
    
    def set_plugin_active(self, plugin_id: str, active: bool) -> bool:
        """
        设置插件活跃状态
        
        Args:
            plugin_id: 插件ID
            active: 是否活跃
            
        Returns:
            是否设置成功
        """
        with self._lock:
            if plugin_id not in self._plugins:
                logger.error(f"插件 {plugin_id} 未注册")
                return False
            
            plugin_info = self._plugins[plugin_id]
            return plugin_info.set_active(active)
    
    def update_plugin_config(self, plugin_id: str, config: Dict) -> bool:
        """
        更新插件配置
        
        Args:
            plugin_id: 插件ID
            config: 新配置
            
        Returns:
            是否更新成功
        """
        with self._lock:
            if plugin_id not in self._plugins:
                logger.error(f"插件 {plugin_id} 未注册")
                return False
            
            plugin_info = self._plugins[plugin_id]
            return plugin_info.update_config(config, self.config_manager)
    
    def scan_plugins(self) -> List[str]:
        """
        扫描插件目录并自动注册
        
        Returns:
            成功注册的插件ID列表
        """
        logger.debug(f"[插件扫描开始] 插件目录: {self.plugins_base_dir}")
        logger.debug(f"[插件扫描前] 已注册插件: {list(self._plugins.keys())}, 学科索引: {self._subject_index}, 年级索引: {self._grade_index}")
        
        registered = []
        
        if not self.plugins_base_dir.exists():
            logger.warning(f"插件目录不存在: {self.plugins_base_dir}")
            return registered
        
        with self._lock:
            # 扫描子目录
            plugin_dirs = list(self.plugins_base_dir.iterdir())
            logger.debug(f"[插件扫描] 发现{len(plugin_dirs)}个目录/文件")
            
            for plugin_dir in plugin_dirs:
                if not plugin_dir.is_dir():
                    logger.debug(f"[插件扫描] 跳过非目录: {plugin_dir.name}")
                    continue
                
                descriptor_path = plugin_dir / "descriptor.json"
                logger.debug(f"[插件扫描] 检查目录: {plugin_dir.name}, 描述符路径: {descriptor_path}")
                
                if descriptor_path.exists():
                    try:
                        # 读取描述符文件获取插件ID
                        with open(descriptor_path, 'r', encoding='utf-8') as f:
                            descriptor_data = json.load(f)
                        plugin_id = descriptor_data.get("plugin_id")
                        
                        if plugin_id in self._plugins:
                            logger.debug(f"[插件扫描] 插件 {plugin_id} 已注册，跳过重复注册")
                            # 检查插件是否已加载
                            plugin_info = self._plugins.get(plugin_id)
                            if plugin_info and not plugin_info.is_loaded():
                                logger.debug(f"[插件扫描] 加载已注册但未加载的插件 {plugin_id}")
                                plugin_info.load(self.config_manager)
                            continue
                        
                        logger.debug(f"[插件扫描] 尝试注册插件: {plugin_dir.name}")
                        plugin_id = self.register_plugin(str(descriptor_path))
                        registered.append(plugin_id)
                        logger.info(f"自动注册插件: {plugin_id}")
                        logger.debug(f"[插件扫描] 插件 {plugin_id} 注册成功")
                        
                        # 加载插件以使其状态为"ready"
                        plugin_info = self._plugins.get(plugin_id)
                        if plugin_info:
                            if not plugin_info.is_loaded():
                                logger.debug(f"[插件扫描] 加载插件 {plugin_id}")
                                plugin_info.load(self.config_manager)
                            else:
                                logger.debug(f"[插件扫描] 插件 {plugin_id} 已加载")
                        else:
                            logger.warning(f"[插件扫描] 注册后未找到插件信息: {plugin_id}")
                        
                    except Exception as e:
                        logger.error(f"自动注册插件失败 {plugin_dir.name}: {e}")
                        logger.debug(f"[插件扫描] 插件注册失败详情: {traceback.format_exc()}")
                else:
                    logger.debug(f"[插件扫描] 描述符文件不存在: {descriptor_path}")
            
            logger.debug(f"[插件扫描结束] 成功注册插件数量: {len(registered)}")
            logger.debug(f"[插件扫描后] 已注册插件: {list(self._plugins.keys())}, 学科索引: {self._subject_index}, 年级索引: {self._grade_index}")
            return registered
    
    def get_plugin_by_id(self, plugin_id: str) -> Optional[PluginInfo]:
        """根据ID获取插件信息"""
        with self._lock:
            return self._plugins.get(plugin_id)
    
    def get_available_subjects(self) -> List[str]:
        """获取所有可用的学科"""
        with self._lock:
            return list(self._subject_index.keys())
    
    def get_available_grades(self) -> List[str]:
        """获取所有可用的年级"""
        with self._lock:
            return list(self._grade_index.keys())
    
    def reload_configs(self) -> Dict[str, Dict]:
        """
        重新加载已更新的配置
        
        Returns:
            已更新的配置映射 {plugin_id: new_config}
        """
        return self.config_manager.reload_updated_configs()
    
    def _update_indexes(self, plugin_id: str, plugin_info: PluginInfo):
        """更新索引"""
        logger.debug(f"[索引更新开始] 插件ID: {plugin_id}, 学科: {plugin_info.subject_name}, 支持年级: {plugin_info.supported_grades}")
        logger.debug(f"[索引更新前] 学科索引: {self._subject_index}, 年级索引: {self._grade_index}")
        
        # 学科索引
        subject = plugin_info.subject_name
        if subject not in self._subject_index:
            logger.debug(f"[学科索引] 新增学科: {subject}")
            self._subject_index[subject] = []
        if plugin_id not in self._subject_index[subject]:
            logger.debug(f"[学科索引] 添加插件 {plugin_id} 到学科 {subject}")
            self._subject_index[subject].append(plugin_id)
        else:
            logger.debug(f"[学科索引] 插件 {plugin_id} 已存在于学科 {subject} 中")
        
        # 年级索引
        for grade in plugin_info.supported_grades:
            if grade not in self._grade_index:
                logger.debug(f"[年级索引] 新增年级: {grade}")
                self._grade_index[grade] = []
            if plugin_id not in self._grade_index[grade]:
                logger.debug(f"[年级索引] 添加插件 {plugin_id} 到年级 {grade}")
                self._grade_index[grade].append(plugin_id)
            else:
                logger.debug(f"[年级索引] 插件 {plugin_id} 已存在于年级 {grade} 中")
        
        logger.debug(f"[索引更新后] 学科索引: {self._subject_index}, 年级索引: {self._grade_index}")
        logger.debug(f"[索引更新结束] 插件ID: {plugin_id}")
    
    def _remove_from_indexes(self, plugin_id: str, plugin_info: PluginInfo):
        """从索引中移除"""
        # 学科索引
        subject = plugin_info.subject_name
        if subject in self._subject_index:
            if plugin_id in self._subject_index[subject]:
                self._subject_index[subject].remove(plugin_id)
            if not self._subject_index[subject]:
                del self._subject_index[subject]
        
        # 年级索引
        for grade in plugin_info.supported_grades:
            if grade in self._grade_index:
                if plugin_id in self._grade_index[grade]:
                    self._grade_index[grade].remove(plugin_id)
                if not self._grade_index[grade]:
                    del self._grade_index[grade]
    
    def _check_version_compatibility(self, installed: str, required: str) -> bool:
        """检查版本兼容性（简化实现）"""
        # 简化处理：如果版本完全匹配或required为空，则认为兼容
        if not required:
            return True
        
        # 处理">="等操作符
        if required.startswith(">="):
            required_version = required[2:].strip()
            # 简单字符串比较
            return installed >= required_version
        elif required.startswith("<="):
            required_version = required[2:].strip()
            return installed <= required_version
        elif required.startswith(">"):
            required_version = required[1:].strip()
            return installed > required_version
        elif required.startswith("<"):
            required_version = required[1:].strip()
            return installed < required_version
        elif required.startswith("=="):
            required_version = required[2:].strip()
            return installed == required_version
        else:
            # 默认认为版本完全匹配
            return installed == required
    
    def __enter__(self):
        """上下文管理器入口"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口，清理资源"""
        self.cleanup()
    
    def cleanup(self):
        """清理资源，卸载所有插件"""
        with self._lock:
            for plugin_id in list(self._plugins.keys()):
                self.unload_plugin(plugin_id)
            
            logger.info("插件注册中心资源已清理")


# 全局插件注册中心实例
_global_registry: Optional[PluginRegistry] = None


def get_global_registry() -> PluginRegistry:
    """获取全局插件注册中心实例"""
    global _global_registry
    if _global_registry is None:
        _global_registry = PluginRegistry()
    return _global_registry


def register_plugin(descriptor_path: str) -> str:
    """全局注册插件"""
    return get_global_registry().register_plugin(descriptor_path)


def get_plugin(subject_name: str, grade: Optional[str] = None) -> Optional[SubjectPlugin]:
    """全局获取插件"""
    return get_global_registry().get_plugin(subject_name, grade)