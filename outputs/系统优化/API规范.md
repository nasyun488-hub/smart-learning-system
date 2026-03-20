# 智能伴学系统API规范

## 1. 概述
本文档定义了智能伴学系统的统一API接口规范，确保各模块间接口一致性、参数签名统一性和错误处理标准化。

## 2. 插件框架接口规范

### 2.1 基础插件接口 (SubjectPlugin)
所有学科插件必须继承自`SubjectPlugin`基类并实现以下核心方法：

#### get_knowledge_graph()
```python
def get_knowledge_graph(self, grade: Optional[str] = None) -> Dict
```
**参数:**
- `grade` (可选): 年级字符串，如"三年级"、"四年级"、"五年级"、"六年级"。默认为`None`，表示返回所有年级的知识图谱。

**返回值:**
- `Dict`: 知识图谱数据，包含`nodes`和`edges`键，例如：
  ```python
  {
    "nodes": [
      {"id": "node1", "type": "概念", "content": "知识点描述", "grade": "三年级"}
    ],
    "edges": [
      {"source": "node1", "target": "node2", "type": "前置关系"}
    ]
  }
  ```

#### generate_exercises()
```python
def generate_exercises(self, difficulty: float, count: int = 10) -> List[Dict]
```
**参数:**
- `difficulty`: 目标难度值，范围0.0~1.0
- `count` (可选): 生成的题目数量，默认10

**返回值:**
- `List[Dict]`: 练习题列表，每个字典包含：
  ```python
  {
    "question_id": "q001",
    "type": "选择题/填空题/简答题",
    "stem": "题目题干",
    "options": ["选项A", "选项B"],  # 仅选择题需要
    "answer": "标准答案",
    "difficulty": 0.5,
    "explanation": "答案解析"
  }
  ```

#### evaluate_answer()
```python
def evaluate_answer(self, student_answer: str, standard_answer: str) -> Dict
```
**参数:**
- `student_answer`: 学生提交的答案字符串
- `standard_answer`: 标准答案字符串

**返回值:**
- `Dict`: 评估结果，包含：
  ```python
  {
    "score": 0.8,  # 得分，0.0~1.0
    "is_correct": True,  # 是否完全正确
    "feedback": "具体反馈信息",
    "partial_scores": None  # 如有部分分，可在此记录
  }
  ```

### 2.2 可选方法
插件可选择性实现以下方法：

#### get_subject_name()
```python
def get_subject_name(self) -> str
```
返回学科名称，如"数学"、"语文"、"英语"。

#### get_supported_grades()
```python
def get_supported_grades(self) -> List[str]
```
返回插件支持的年级列表，如["三年级", "四年级", "五年级", "六年级"]。

#### get_teaching_resources()
```python
def get_teaching_resources(self, topic: str) -> List[Dict]
```
获取指定主题的教学资源。

#### configure()
```python
def configure(self, config: Dict) -> bool
```
配置插件参数。

#### get_plugin_info()
```python
def get_plugin_info(self) -> Dict
```
获取插件信息，包含插件ID、版本、能力描述等。

## 3. 跨学科协同引擎接口规范

### 3.1 核心方法

#### discover_cross_disciplinary_links()
```python
def discover_cross_disciplinary_links(
    self, 
    subject_names: Optional[List[str]] = None,
    grade: str = "三年级",
    min_strength: float = 0.6
) -> List[KnowledgeLink]
```
发现跨学科知识关联。

#### generate_integrated_question()
```python
def generate_integrated_question(
    self,
    knowledge_link: KnowledgeLink,
    question_type: str = "analysis_synthesis",
    difficulty: float = 0.5
) -> CrossDisciplinaryQuestion
```
生成跨学科综合问题。

#### plan_collaborative_learning_path()
```python
def plan_collaborative_learning_path(
    self,
    student_profile: Dict,
    learning_objectives: List[str],
    time_constraint: Optional[float] = None
) -> CollaborativeLearningPath
```
规划协作学习路径。

#### assess_cross_disciplinary_ability()
```python
def assess_cross_disciplinary_ability(
    self,
    student_id: str,
    activity_data: Dict,
    question_responses: List[Dict],
    subject_assessments: Dict[str, Dict]
) -> IntegratedAssessmentResult
```
评估跨学科能力。

#### get_cross_disciplinary_graph()
```python
def get_cross_disciplinary_graph(
    self,
    subject_names: List[str],
    grade: str = "三年级"
) -> Optional[List[KnowledgeLink]]
```
获取跨学科知识图谱。

#### generate_cross_disciplinary_report()
```python
def generate_cross_disciplinary_report(
    self,
    topic: str,
    experimental_data: Dict,
    student_profile: Dict
) -> Dict
```
生成跨学科探究报告。

#### update_ability_profile()
```python
def update_ability_profile(
    self,
    student_id: str,
    answer_data: Dict,
    original_profile: Dict
) -> Dict
```
更新学生能力画像。

#### generate_review_path()
```python
def generate_review_path(
    self,
    student_profile: Dict,
    diagnostic_result: Dict
) -> Dict
```
生成复习路径。

#### generate_diagnostic_report()
```python
def generate_diagnostic_report(
    self,
    student_profile: Dict,
    learning_history: List[Dict],
    diagnosis_result: Optional[Dict] = None
) -> Dict
```
生成诊断报告。

#### trigger_comprehensive_diagnosis()
```python
def trigger_comprehensive_diagnosis(
    self,
    student_profile: Dict
) -> Dict
```
触发全面诊断。

#### evaluate_comprehensive_report()
```python
def evaluate_comprehensive_report(
    self,
    report: Dict,
    subjects: List[str],
    grading_criteria: Dict
) -> Dict
```
评估综合报告。

## 4. 多模态学情分析引擎接口规范

### 4.1 核心分析方法

#### analyze_voice()
```python
def analyze_voice(self, audio_path: Optional[str] = None) -> Dict
```
分析语音模态。

#### analyze_visual()
```python
def analyze_visual(self, image_path: Optional[str] = None) -> Dict
```
分析视觉模态。

#### analyze_text()
```python
def analyze_text(self, text_data: Optional[Union[str, Dict]] = None) -> Dict
```
分析文本模态。

#### multimodal_analysis()
```python
def multimodal_analysis(
    self,
    audio_path: Optional[str] = None,
    image_path: Optional[str] = None,
    text_data: Optional[Union[str, Dict]] = None
) -> Dict
```
多模态融合分析。

#### analyze_reading_session()
```python
def analyze_reading_session(
    self,
    text_content: Optional[str] = None,
    reading_time: Optional[float] = None
) -> Dict
```
分析阅读会话。

### 4.2 API接口方法

#### api_analyze_voice()
```python
def api_analyze_voice(self, audio_file: str) -> Dict
```
API语音分析接口。

#### api_analyze_visual()
```python
def api_analyze_visual(self, image_file: str) -> Dict
```
API视觉分析接口。

#### api_analyze_text()
```python
def api_analyze_text(self, student_answer: str, standard_answer: str) -> Dict
```
API文本分析接口。

#### api_multimodal_analysis()
```python
def api_multimodal_analysis(
    self,
    audio_file: Optional[str] = None,
    image_file: Optional[str] = None,
    student_answer: Optional[str] = None,
    standard_answer: Optional[str] = None
) -> Dict
```
API多模态分析接口。

## 5. 英语单词学习Agent接口规范

### 5.1 核心方法

#### set_student_context()
```python
def set_student_context(
    self,
    student_id: str,
    grade: str,
    context_data: Dict
) -> None
```
设置学生上下文。

#### get_recommended_words()
```python
def get_recommended_words(self, count: int = 5) -> List[Dict]
```
获取推荐单词。

#### submit_answer()
```python
def submit_answer(self, word_id: str, correct: bool) -> float
```
提交答案。

#### get_student_ability()
```python
def get_student_ability(self) -> float
```
获取学生能力值。

#### get_next_question()
```python
def get_next_question(self) -> Dict
```
获取下一个问题。

#### get_diagnostic_report()
```python
def get_diagnostic_report(self) -> Dict
```
获取诊断报告。

## 6. 错误处理规范

### 6.1 通用错误处理原则
1. 所有公共方法必须包含异常捕获
2. 错误信息应友好且可调试
3. 关键错误应记录日志
4. 避免系统级崩溃

### 6.2 错误响应格式
```python
{
    "success": False,
    "error_code": "PLUGIN_LOAD_ERROR",
    "error_message": "插件加载失败: 文件不存在",
    "details": {}  # 可选的详细错误信息
}
```

### 6.3 常见错误码
- `PLUGIN_NOT_FOUND`: 插件未找到
- `INVALID_PARAMETER`: 参数无效
- `RESOURCE_UNAVAILABLE`: 资源不可用
- `EXECUTION_ERROR`: 执行错误
- `CONFIGURATION_ERROR`: 配置错误

## 7. 性能指标要求

### 7.1 响应时间
- 关键接口响应时间: <2秒
- 批量处理接口: <5秒
- 复杂分析接口: <10秒

### 7.2 内存占用
- 单插件实例内存: <50MB
- 引擎运行内存: <200MB
- 系统峰值内存: <500MB

## 8. 版本管理

### 8.1 版本号格式
遵循语义化版本号: `主版本.次版本.修订版本`
- 主版本: 不兼容的API修改
- 次版本: 向下兼容的功能性新增
- 修订版本: 向下兼容的问题修正

### 8.2 兼容性要求
- 插件框架向后兼容至少2个次版本
- API接口变更需提供迁移指南
- 配置文件格式变更需提供转换工具

---

**文档版本**: 1.0.0  
**最后更新**: 2026-03-02  
**维护团队**: 智能伴学系统开发组