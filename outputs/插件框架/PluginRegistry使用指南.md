# PluginRegistry 使用指南

## 1. 快速开始

### 1.1 安装与导入
```python
# 导入插件框架
from src.plugin_framework.plugin_registry import (
    PluginRegistry,
    get_global_registry,
    register_plugin,
    get_plugin
)
```

### 1.2 基本使用
```python
# 方式1：使用全局注册中心
registry = get_global_registry()

# 方式2：创建自定义注册中心
registry = PluginRegistry(
    plugins_base_dir="src/plugins",  # 插件目录
    config_base_dir="data/plugin_configs"  # 配置目录
)
```

## 2. 核心功能详解

### 2.1 插件注册

#### 2.1.1 注册单个插件
```python
# 从描述符文件注册
plugin_id = registry.register_plugin(
    "src/plugins/science_plugin/descriptor.json"
)

# 从插件目录注册（自动查找descriptor.json）
plugin_id = registry.register_plugin_from_dir(
    "src/plugins/science_plugin"
)
```

#### 2.1.2 批量扫描注册
```python
# 扫描plugins_base_dir目录下的所有插件
registered_ids = registry.scan_plugins()
print(f"成功注册 {len(registered_ids)} 个插件: {registered_ids}")
```

### 2.2 插件获取与使用

#### 2.2.1 获取插件实例
```python
# 按学科和年级获取
math_plugin = registry.get_plugin("数学", "三年级")

# 带版本要求
math_plugin_v1 = registry.get_plugin("数学", "三年级", "1.0.0")
math_plugin_v1plus = registry.get_plugin("数学", "三年级", ">=1.0.0")
```

#### 2.2.2 使用插件功能
```python
if math_plugin:
    # 获取知识图谱
    knowledge_graph = math_plugin.get_knowledge_graph("三年级")
    
    # 生成练习题
    exercises = math_plugin.generate_exercises(difficulty=0.6, count=5)
    
    # 评估答案
    evaluation = math_plugin.evaluate_answer("学生答案", "标准答案")
    
    print(f"知识图谱节点数: {len(knowledge_graph.get('nodes', []))}")
    print(f"生成练习题数: {len(exercises)}")
    print(f"评估得分: {evaluation.get('score')}")
else:
    print("未找到数学三年级插件")
```

### 2.3 插件管理

#### 2.3.1 插件列表查询
```python
# 列出所有插件
all_plugins = registry.list_plugins()
print(f"系统共有 {len(all_plugins)} 个插件")

# 按学科筛选
math_plugins = registry.list_plugins(subject_name="数学")

# 按学科和年级筛选
grade3_math_plugins = registry.list_plugins(
    subject_name="数学", 
    grade="三年级"
)
```

#### 2.3.2 插件状态管理
```python
# 加载插件（如果已注册但未加载）
success = registry.load_plugin("math_sujiao_v1.0.0")

# 卸载插件（释放资源，保留注册信息）
success = registry.unload_plugin("math_sujiao_v1.0.0")

# 设置插件活跃状态
success = registry.set_plugin_active(
    "math_sujiao_v1.0.0", 
    active=True  # 或 False 使插件不可用
)

# 注销插件（完全移除）
success = registry.unregister_plugin("math_sujiao_v1.0.0")
```

### 2.4 配置管理

#### 2.4.1 读取配置
```python
# 配置管理器可直接使用
config_manager = registry.config_manager

# 获取插件配置
config = config_manager.load_config(
    "math_sujiao_v1.0.0",
    {"default_difficulty": "中等"}  # 默认配置
)
```

#### 2.4.2 更新配置
```python
# 方式1：通过注册中心更新
success = registry.update_plugin_config(
    "math_sujiao_v1.0.0",
    {
        "difficulty_level": "困难",
        "max_questions": 20,
        "adaptive_learning": True
    }
)

# 方式2：直接使用配置管理器
success = config_manager.update_config(
    "math_sujiao_v1.0.0",
    {"new_setting": "value"}
)
```

#### 2.4.3 配置验证
```python
# 定义配置schema
config_schema = {
    "type": "object",
    "properties": {
        "difficulty_level": {
            "type": "string",
            "enum": ["简单", "中等", "困难"]
        },
        "max_questions": {
            "type": "integer",
            "minimum": 1,
            "maximum": 100
        }
    },
    "required": ["difficulty_level"]
}

# 验证配置
config_to_validate = {"difficulty_level": "中等", "max_questions": 10}
errors = config_manager.validate_config(
    "math_sujiao_v1.0.0",
    config_to_validate,
    config_schema
)

if len(errors) == 0:
    print("配置验证通过")
else:
    print(f"配置验证失败: {errors}")
```

## 3. 高级功能

### 3.1 插件信息查询
```python
# 获取插件详细信息
plugin_info = registry.get_plugin_by_id("math_sujiao_v1.0.0")
if plugin_info:
    print(f"插件ID: {plugin_info.plugin_id}")
    print(f"学科: {plugin_info.subject_name}")
    print(f"版本: {plugin_info.version}")
    print(f"支持年级: {plugin_info.supported_grades}")
    print(f"已加载: {plugin_info.is_loaded()}")
    print(f"活跃状态: {plugin_info.is_active()}")
```

### 3.2 系统信息获取
```python
# 获取所有可用学科
subjects = registry.get_available_subjects()
print(f"可用学科: {subjects}")

# 获取所有可用年级
grades = registry.get_available_grades()
print(f"可用年级: {grades}")
```

### 3.3 配置热重载
```python
# 检查是否有配置更新
updated_plugins = config_manager.check_config_updates()
if updated_plugins:
    print(f"以下插件配置有更新: {updated_plugins}")
    
    # 重新加载更新配置
    updated_configs = config_manager.reload_updated_configs()
    for plugin_id, new_config in updated_configs.items():
        print(f"插件 {plugin_id} 配置已更新: {new_config}")
```

### 3.4 上下文管理器
```python
# 使用上下文管理器确保资源清理
with PluginRegistry() as registry:
    # 注册并使用插件
    plugin_id = registry.register_plugin("science_plugin/descriptor.json")
    plugin = registry.get_plugin("科学", "三年级")
    
    # 使用插件...
    
# 上下文退出时自动卸载所有插件
```

## 4. 完整示例

### 4.1 插件开发与注册示例

**插件描述符文件** (`science_plugin/descriptor.json`):
```json
{
  "plugin_id": "science_sujiao_v1.0.0",
  "subject_name": "科学",
  "version": "1.0.0",
  "entry_point": "science_plugin.SciencePlugin",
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
      "experiment_simulation_enabled": {
        "type": "boolean",
        "default": true
      },
      "max_concurrent_experiments": {
        "type": "integer",
        "minimum": 1,
        "maximum": 10,
        "default": 3
      }
    }
  },
  "description": "科学学科插件，支持实验模拟和科学推理",
  "author": "智能伴学团队",
  "license": "Apache-2.0"
}
```

**插件实现** (`science_plugin/science_plugin.py`):
```python
from src.plugin_framework.base_plugin import SubjectPlugin
from typing import Dict, List, Optional

class SciencePlugin(SubjectPlugin):
    def __init__(self, subject_name: str = "科学", version: str = "1.0.0"):
        super().__init__(
            plugin_id="science_sujiao_v1.0.0",
            subject_name=subject_name,
            version=version
        )
        # 初始化资源
        self.knowledge_graph = self._load_resources()
    
    def get_knowledge_graph(self, grade: Optional[str] = None) -> Dict:
        if grade:
            return self.knowledge_graph.get(grade, {})
        return self.knowledge_graph
    
    def generate_exercises(self, difficulty: float, count: int = 10) -> List[Dict]:
        return [
            {
                "question_id": f"SCI_Q_{i}",
                "stem": f"科学问题 {i+1}",
                "type": "multiple_choice",
                "difficulty": difficulty
            }
            for i in range(min(count, 10))
        ]
    
    def evaluate_answer(self, student_answer: str, standard_answer: str) -> Dict:
        score = 100 if student_answer == standard_answer else 0
        return {
            "score": score,
            "feedback": "正确" if score == 100 else "请再思考",
            "suggestion": "继续保持" if score == 100 else "建议复习相关知识点"
        }
    
    def _load_resources(self) -> Dict:
        # 实际应加载文件，这里示例
        return {
            "三年级": {"nodes": []},
            "四年级": {"nodes": []}
        }
```

**主程序使用**:
```python
#!/usr/bin/env python3
"""
插件框架使用示例
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.plugin_framework.plugin_registry import PluginRegistry

def main():
    print("智能伴学系统 - 插件框架示例")
    print("=" * 50)
    
    # 1. 创建注册中心
    registry = PluginRegistry(
        plugins_base_dir="src/plugins",
        config_base_dir="data/plugin_configs"
    )
    
    # 2. 扫描并注册插件
    print("扫描插件目录...")
    registered = registry.scan_plugins()
    print(f"注册了 {len(registered)} 个插件")
    
    # 3. 列出所有插件
    print("\n所有可用插件:")
    plugins = registry.list_plugins()
    for i, plugin_info in enumerate(plugins, 1):
        print(f"{i}. {plugin_info['subject_name']} v{plugin_info['version']}")
        print(f"   支持年级: {', '.join(plugin_info['supported_grades'])}")
        print(f"   状态: {'已加载' if plugin_info['is_loaded'] else '未加载'}")
    
    # 4. 获取插件并使用
    print("\n使用科学插件:")
    science_plugin = registry.get_plugin("科学", "三年级")
    
    if science_plugin:
        # 配置插件
        science_plugin.configure({
            "experiment_simulation_enabled": True,
            "max_concurrent_experiments": 5
        })
        
        # 获取知识图谱
        kg = science_plugin.get_knowledge_graph("三年级")
        print(f"知识图谱: {kg}")
        
        # 生成练习题
        exercises = science_plugin.generate_exercises(0.6, 3)
        print(f"生成 {len(exercises)} 道练习题")
        
        # 评估答案
        evaluation = science_plugin.evaluate_answer(
            "水在0°C结冰",
            "水在0°C结冰"
        )
        print(f"评估结果: 得分{evaluation['score']}, 反馈: {evaluation['feedback']}")
    else:
        print("未找到科学插件")
    
    # 5. 清理资源
    print("\n清理资源...")
    registry.cleanup()
    
    print("\n示例完成！")

if __name__ == "__main__":
    main()
```

## 5. 最佳实践

### 5.1 插件开发建议
1. **遵循接口规范**：确保插件实现所有必需方法
2. **资源懒加载**：大型资源在首次使用时加载
3. **异常处理**：在插件方法中妥善处理异常
4. **配置验证**：利用config_schema确保配置正确性
5. **日志记录**：使用logging模块记录关键操作

### 5.2 系统集成建议
1. **延迟加载**：在需要时再加载插件
2. **状态监控**：定期检查插件状态
3. **配置备份**：重要配置定期备份
4. **性能监控**：监控插件性能指标
5. **版本控制**：记录插件版本变化

### 5.3 故障排查
1. **插件加载失败**：
   - 检查描述符文件格式
   - 验证依赖是否满足
   - 检查入口类路径
   
2. **配置读写失败**：
   - 检查文件权限
   - 验证JSON格式
   - 检查磁盘空间
   
3. **插件功能异常**：
   - 查看插件日志
   - 检查资源配置
   - 验证输入数据格式

## 6. 常见问题解答

### Q1: 插件注册失败，提示"缺少必需字段"
**A**: 确保描述符文件包含所有必需字段：`plugin_id`, `subject_name`, `version`, `entry_point`, `supported_grades`。

### Q2: 如何更新插件配置？
**A**: 使用 `registry.update_plugin_config(plugin_id, new_config)` 或直接调用 `config_manager.update_config()`。

### Q3: 插件热重载如何工作？
**A**: 系统定期检查配置文件修改时间，检测到更新后自动重新加载配置并通知相关插件。

### Q4: 如何处理插件依赖冲突？
**A**: 注册时会检查依赖，如果有冲突会发出警告。建议在设计时避免版本冲突。

### Q5: 如何获取插件使用统计？
**A**: 可以通过监控插件加载、卸载日志，或扩展PluginInfo类添加使用统计功能。

## 7. 技术支持

- **文档**: 参阅 `outputs/插件框架/插件框架设计文档.md`
- **源码**: `src/plugin_framework/` 目录
- **测试**: 运行 `src/plugin_framework/run_tests.py`
- **问题反馈**: 联系智能伴学系统技术团队

---

**文档版本**: V1.0  
**最后更新**: 2026-02-24  
**适用版本**: 插件框架 v1.0.0