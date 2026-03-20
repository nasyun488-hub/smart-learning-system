#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能伴学系统反馈数据收集脚本
功能：从教师/学生反馈问卷中提取结构化数据并保存至数据库
支持格式：CSV、JSON、Excel
版本：1.0.0
"""

import os
import sys
import json
import csv
import logging
import sqlite3
import pandas as pd
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Union

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/feedback_collection.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class FeedbackCollector:
    """反馈数据收集器"""
    
    def __init__(self, db_path: str = "data/feedback.db"):
        """
        初始化反馈收集器
        
        Args:
            db_path: SQLite数据库路径
        """
        self.db_path = db_path
        self._init_database()
        
    def _init_database(self) -> None:
        """初始化数据库表结构"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 创建教师反馈表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS teacher_feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    submission_date TEXT NOT NULL,
                    teacher_name TEXT,
                    school_name TEXT,
                    subject TEXT,
                    class_name TEXT,
                    
                    -- 系统易用性评分（1-5分）
                    ui_layout_score INTEGER,
                    operation_simplicity_score INTEGER,
                    function_findability_score INTEGER,
                    response_speed_score INTEGER,
                    
                    -- 功能体验评分
                    classroom_assistance_score INTEGER,
                    student_analysis_score INTEGER,
                    personalized_exercises_score INTEGER,
                    error_diagnosis_score INTEGER,
                    cross_disciplinary_score INTEGER,
                    learning_report_score INTEGER,
                    
                    -- 学习影响评分（1-5分）
                    student_interest_impact INTEGER,
                    classroom_participation_impact INTEGER,
                    knowledge_mastery_impact INTEGER,
                    self_learning_impact INTEGER,
                    interdisciplinary_thinking_impact INTEGER,
                    
                    -- 教学支持评分（1-5分）
                    lesson_preparation_support INTEGER,
                    teaching_targeting_support INTEGER,
                    progress_tracking_support INTEGER,
                    teaching_methods_support INTEGER,
                    teaching_reflection_support INTEGER,
                    
                    -- 使用频率（1-5分）
                    classroom_usage_frequency INTEGER,
                    homework_usage_frequency INTEGER,
                    analysis_usage_frequency INTEGER,
                    parent_communication_frequency INTEGER,
                    
                    -- 意愿评分（1-5分）
                    continue_usage_willingness INTEGER,
                    recommend_colleague_willingness INTEGER,
                    overall_satisfaction INTEGER,
                    
                    -- 功能使用情况（JSON格式存储）
                    frequently_used_functions TEXT,
                    desired_improvements TEXT,
                    encountered_problems TEXT,
                    
                    -- 开放式反馈
                    success_story TEXT,
                    improvement_suggestions TEXT,
                    other_comments TEXT,
                    
                    -- 元数据
                    data_source TEXT,
                    import_timestamp TEXT NOT NULL
                )
            ''')
            
            # 创建学生反馈表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS student_feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    submission_date TEXT NOT NULL,
                    student_name TEXT,
                    school_name TEXT,
                    grade TEXT,
                    class_name TEXT,
                    
                    -- 学习体验评分（1-5分）
                    overall_liking_score INTEGER,
                    content_interest_score INTEGER,
                    learning_method_preference TEXT,
                    
                    -- 操作感受评分（1-5分）
                    ease_of_use_score INTEGER,
                    encountered_difficulties TEXT,
                    ui_appearance_score INTEGER,
                    
                    -- 学习效果评分（1-5分）
                    learning_interest_impact INTEGER,
                    knowledge_helpfulness_score INTEGER,
                    exercise_liking_score INTEGER,
                    error_notebook_helpfulness INTEGER,
                    
                    -- 功能使用情况
                    frequently_used_functions TEXT,
                    desired_new_functions TEXT,
                    suggested_system_name TEXT,
                    
                    -- 综合评价
                    recommend_friend_score INTEGER,
                    overall_rating INTEGER,
                    message_to_developers TEXT,
                    
                    -- 元数据
                    data_source TEXT,
                    import_timestamp TEXT NOT NULL
                )
            ''')
            
            # 创建反馈汇总视图
            cursor.execute('''
                CREATE VIEW IF NOT EXISTS feedback_summary AS
                SELECT 
                    'teacher' as feedback_type,
                    submission_date,
                    subject,
                    overall_satisfaction as satisfaction_score,
                    COUNT(*) as response_count
                FROM teacher_feedback
                GROUP BY submission_date, subject
                
                UNION ALL
                
                SELECT 
                    'student' as feedback_type,
                    submission_date,
                    grade as subject,
                    overall_rating as satisfaction_score,
                    COUNT(*) as response_count
                FROM student_feedback
                GROUP BY submission_date, grade
            ''')
            
            conn.commit()
            conn.close()
            logger.info(f"数据库初始化完成: {self.db_path}")
            
        except Exception as e:
            logger.error(f"数据库初始化失败: {e}")
            raise
    
    def import_teacher_feedback_csv(self, csv_file: str) -> int:
        """
        从CSV文件导入教师反馈数据
        
        Args:
            csv_file: CSV文件路径
            
        Returns:
            导入的记录数
        """
        try:
            df = pd.read_csv(csv_file, encoding='utf-8')
            logger.info(f"读取教师反馈CSV文件: {csv_file}, 共 {len(df)} 条记录")
            
            conn = sqlite3.connect(self.db_path)
            imported_count = 0
            
            for _, row in df.iterrows():
                # 将行数据转换为字典
                feedback_data = row.to_dict()
                
                # 准备插入数据
                insert_data = {
                    'submission_date': feedback_data.get('submission_date', ''),
                    'teacher_name': feedback_data.get('teacher_name', ''),
                    'school_name': feedback_data.get('school_name', ''),
                    'subject': feedback_data.get('subject', ''),
                    'class_name': feedback_data.get('class_name', ''),
                    
                    # 系统易用性评分
                    'ui_layout_score': int(feedback_data.get('ui_layout_score', 0)),
                    'operation_simplicity_score': int(feedback_data.get('operation_simplicity_score', 0)),
                    'function_findability_score': int(feedback_data.get('function_findability_score', 0)),
                    'response_speed_score': int(feedback_data.get('response_speed_score', 0)),
                    
                    # 功能体验评分
                    'classroom_assistance_score': int(feedback_data.get('classroom_assistance_score', 0)),
                    'student_analysis_score': int(feedback_data.get('student_analysis_score', 0)),
                    'personalized_exercises_score': int(feedback_data.get('personalized_exercises_score', 0)),
                    'error_diagnosis_score': int(feedback_data.get('error_diagnosis_score', 0)),
                    'cross_disciplinary_score': int(feedback_data.get('cross_disciplinary_score', 0)),
                    'learning_report_score': int(feedback_data.get('learning_report_score', 0)),
                    
                    # 学习影响评分
                    'student_interest_impact': int(feedback_data.get('student_interest_impact', 0)),
                    'classroom_participation_impact': int(feedback_data.get('classroom_participation_impact', 0)),
                    'knowledge_mastery_impact': int(feedback_data.get('knowledge_mastery_impact', 0)),
                    'self_learning_impact': int(feedback_data.get('self_learning_impact', 0)),
                    'interdisciplinary_thinking_impact': int(feedback_data.get('interdisciplinary_thinking_impact', 0)),
                    
                    # 教学支持评分
                    'lesson_preparation_support': int(feedback_data.get('lesson_preparation_support', 0)),
                    'teaching_targeting_support': int(feedback_data.get('teaching_targeting_support', 0)),
                    'progress_tracking_support': int(feedback_data.get('progress_tracking_support', 0)),
                    'teaching_methods_support': int(feedback_data.get('teaching_methods_support', 0)),
                    'teaching_reflection_support': int(feedback_data.get('teaching_reflection_support', 0)),
                    
                    # 使用频率
                    'classroom_usage_frequency': int(feedback_data.get('classroom_usage_frequency', 0)),
                    'homework_usage_frequency': int(feedback_data.get('homework_usage_frequency', 0)),
                    'analysis_usage_frequency': int(feedback_data.get('analysis_usage_frequency', 0)),
                    'parent_communication_frequency': int(feedback_data.get('parent_communication_frequency', 0)),
                    
                    # 意愿评分
                    'continue_usage_willingness': int(feedback_data.get('continue_usage_willingness', 0)),
                    'recommend_colleague_willingness': int(feedback_data.get('recommend_colleague_willingness', 0)),
                    'overall_satisfaction': int(feedback_data.get('overall_satisfaction', 0)),
                    
                    # 功能使用情况（JSON序列化）
                    'frequently_used_functions': json.dumps(feedback_data.get('frequently_used_functions', []), ensure_ascii=False),
                    'desired_improvements': json.dumps(feedback_data.get('desired_improvements', []), ensure_ascii=False),
                    'encountered_problems': json.dumps(feedback_data.get('encountered_problems', []), ensure_ascii=False),
                    
                    # 开放式反馈
                    'success_story': str(feedback_data.get('success_story', '')),
                    'improvement_suggestions': str(feedback_data.get('improvement_suggestions', '')),
                    'other_comments': str(feedback_data.get('other_comments', '')),
                    
                    # 元数据
                    'data_source': f"csv:{csv_file}",
                    'import_timestamp': datetime.now().isoformat()
                }
                
                # 插入数据库
                columns = ', '.join(insert_data.keys())
                placeholders = ', '.join(['?' for _ in insert_data.keys()])
                values = list(insert_data.values())
                
                cursor = conn.cursor()
                cursor.execute(f"INSERT INTO teacher_feedback ({columns}) VALUES ({placeholders})", values)
                imported_count += 1
            
            conn.commit()
            conn.close()
            logger.info(f"成功导入 {imported_count} 条教师反馈记录")
            return imported_count
            
        except Exception as e:
            logger.error(f"导入教师反馈CSV失败: {e}")
            raise
    
    def import_student_feedback_csv(self, csv_file: str) -> int:
        """
        从CSV文件导入学生反馈数据
        
        Args:
            csv_file: CSV文件路径
            
        Returns:
            导入的记录数
        """
        try:
            df = pd.read_csv(csv_file, encoding='utf-8')
            logger.info(f"读取学生反馈CSV文件: {csv_file}, 共 {len(df)} 条记录")
            
            conn = sqlite3.connect(self.db_path)
            imported_count = 0
            
            for _, row in df.iterrows():
                feedback_data = row.to_dict()
                
                insert_data = {
                    'submission_date': feedback_data.get('submission_date', ''),
                    'student_name': feedback_data.get('student_name', ''),
                    'school_name': feedback_data.get('school_name', ''),
                    'grade': feedback_data.get('grade', ''),
                    'class_name': feedback_data.get('class_name', ''),
                    
                    # 学习体验评分
                    'overall_liking_score': int(feedback_data.get('overall_liking_score', 0)),
                    'content_interest_score': int(feedback_data.get('content_interest_score', 0)),
                    'learning_method_preference': json.dumps(feedback_data.get('learning_method_preference', []), ensure_ascii=False),
                    
                    # 操作感受评分
                    'ease_of_use_score': int(feedback_data.get('ease_of_use_score', 0)),
                    'encountered_difficulties': json.dumps(feedback_data.get('encountered_difficulties', []), ensure_ascii=False),
                    'ui_appearance_score': int(feedback_data.get('ui_appearance_score', 0)),
                    
                    # 学习效果评分
                    'learning_interest_impact': int(feedback_data.get('learning_interest_impact', 0)),
                    'knowledge_helpfulness_score': int(feedback_data.get('knowledge_helpfulness_score', 0)),
                    'exercise_liking_score': int(feedback_data.get('exercise_liking_score', 0)),
                    'error_notebook_helpfulness': int(feedback_data.get('error_notebook_helpfulness', 0)),
                    
                    # 功能使用情况
                    'frequently_used_functions': json.dumps(feedback_data.get('frequently_used_functions', []), ensure_ascii=False),
                    'desired_new_functions': str(feedback_data.get('desired_new_functions', '')),
                    'suggested_system_name': str(feedback_data.get('suggested_system_name', '')),
                    
                    # 综合评价
                    'recommend_friend_score': int(feedback_data.get('recommend_friend_score', 0)),
                    'overall_rating': int(feedback_data.get('overall_rating', 0)),
                    'message_to_developers': str(feedback_data.get('message_to_developers', '')),
                    
                    # 元数据
                    'data_source': f"csv:{csv_file}",
                    'import_timestamp': datetime.now().isoformat()
                }
                
                columns = ', '.join(insert_data.keys())
                placeholders = ', '.join(['?' for _ in insert_data.keys()])
                values = list(insert_data.values())
                
                cursor = conn.cursor()
                cursor.execute(f"INSERT INTO student_feedback ({columns}) VALUES ({placeholders})", values)
                imported_count += 1
            
            conn.commit()
            conn.close()
            logger.info(f"成功导入 {imported_count} 条学生反馈记录")
            return imported_count
            
        except Exception as e:
            logger.error(f"导入学生反馈CSV失败: {e}")
            raise
    
    def import_feedback_json(self, json_file: str, feedback_type: str = "teacher") -> int:
        """
        从JSON文件导入反馈数据
        
        Args:
            json_file: JSON文件路径
            feedback_type: 反馈类型，'teacher' 或 'student'
            
        Returns:
            导入的记录数
        """
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                feedback_list = json.load(f)
            
            logger.info(f"读取{feedback_type}反馈JSON文件: {json_file}, 共 {len(feedback_list)} 条记录")
            
            imported_count = 0
            conn = sqlite3.connect(self.db_path)
            
            for feedback_data in feedback_list:
                if feedback_type == "teacher":
                    # 调用教师反馈处理方法
                    imported_count += self._insert_teacher_feedback(conn, feedback_data, f"json:{json_file}")
                else:
                    # 调用学生反馈处理方法
                    imported_count += self._insert_student_feedback(conn, feedback_data, f"json:{json_file}")
            
            conn.commit()
            conn.close()
            logger.info(f"成功导入 {imported_count} 条{feedback_type}反馈记录")
            return imported_count
            
        except Exception as e:
            logger.error(f"导入{feedback_type}反馈JSON失败: {e}")
            raise
    
    def _insert_teacher_feedback(self, conn: sqlite3.Connection, feedback_data: Dict, data_source: str) -> int:
        """插入单条教师反馈记录"""
        try:
            insert_data = {
                'submission_date': feedback_data.get('submission_date', ''),
                'teacher_name': feedback_data.get('teacher_name', ''),
                'school_name': feedback_data.get('school_name', ''),
                'subject': feedback_data.get('subject', ''),
                'class_name': feedback_data.get('class_name', ''),
                
                # 系统易用性评分
                'ui_layout_score': int(feedback_data.get('ui_layout_score', 0)),
                'operation_simplicity_score': int(feedback_data.get('operation_simplicity_score', 0)),
                'function_findability_score': int(feedback_data.get('function_findability_score', 0)),
                'response_speed_score': int(feedback_data.get('response_speed_score', 0)),
                
                # 功能体验评分
                'classroom_assistance_score': int(feedback_data.get('classroom_assistance_score', 0)),
                'student_analysis_score': int(feedback_data.get('student_analysis_score', 0)),
                'personalized_exercises_score': int(feedback_data.get('personalized_exercises_score', 0)),
                'error_diagnosis_score': int(feedback_data.get('error_diagnosis_score', 0)),
                'cross_disciplinary_score': int(feedback_data.get('cross_disciplinary_score', 0)),
                'learning_report_score': int(feedback_data.get('learning_report_score', 0)),
                
                # 学习影响评分
                'student_interest_impact': int(feedback_data.get('student_interest_impact', 0)),
                'classroom_participation_impact': int(feedback_data.get('classroom_participation_impact', 0)),
                'knowledge_mastery_impact': int(feedback_data.get('knowledge_mastery_impact', 0)),
                'self_learning_impact': int(feedback_data.get('self_learning_impact', 0)),
                'interdisciplinary_thinking_impact': int(feedback_data.get('interdisciplinary_thinking_impact', 0)),
                
                # 教学支持评分
                'lesson_preparation_support': int(feedback_data.get('lesson_preparation_support', 0)),
                'teaching_targeting_support': int(feedback_data.get('teaching_targeting_support', 0)),
                'progress_tracking_support': int(feedback_data.get('progress_tracking_support', 0)),
                'teaching_methods_support': int(feedback_data.get('teaching_methods_support', 0)),
                'teaching_reflection_support': int(feedback_data.get('teaching_reflection_support', 0)),
                
                # 使用频率
                'classroom_usage_frequency': int(feedback_data.get('classroom_usage_frequency', 0)),
                'homework_usage_frequency': int(feedback_data.get('homework_usage_frequency', 0)),
                'analysis_usage_frequency': int(feedback_data.get('analysis_usage_frequency', 0)),
                'parent_communication_frequency': int(feedback_data.get('parent_communication_frequency', 0)),
                
                # 意愿评分
                'continue_usage_willingness': int(feedback_data.get('continue_usage_willingness', 0)),
                'recommend_colleague_willingness': int(feedback_data.get('recommend_colleague_willingness', 0)),
                'overall_satisfaction': int(feedback_data.get('overall_satisfaction', 0)),
                
                # 功能使用情况
                'frequently_used_functions': json.dumps(feedback_data.get('frequently_used_functions', []), ensure_ascii=False),
                'desired_improvements': json.dumps(feedback_data.get('desired_improvements', []), ensure_ascii=False),
                'encountered_problems': json.dumps(feedback_data.get('encountered_problems', []), ensure_ascii=False),
                
                # 开放式反馈
                'success_story': str(feedback_data.get('success_story', '')),
                'improvement_suggestions': str(feedback_data.get('improvement_suggestions', '')),
                'other_comments': str(feedback_data.get('other_comments', '')),
                
                # 元数据
                'data_source': data_source,
                'import_timestamp': datetime.now().isoformat()
            }
            
            columns = ', '.join(insert_data.keys())
            placeholders = ', '.join(['?' for _ in insert_data.keys()])
            values = list(insert_data.values())
            
            cursor = conn.cursor()
            cursor.execute(f"INSERT INTO teacher_feedback ({columns}) VALUES ({placeholders})", values)
            return 1
            
        except Exception as e:
            logger.error(f"插入教师反馈记录失败: {e}, 数据: {feedback_data}")
            return 0
    
    def _insert_student_feedback(self, conn: sqlite3.Connection, feedback_data: Dict, data_source: str) -> int:
        """插入单条学生反馈记录"""
        try:
            insert_data = {
                'submission_date': feedback_data.get('submission_date', ''),
                'student_name': feedback_data.get('student_name', ''),
                'school_name': feedback_data.get('school_name', ''),
                'grade': feedback_data.get('grade', ''),
                'class_name': feedback_data.get('class_name', ''),
                
                # 学习体验评分
                'overall_liking_score': int(feedback_data.get('overall_liking_score', 0)),
                'content_interest_score': int(feedback_data.get('content_interest_score', 0)),
                'learning_method_preference': json.dumps(feedback_data.get('learning_method_preference', []), ensure_ascii=False),
                
                # 操作感受评分
                'ease_of_use_score': int(feedback_data.get('ease_of_use_score', 0)),
                'encountered_difficulties': json.dumps(feedback_data.get('encountered_difficulties', []), ensure_ascii=False),
                'ui_appearance_score': int(feedback_data.get('ui_appearance_score', 0)),
                
                # 学习效果评分
                'learning_interest_impact': int(feedback_data.get('learning_interest_impact', 0)),
                'knowledge_helpfulness_score': int(feedback_data.get('knowledge_helpfulness_score', 0)),
                'exercise_liking_score': int(feedback_data.get('exercise_liking_score', 0)),
                'error_notebook_helpfulness': int(feedback_data.get('error_notebook_helpfulness', 0)),
                
                # 功能使用情况
                'frequently_used_functions': json.dumps(feedback_data.get('frequently_used_functions', []), ensure_ascii=False),
                'desired_new_functions': str(feedback_data.get('desired_new_functions', '')),
                'suggested_system_name': str(feedback_data.get('suggested_system_name', '')),
                
                # 综合评价
                'recommend_friend_score': int(feedback_data.get('recommend_friend_score', 0)),
                'overall_rating': int(feedback_data.get('overall_rating', 0)),
                'message_to_developers': str(feedback_data.get('message_to_developers', '')),
                
                # 元数据
                'data_source': data_source,
                'import_timestamp': datetime.now().isoformat()
            }
            
            columns = ', '.join(insert_data.keys())
            placeholders = ', '.join(['?' for _ in insert_data.keys()])
            values = list(insert_data.values())
            
            cursor = conn.cursor()
            cursor.execute(f"INSERT INTO student_feedback ({columns}) VALUES ({placeholders})", values)
            return 1
            
        except Exception as e:
            logger.error(f"插入学生反馈记录失败: {e}, 数据: {feedback_data}")
            return 0
    
    def generate_feedback_summary(self, output_file: str = None) -> Dict[str, Any]:
        """
        生成反馈数据摘要报告
        
        Args:
            output_file: 输出文件路径（可选）
            
        Returns:
            摘要数据字典
        """
        try:
            conn = sqlite3.connect(self.db_path)
            
            # 统计教师反馈
            teacher_stats = {}
            cursor = conn.cursor()
            
            # 总体满意度
            cursor.execute('''
                SELECT 
                    AVG(overall_satisfaction) as avg_satisfaction,
                    COUNT(*) as total_responses,
                    MIN(submission_date) as earliest_date,
                    MAX(submission_date) as latest_date
                FROM teacher_feedback
            ''')
            row = cursor.fetchone()
            teacher_stats['avg_satisfaction'] = float(row[0]) if row[0] else 0
            teacher_stats['total_responses'] = row[1]
            teacher_stats['earliest_date'] = row[2]
            teacher_stats['latest_date'] = row[3]
            
            # 各科目满意度
            cursor.execute('''
                SELECT subject, AVG(overall_satisfaction), COUNT(*)
                FROM teacher_feedback
                GROUP BY subject
            ''')
            teacher_stats['by_subject'] = []
            for subject, avg_score, count in cursor.fetchall():
                teacher_stats['by_subject'].append({
                    'subject': subject,
                    'avg_satisfaction': float(avg_score) if avg_score else 0,
                    'response_count': count
                })
            
            # 统计学生反馈
            student_stats = {}
            cursor.execute('''
                SELECT 
                    AVG(overall_rating) as avg_rating,
                    COUNT(*) as total_responses,
                    MIN(submission_date) as earliest_date,
                    MAX(submission_date) as latest_date
                FROM student_feedback
            ''')
            row = cursor.fetchone()
            student_stats['avg_rating'] = float(row[0]) if row[0] else 0
            student_stats['total_responses'] = row[1]
            student_stats['earliest_date'] = row[2]
            student_stats['latest_date'] = row[3]
            
            # 各年级满意度
            cursor.execute('''
                SELECT grade, AVG(overall_rating), COUNT(*)
                FROM student_feedback
                GROUP BY grade
            ''')
            student_stats['by_grade'] = []
            for grade, avg_score, count in cursor.fetchall():
                student_stats['by_grade'].append({
                    'grade': grade,
                    'avg_rating': float(avg_score) if avg_score else 0,
                    'response_count': count
                })
            
            conn.close()
            
            # 汇总数据
            summary = {
                'generated_timestamp': datetime.now().isoformat(),
                'teacher_feedback': teacher_stats,
                'student_feedback': student_stats,
                'total_feedback': teacher_stats['total_responses'] + student_stats['total_responses']
            }
            
            # 保存到文件（如果指定了输出文件）
            if output_file:
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(summary, f, indent=2, ensure_ascii=False)
                logger.info(f"反馈摘要报告已保存: {output_file}")
            
            return summary
            
        except Exception as e:
            logger.error(f"生成反馈摘要失败: {e}")
            raise

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='智能伴学系统反馈数据收集工具')
    parser.add_argument('--import-teacher-csv', help='导入教师反馈CSV文件')
    parser.add_argument('--import-student-csv', help='导入学生反馈CSV文件')
    parser.add_argument('--import-teacher-json', help='导入教师反馈JSON文件')
    parser.add_argument('--import-student-json', help='导入学生反馈JSON文件')
    parser.add_argument('--generate-summary', action='store_true', help='生成反馈摘要报告')
    parser.add_argument('--summary-output', help='摘要报告输出文件路径')
    
    args = parser.parse_args()
    
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(0)
    
    # 初始化收集器
    collector = FeedbackCollector()
    
    try:
        # 处理导入请求
        if args.import_teacher_csv:
            count = collector.import_teacher_feedback_csv(args.import_teacher_csv)
            print(f"✅ 成功导入 {count} 条教师反馈记录")
        
        if args.import_student_csv:
            count = collector.import_student_feedback_csv(args.import_student_csv)
            print(f"✅ 成功导入 {count} 条学生反馈记录")
        
        if args.import_teacher_json:
            count = collector.import_feedback_json(args.import_teacher_json, 'teacher')
            print(f"✅ 成功导入 {count} 条教师反馈记录")
        
        if args.import_student_json:
            count = collector.import_feedback_json(args.import_student_json, 'student')
            print(f"✅ 成功导入 {count} 条学生反馈记录")
        
        # 生成摘要报告
        if args.generate_summary:
            summary = collector.generate_feedback_summary(args.summary_output)
            print(f"📊 反馈摘要报告生成完成")
            print(f"   教师反馈总数: {summary['teacher_feedback']['total_responses']}")
            print(f"   学生反馈总数: {summary['student_feedback']['total_responses']}")
            print(f"   总体满意度: {summary['teacher_feedback']['avg_satisfaction']:.2f}/5.0")
        
    except Exception as e:
        logger.error(f"执行失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()