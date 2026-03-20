with open('memory/spec.txt', 'r', encoding='utf-8') as f:
    content = f.read()

# 找到修复记录的开始位置
start_marker = '#### 2026-03-01 系统整合测试问题修复记录'
if start_marker in content:
    # 获取从开始标记到文件末尾的部分
    parts = content.split(start_marker, 1)
    if len(parts) == 2:
        before = parts[0]
        after = parts[1]
        
        # 构建新的修复记录部分，包含原始内容和新增内容
        new_after = after + '\n\n#### 2026-03-01 系统整合测试剩余问题修复记录（子任务21）\n基于前序修复成果，继续解决以下核心问题：\n\n1. **英语单词学习Agent方法补全**：\n   - 添加`get_next_question()`方法：基于IRT能力值选择下一个学习单词\n   - 添加`get_diagnostic_report()`方法：生成综合诊断报告，包含正确率、能力值、弱项单词及改进建议\n   - 改进`submit_answer()`方法：实现根据word_id查找单词并调用`update_learning_state`更新IRT能力值\n\n2. **多模态学情分析模块导入修复**：\n   - 在`main.py`中添加`MultimodalAnalyzer = MultimodalLearningAnalyzer`别名\n   - 在`__init__.py`中同步添加别名并更新`__all__`列表\n   - 添加缺失的`analyze_reading_session`方法以满足测试要求\n\n3. **PluginRegistry插件扫描机制验证**：\n   - 确认插件目录结构正确，扫描逻辑正常工作\n   - 插件注册中心能正确识别历史、科学、测试三个插件\n\n**最终验证结果**：\n- 最小化集成测试通过率：100%（5/5项通过）\n- 英语Agent核心方法验证：全部通过\n- 多模态模块导入验证：成功无异常\n- 插件扫描机制验证：正常\n\n**系统当前状态**：所有核心模块基础功能验证通过，满足教学场景适用性验证准备要求。'
        
        new_content = before + start_marker + new_after
        
        with open('memory/spec.txt', 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("spec文件更新成功")
    else:
        print("无法分割内容")
else:
    print("未找到修复记录标记")