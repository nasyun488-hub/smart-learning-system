"""
插件框架 - 配置管理器
管理插件级别的配置，支持配置持久化和热重载
"""

import json
import os
import threading
from typing import Dict, Optional, Any, List
from pathlib import Path
import time


class PluginConfigManager:
    """插件配置管理器"""
    
    def __init__(self, config_base_dir: str = "data/plugin_configs"):
        """
        初始化配置管理器
        
        Args:
            config_base_dir: 配置存储基础目录
        """
        self.config_base_dir = Path(config_base_dir)
        self.config_base_dir.mkdir(parents=True, exist_ok=True)
        
        # 插件配置缓存 {plugin_id: config_data}
        self._config_cache = {}
        
        # 文件监视相关
        self._watchers = {}
        self._watch_lock = threading.Lock()
        
    def get_config_path(self, plugin_id: str) -> Path:
        """
        获取插件配置文件的完整路径
        
        Args:
            plugin_id: 插件ID
            
        Returns:
            配置文件路径
        """
        safe_name = plugin_id.replace("/", "_").replace("\\", "_")
        return self.config_base_dir / f"{safe_name}.json"
    
    def load_config(self, plugin_id: str, default_config: Optional[Dict] = None) -> Dict:
        """
        加载插件配置
        
        Args:
            plugin_id: 插件ID
            default_config: 默认配置（如果文件不存在）
            
        Returns:
            配置数据
        """
        config_path = self.get_config_path(plugin_id)
        
        # 检查缓存
        if plugin_id in self._config_cache:
            return self._config_cache[plugin_id].copy()
        
        # 如果配置文件存在，加载
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                # 文件损坏，使用默认配置
                config_data = default_config or {}
                self._save_config(plugin_id, config_data)
        else:
            # 文件不存在，使用默认配置并保存
            config_data = default_config or {}
            self._save_config(plugin_id, config_data)
        
        # 更新缓存
        self._config_cache[plugin_id] = config_data.copy()
        
        # 启动文件监视（可选）
        self._start_watching(plugin_id, config_path)
        
        return config_data.copy()
    
    def save_config(self, plugin_id: str, config_data: Dict) -> bool:
        """
        保存插件配置
        
        Args:
            plugin_id: 插件ID
            config_data: 配置数据
            
        Returns:
            是否保存成功
        """
        try:
            # 验证配置数据
            if not isinstance(config_data, dict):
                raise ValueError("配置数据必须是字典")
            
            # 保存到文件
            self._save_config(plugin_id, config_data)
            
            # 更新缓存
            self._config_cache[plugin_id] = config_data.copy()
            
            return True
            
        except Exception as e:
            print(f"保存插件{plugin_id}配置失败: {e}")
            return False
    
    def _save_config(self, plugin_id: str, config_data: Dict):
        """内部保存配置到文件"""
        config_path = self.get_config_path(plugin_id)
        
        # 确保目录存在
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 写入文件
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config_data, f, indent=2, ensure_ascii=False)
    
    def update_config(self, plugin_id: str, updates: Dict) -> bool:
        """
        更新插件配置（部分更新）
        
        Args:
            plugin_id: 插件ID
            updates: 要更新的配置项
            
        Returns:
            是否更新成功
        """
        # 加载当前配置
        current_config = self.load_config(plugin_id, {})
        
        # 应用更新
        current_config.update(updates)
        
        # 保存
        return self.save_config(plugin_id, current_config)
    
    def delete_config(self, plugin_id: str) -> bool:
        """
        删除插件配置
        
        Args:
            plugin_id: 插件ID
            
        Returns:
            是否删除成功
        """
        config_path = self.get_config_path(plugin_id)
        
        # 从缓存中移除
        if plugin_id in self._config_cache:
            del self._config_cache[plugin_id]
        
        # 停止文件监视
        self._stop_watching(plugin_id)
        
        # 删除文件
        if config_path.exists():
            try:
                os.remove(config_path)
                return True
            except Exception as e:
                print(f"删除插件{plugin_id}配置失败: {e}")
                return False
        
        return True
    
    def validate_config(self, plugin_id: str, config_data: Dict, 
                       config_schema: Optional[Dict] = None) -> List[str]:
        """
        验证配置数据是否符合schema
        
        Args:
            plugin_id: 插件ID
            config_data: 配置数据
            config_schema: JSON Schema（可选）
            
        Returns:
            错误消息列表，空列表表示验证通过
        """
        errors = []
        
        # 如果没有提供schema，只进行基本验证
        if not config_schema:
            if not isinstance(config_data, dict):
                errors.append("配置数据必须是字典")
            return errors
        
        # 使用jsonschema验证
        try:
            import jsonschema
            validator = jsonschema.Draft7Validator(config_schema)
            validation_errors = list(validator.iter_errors(config_data))
            
            for error in validation_errors:
                errors.append(f"{error.message} (路径: {error.json_path})")
                
        except ImportError:
            # jsonschema不可用，进行基本验证
            # warnings.append("警告: jsonschema不可用，跳过Schema验证")
            pass  # Not an error, just a warning
        except Exception as e:
            errors.append(f"Schema验证过程出错: {e}")
        
        return errors
    
    def get_all_configs(self) -> Dict[str, Dict]:
        """
        获取所有插件的配置
        
        Returns:
            插件ID到配置的映射
        """
        all_configs = {}
        
        # 扫描配置目录
        for config_file in self.config_base_dir.glob("*.json"):
            plugin_id = config_file.stem.replace("_", "/")  # 简单还原
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                all_configs[plugin_id] = config_data
            except Exception:
                continue
        
        return all_configs
    
    def _start_watching(self, plugin_id: str, config_path: Path):
        """启动文件监视（简化实现）"""
        # 实际实现应使用watchdog等库
        # 这里只是示例框架
        with self._watch_lock:
            if plugin_id not in self._watchers:
                # 记录文件修改时间
                mtime = config_path.stat().st_mtime if config_path.exists() else 0
                self._watchers[plugin_id] = {
                    'path': config_path,
                    'mtime': mtime,
                    'last_check': time.time()
                }
    
    def _stop_watching(self, plugin_id: str):
        """停止文件监视"""
        with self._watch_lock:
            if plugin_id in self._watchers:
                del self._watchers[plugin_id]
    
    def check_config_updates(self) -> List[str]:
        """
        检查配置是否有更新（外部修改）
        
        Returns:
            有更新的插件ID列表
        """
        updated_plugins = []
        current_time = time.time()
        
        with self._watch_lock:
            for plugin_id, watcher_info in list(self._watchers.items()):
                # 定期检查
                if current_time - watcher_info['last_check'] < 5:  # 5秒检查间隔
                    continue
                
                watcher_info['last_check'] = current_time
                config_path = watcher_info['path']
                
                if config_path.exists():
                    current_mtime = config_path.stat().st_mtime
                    if current_mtime > watcher_info['mtime']:
                        # 文件已修改
                        watcher_info['mtime'] = current_mtime
                        updated_plugins.append(plugin_id)
        
        return updated_plugins
    
    def reload_updated_configs(self) -> Dict[str, Dict]:
        """
        重新加载已更新的配置
        
        Returns:
            已更新的配置映射 {plugin_id: new_config}
        """
        updated_plugins = self.check_config_updates()
        updated_configs = {}
        
        for plugin_id in updated_plugins:
            try:
                config_path = self.get_config_path(plugin_id)
                with open(config_path, 'r', encoding='utf-8') as f:
                    new_config = json.load(f)
                
                # 更新缓存
                self._config_cache[plugin_id] = new_config.copy()
                updated_configs[plugin_id] = new_config.copy()
                
            except Exception as e:
                print(f"重新加载插件{plugin_id}配置失败: {e}")
        
        return updated_configs