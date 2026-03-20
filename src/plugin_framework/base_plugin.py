"""
插件框架 - 基础插件接口定义
定义所有学科插件必须实现的接口
"""

import abc
from typing import Dict, List, Optional, Any
from datetime import datetime


class SubjectPlugin(abc.ABC):
    """学科插件抽象基类"""
    
    def __init__(self, plugin_id: str, subject_name: str, version: str):
        """
        初始化插件
        
        Args:
            plugin_id: 插件唯一标识符
            subject_name: 学科名称
            version: 插件版本
        """
        self.plugin_id = plugin_id
        self.subject_name = subject_name
        self.version = version
        self.config = {}
        
    @abc.abstractmethod
    def get_knowledge_graph(self, grade: Optional[str] = None) -> Dict:
        """
        获取知识图谱
        
        Args:
            grade: 年级（如"三年级"），可选
            
        Returns:
            知识图谱数据
        """
        pass
    
    @abc.abstractmethod
    def generate_exercises(self, difficulty: float, count: int = 10) -> List[Dict]:
        """
        生成练习题
        
        Args:
            difficulty: 目标难度值（0-1）
            count: 题目数量
            
        Returns:
            练习题列表
        """
        pass
    
    @abc.abstractmethod
    def evaluate_answer(self, student_answer: str, standard_answer: str) -> Dict:
        """
        评估学生答案
        
        Args:
            student_answer: 学生答案
            standard_answer: 标准答案
            
        Returns:
            评估结果，包含得分、反馈等信息
        """
        pass
    
    def get_teaching_resources(self, topic: str) -> List[Dict]:
        """
        获取教学资源（可选实现）
        
        Args:
            topic: 主题名称
            
        Returns:
            教学资源列表
        """
        return []
    
    def configure(self, config: Dict) -> bool:
        """
        配置插件
        
        Args:
            config: 配置字典
            
        Returns:
            是否配置成功
        """
        self.config.update(config)
        return True
    
    def get_plugin_info(self) -> Dict:
        """
        获取插件信息
        
        Returns:
            插件信息字典
        """
        return {
            "plugin_id": self.plugin_id,
            "subject_name": self.subject_name,
            "version": self.version,
            "capabilities": self._get_capabilities()
        }
    
    def _get_capabilities(self) -> List[str]:
        """
        获取插件能力列表（子类可重写）
        
        Returns:
            能力描述列表
        """
        return ["基础学科功能"]
    
    def on_load(self) -> bool:
        """
        插件加载时的回调（可选实现）
        
        Returns:
            是否加载成功
        """
        return True
    
    def on_unload(self) -> bool:
        """
        插件卸载时的回调（可选实现）
        
        Returns:
            是否卸载成功
        """
        return True
    
    def on_update(self, old_version: str, new_version: str) -> bool:
        """
        插件更新时的回调（可选实现）
        
        Args:
            old_version: 旧版本
            new_version: 新版本
            
        Returns:
            是否更新成功
        """
        return True