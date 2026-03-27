# 智能学习系统 (Smart Learning System)

![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-orange.svg)

一个面向K12教育的智能学习平台，采用插件化架构，支持多学科协同和自适应学习。

## 功能特点

### 核心功能

| 功能 | 说明 | 状态 |
|------|------|------|
| 插件框架 | 统一管理学科插件，热插拔支持 | ✅ |
| 学科插件 | 数学、英语、历史、科学、语文 | ✅ |
| 知识图谱 | 可视化知识结构，学习进度追踪 | ✅ |
| 练习题生成 | 自适应难度调整，个性化推荐 | ✅ |
| 答案评估 | 实时评分，薄弱点诊断 | ✅ |

### AI功能

| 功能 | 说明 | 状态 |
|------|------|------|
| 英语IRT Agent | 基于项目反应理论的自适应学习 | ✅ |
| 多模态分析 | 语音、视觉、文本融合分析 | 🟡 |
| 错题诊断 | OCR识别+变式题生成 | 🟡 |
| 语文理解 | NLP文本理解与情感分析 | 🟡 |

## 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                     智能学习系统                              │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────────┐  │
│  │              插件注册中心 (PluginRegistry)             │  │
│  │         统一管理所有学科插件的注册、加载、生命周期       │  │
│  └──────────────────────────────────────────────────────┘  │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────┐ │
│  │  数学   │ │  英语   │ │  历史   │ │  科学   │ │ 语文 │ │
│  └─────────┘ └─────────┘ └─────────┘ └─────────┘ └─────┘ │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────────┐   │
│  │ 英语IRT Agent│ │多模态分析引擎│ │  数学错题诊断引擎 │   │
│  └──────────────┘ └──────────────┘ └──────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## 快速开始

### 环境要求

- Python 3.7+
- Windows / Linux / macOS

### 安装依赖

```bash
pip install requests pandas openpyxl

# 可选依赖 (AI功能)
pip install Pillow jieba pytesseract
```

### 运行测试

```bash
# 进入项目目录
cd smart-learning-system

# 设置UTF-8编码
export PYTHONIOENCODING=utf-8  # Linux/macOS
set PYTHONIOENCODING=utf-8     # Windows

# 运行集成测试
python test_plugin_loading.py

# 运行单元测试
python -m unittest src.plugin_framework.tests.test_descriptor_validator -v
python -m unittest src.plugin_framework.tests.test_plugin_registry -v
```

## 项目结构

```
smart-learning-system/
├── src/
│   ├── plugin_framework/          # 插件框架核心
│   │   ├── base_plugin.py        # 抽象基类
│   │   ├── plugin_registry.py    # 插件注册中心
│   │   └── descriptor_validator.py
│   ├── 学科插件/                  # 5个学科插件
│   │   ├── 数学插件/
│   │   ├── 英语插件/
│   │   ├── 历史插件/
│   │   ├── 科学插件/
│   │   └── 语文插件/
│   ├── 英语单词学习Agent/          # IRT自适应学习
│   ├── 多模态学情分析引擎/        # 语音/视觉/文本分析
│   ├── 数学错题诊断引擎/          # 错题分析与变式生成
│   ├── 语文阅读理解引擎/          # 阅读写作评估
│   └── 部署工具/                 # 部署验证与监控
├── test_*.py                      # 集成测试
└── outputs/                       # 输出报告
```

## 插件开发

### 创建新插件

1. 创建插件目录
2. 添加 `descriptor.json` 描述符
3. 实现 `SubjectPlugin` 接口

```python
# descriptor.json
{
    "plugin_id": "subject_name_v1.0.0",
    "subject_name": "学科名",
    "version": "1.0.0",
    "entry_point": "path.to.plugin.ClassName",
    "supported_grades": ["一年级", "二年级", "三年级", "四年级", "五年级", "六年级"]
}
```

```python
# my_plugin.py
from src.plugin_framework.base_plugin import SubjectPlugin

class MyPlugin(SubjectPlugin):
    def get_knowledge_graph(self, grade=None):
        return {"nodes": []}

    def generate_exercises(self, difficulty, count=10):
        return []

    def evaluate_answer(self, student_answer, standard_answer):
        return {"score": 100}
```

## 技术特点

### 1. 插件化设计
- 学科插件独立开发部署
- 统一接口标准，易于扩展
- 热插拔支持

### 2. 知识图谱
- 可视化知识结构
- 难度分级 (0-1)
- 学习进度追踪

### 3. 自适应学习 (IRT)
- 项目反应理论模型
- 实时更新学生能力值
- 个性化练习推荐

### 4. 多模态分析
- 语音分析：发音评估
- 视觉分析：手写识别
- 文本分析：阅读理解

## 测试结果

| 测试类型 | 结果 |
|----------|------|
| 单元测试 | 30/30 通过 |
| 集成测试 | 全部通过 |
| 插件加载 | 6/6 成功 |

## 贡献指南

欢迎提交Issue和Pull Request！

## 许可证

MIT License
