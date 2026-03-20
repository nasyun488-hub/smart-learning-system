#!/usr/bin/env python3
"""
测试插件加载
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.plugin_framework.plugin_registry import PluginRegistry

def test_plugin_registry():
    """测试插件注册中心"""
    print("初始化PluginRegistry...")
    registry = PluginRegistry()
    
    print("\n扫描插件...")
    plugin_ids = registry.scan_plugins()
    print(f"扫描到的插件ID: {plugin_ids}")
    print(f"插件数量: {len(plugin_ids)}")
    
    print("\n列出插件信息...")
    plugins_info = registry.list_plugins()
    for info in plugins_info:
        print(f"  - {info.get('plugin_id', 'unknown')}: {info.get('status', 'unknown')}")
    
    print("\n测试获取历史插件...")
    history_plugin = registry.get_plugin("历史", "五年级")
    if history_plugin:
        print(f"成功获取历史插件: {type(history_plugin).__name__}")
        
        # 测试方法调用
        print("测试get_knowledge_graph...")
        try:
            kg = history_plugin.get_knowledge_graph("五年级")
            print(f"  成功调用，返回类型: {type(kg).__name__}")
            if isinstance(kg, dict) and 'nodes' in kg:
                print(f"  节点数量: {len(kg.get('nodes', []))}")
            else:
                print("  返回数据结构不符合预期")
        except Exception as e:
            print(f"  调用失败: {e}")
    else:
        print("获取历史插件失败")
    
    print("\n测试获取数学插件...")
    math_plugin = registry.get_plugin("数学", "五年级")
    if math_plugin:
        print(f"成功获取数学插件: {type(math_plugin).__name__}")
    else:
        print("获取数学插件失败")
    
    print("\n测试获取英语插件...")
    english_plugin = registry.get_plugin("英语", "五年级")
    if english_plugin:
        print(f"成功获取英语插件: {type(english_plugin).__name__}")
    else:
        print("获取英语插件失败")

if __name__ == "__main__":
    test_plugin_registry()