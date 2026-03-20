#!/usr/bin/env python3
"""
验证历史插件加载问题
"""

import sys
import os
import json

# 添加项目根目录到路径
sys.path.insert(0, os.path.abspath('.'))

from src.plugin_framework.plugin_registry import PluginRegistry

def test_history_plugin_load():
    """测试历史插件加载"""
    print("=== 测试历史插件加载 ===")
    
    # 创建插件注册中心
    registry = PluginRegistry(plugins_base_dir="src/学科插件")
    
    # 扫描插件
    print("扫描插件目录...")
    registered_ids = registry.scan_plugins()
    print(f"已注册插件ID: {registered_ids}")
    
    # 列出所有插件
    print("\n所有插件信息:")
    plugins = registry.list_plugins()
    for plugin_info in plugins:
        print(f"  - {plugin_info['plugin_id']}: {plugin_info['subject_name']} v{plugin_info['version']} (加载: {plugin_info['is_loaded']}, 活跃: {plugin_info['is_active']})")
    
    # 获取历史插件实例
    print("\n尝试获取历史插件实例...")
    history_plugin = registry.get_plugin("历史", "三年级")
    if history_plugin is None:
        print("❌ 历史插件获取失败，返回None")
        return False
    
    print(f"✅ 历史插件获取成功: {type(history_plugin)}")
    
    # 测试核心方法
    print("\n测试核心方法:")
    
    # 1. get_timeline 方法
    if hasattr(history_plugin, 'get_timeline'):
        print("✅ get_timeline 方法存在")
    else:
        print("❌ get_timeline 方法缺失")
        return False
    
    # 2. get_knowledge_graph 方法
    if hasattr(history_plugin, 'get_knowledge_graph'):
        print("✅ get_knowledge_graph 方法存在")
        
        # 调用方法
        try:
            result = history_plugin.get_knowledge_graph("三年级")
            print(f"✅ get_knowledge_graph 调用成功，返回 {len(result.get('nodes', []))} 个节点")
        except Exception as e:
            print(f"❌ get_knowledge_graph 调用失败: {e}")
            return False
    else:
        print("❌ get_knowledge_graph 方法缺失")
        return False
    
    # 3. get_subject_name 方法
    if hasattr(history_plugin, 'get_subject_name'):
        print("✅ get_subject_name 方法存在")
    else:
        print("❌ get_subject_name 方法缺失")
        return False
    
    # 4. get_supported_grades 方法
    if hasattr(history_plugin, 'get_supported_grades'):
        print("✅ get_supported_grades 方法存在")
    else:
        print("❌ get_supported_grades 方法缺失")
        return False
    
    return True

if __name__ == "__main__":
    success = test_history_plugin_load()
    sys.exit(0 if success else 1)