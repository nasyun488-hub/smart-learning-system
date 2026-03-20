#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能伴学系统部署就绪验证脚本
功能：模拟用户访问核心接口，验证所有功能在部署后正常工作
      生成部署就绪报告
版本：1.0.0
"""

import os
import sys
import json
import time
import socket
import logging
import subprocess
import requests
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/deployment_verification.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DeploymentVerifier:
    """部署就绪验证器"""
    
    def __init__(self, 
                 base_url: str = "http://localhost:8080",
                 system_db_path: str = "data/system.db",
                 app_dir: str = "/opt/smart-learning"):
        """
        初始化部署验证器
        
        Args:
            base_url: 系统基础URL
            system_db_path: 系统数据库路径
            app_dir: 应用目录
        """
        self.base_url = base_url.rstrip('/')
        self.system_db_path = system_db_path
        self.app_dir = Path(app_dir)
        self.report_dir = Path("outputs/部署验证")
        self._ensure_directories()
        
        # 验证项定义
        self.verification_items = [
            {
                'id': 'system_services',
                'name': '系统服务状态',
                'description': '检查Nginx、Supervisor、MySQL、Redis等服务是否正常运行',
                'weight': 0.2
            },
            {
                'id': 'database_connectivity',
                'name': '数据库连接性',
                'description': '验证系统数据库和反馈数据库连接是否正常',
                'weight': 0.15
            },
            {
                'id': 'api_accessibility',
                'name': 'API接口可访问性',
                'description': '测试核心API接口是否可正常访问',
                'weight': 0.15
            },
            {
                'id': 'plugin_framework',
                'name': '插件框架功能',
                'description': '验证插件注册中心是否能正常加载和管理插件',
                'weight': 0.15
            },
            {
                'id': 'core_teaching_functions',
                'name': '核心教学功能',
                'description': '测试语数外核心教学功能是否可用',
                'weight': 0.2
            },
            {
                'id': 'cross_disciplinary_functions',
                'name': '跨学科协同功能',
                'description': '验证跨学科教学功能是否正常',
                'weight': 0.15
            }
        ]
    
    def _ensure_directories(self) -> None:
        """确保必要的目录存在"""
        self.report_dir.mkdir(parents=True, exist_ok=True)
        Path("logs").mkdir(parents=True, exist_ok=True)
    
    def verify_system_services(self) -> Dict[str, Any]:
        """验证系统服务状态"""
        result = {
            'status': 'pending',
            'score': 0,
            'details': {},
            'errors': []
        }
        
        services_to_check = [
            {'name': 'nginx', 'command': ['systemctl', 'is-active', 'nginx']},
            {'name': 'supervisor', 'command': ['systemctl', 'is-active', 'supervisor']},
            {'name': 'redis', 'command': ['systemctl', 'is-active', 'redis']},
            {'name': 'mysql', 'command': ['systemctl', 'is-active', 'mysql']}
        ]
        
        try:
            all_running = True
            service_details = {}
            
            for service in services_to_check:
                service_name = service['name']
                try:
                    # 检查服务状态
                    process = subprocess.run(
                        service['command'],
                        capture_output=True,
                        text=True,
                        timeout=5
                    )
                    
                    is_running = process.stdout.strip() == 'active'
                    service_details[service_name] = {
                        'status': 'running' if is_running else 'stopped',
                        'check_time': datetime.now().isoformat(),
                        'output': process.stdout.strip()
                    }
                    
                    if not is_running:
                        all_running = False
                        error_msg = f"服务 {service_name} 未运行"
                        result['errors'].append(error_msg)
                        logger.warning(error_msg)
                    
                except subprocess.TimeoutExpired:
                    service_details[service_name] = {
                        'status': 'timeout',
                        'check_time': datetime.now().isoformat(),
                        'error': '检查超时'
                    }
                    all_running = False
                    error_msg = f"检查服务 {service_name} 超时"
                    result['errors'].append(error_msg)
                    logger.warning(error_msg)
                except Exception as e:
                    service_details[service_name] = {
                        'status': 'error',
                        'check_time': datetime.now().isoformat(),
                        'error': str(e)
                    }
                    all_running = False
                    error_msg = f"检查服务 {service_name} 失败: {e}"
                    result['errors'].append(error_msg)
                    logger.error(error_msg)
            
            result['details'] = service_details
            
            if all_running:
                result['status'] = 'passed'
                result['score'] = 100
                logger.info("所有系统服务运行正常")
            else:
                result['status'] = 'failed'
                # 计算得分：每个服务25分
                running_count = sum(1 for s in service_details.values() if s.get('status') == 'running')
                result['score'] = running_count * 25
                logger.warning(f"部分系统服务异常，得分: {result['score']}")
            
        except Exception as e:
            result['status'] = 'error'
            result['score'] = 0
            result['errors'].append(f"验证系统服务时发生异常: {e}")
            logger.error(f"验证系统服务失败: {e}")
        
        return result
    
    def verify_database_connectivity(self) -> Dict[str, Any]:
        """验证数据库连接性"""
        result = {
            'status': 'pending',
            'score': 0,
            'details': {},
            'errors': []
        }
        
        databases_to_check = [
            {
                'name': 'system_database',
                'path': self.system_db_path,
                'required_tables': ['users', 'learning_records', 'knowledge_graph']
            },
            {
                'name': 'feedback_database',
                'path': 'data/feedback.db',
                'required_tables': ['teacher_feedback', 'student_feedback']
            }
        ]
        
        try:
            all_connected = True
            db_details = {}
            
            for db_config in databases_to_check:
                db_name = db_config['name']
                db_path = db_config['path']
                
                try:
                    # 检查数据库文件是否存在
                    db_exists = os.path.exists(db_path)
                    
                    if not db_exists:
                        db_details[db_name] = {
                            'status': 'missing',
                            'path': db_path,
                            'check_time': datetime.now().isoformat(),
                            'error': '数据库文件不存在'
                        }
                        all_connected = False
                        error_msg = f"数据库 {db_name} 文件不存在: {db_path}"
                        result['errors'].append(error_msg)
                        logger.warning(error_msg)
                        continue
                    
                    # 尝试连接数据库
                    conn = sqlite3.connect(db_path)
                    cursor = conn.cursor()
                    
                    # 检查表结构
                    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                    tables = [row[0] for row in cursor.fetchall()]
                    
                    # 检查必需表是否存在
                    required_tables = db_config.get('required_tables', [])
                    missing_tables = []
                    
                    for table in required_tables:
                        if table not in tables:
                            missing_tables.append(table)
                    
                    conn.close()
                    
                    # 记录检查结果
                    db_details[db_name] = {
                        'status': 'connected',
                        'path': db_path,
                        'tables_found': tables,
                        'missing_tables': missing_tables,
                        'check_time': datetime.now().isoformat()
                    }
                    
                    if missing_tables:
                        all_connected = False
                        error_msg = f"数据库 {db_name} 缺少必需表: {missing_tables}"
                        result['errors'].append(error_msg)
                        logger.warning(error_msg)
                    
                except sqlite3.Error as e:
                    db_details[db_name] = {
                        'status': 'connection_error',
                        'path': db_path,
                        'check_time': datetime.now().isoformat(),
                        'error': str(e)
                    }
                    all_connected = False
                    error_msg = f"连接数据库 {db_name} 失败: {e}"
                    result['errors'].append(error_msg)
                    logger.error(error_msg)
                except Exception as e:
                    db_details[db_name] = {
                        'status': 'error',
                        'path': db_path,
                        'check_time': datetime.now().isoformat(),
                        'error': str(e)
                    }
                    all_connected = False
                    error_msg = f"检查数据库 {db_name} 时发生异常: {e}"
                    result['errors'].append(error_msg)
                    logger.error(error_msg)
            
            result['details'] = db_details
            
            if all_connected:
                result['status'] = 'passed'
                result['score'] = 100
                logger.info("所有数据库连接正常")
            else:
                result['status'] = 'failed'
                # 计算得分：每个数据库50分，每个缺失表扣10分
                base_score = 0
                for db_name, db_detail in db_details.items():
                    if db_detail.get('status') == 'connected':
                        base_score += 50
                        missing_count = len(db_detail.get('missing_tables', []))
                        base_score -= missing_count * 10
                
                result['score'] = max(0, base_score)
                logger.warning(f"数据库连接存在问题，得分: {result['score']}")
            
        except Exception as e:
            result['status'] = 'error'
            result['score'] = 0
            result['errors'].append(f"验证数据库连接性时发生异常: {e}")
            logger.error(f"验证数据库连接性失败: {e}")
        
        return result
    
    def verify_api_accessibility(self) -> Dict[str, Any]:
        """验证API接口可访问性"""
        result = {
            'status': 'pending',
            'score': 0,
            'details': {},
            'errors': []
        }
        
        api_endpoints = [
            {'name': '健康检查', 'path': '/api/v1/health', 'method': 'GET'},
            {'name': '插件列表', 'path': '/api/v1/plugins', 'method': 'GET'},
            {'name': '学习会话', 'path': '/api/v1/learning/session', 'method': 'POST'},
            {'name': '题目生成', 'path': '/api/v1/exercises/generate', 'method': 'POST'},
            {'name': '评估提交', 'path': '/api/v1/assessments/submit', 'method': 'POST'},
            {'name': '报告生成', 'path': '/api/v1/reports/generate', 'method': 'POST'}
        ]
        
        try:
            all_accessible = True
            api_details = {}
            
            for endpoint in api_endpoints:
                endpoint_name = endpoint['name']
                endpoint_path = endpoint['path']
                method = endpoint['method']
                
                try:
                    url = f"{self.base_url}{endpoint_path}"
                    start_time = time.time()
                    
                    if method == 'GET':
                        response = requests.get(url, timeout=10)
                    elif method == 'POST':
                        # 对于POST请求，发送最小化测试数据
                        test_data = {'test': 'true'}
                        response = requests.post(url, json=test_data, timeout=10)
                    
                    response_time = (time.time() - start_time) * 1000  # 转换为毫秒
                    
                    api_details[endpoint_name] = {
                        'status': 'accessible',
                        'url': url,
                        'method': method,
                        'status_code': response.status_code,
                        'response_time_ms': round(response_time, 2),
                        'check_time': datetime.now().isoformat()
                    }
                    
                    # 检查HTTP状态码
                    if response.status_code >= 400:
                        all_accessible = False
                        error_msg = f"API接口 {endpoint_name} 返回错误状态码: {response.status_code}"
                        result['errors'].append(error_msg)
                        logger.warning(error_msg)
                    
                    logger.debug(f"API接口 {endpoint_name} 访问正常，响应时间: {response_time:.2f}ms")
                    
                except requests.exceptions.Timeout:
                    api_details[endpoint_name] = {
                        'status': 'timeout',
                        'url': url,
                        'method': method,
                        'check_time': datetime.now().isoformat(),
                        'error': '请求超时'
                    }
                    all_accessible = False
                    error_msg = f"API接口 {endpoint_name} 请求超时"
                    result['errors'].append(error_msg)
                    logger.warning(error_msg)
                except requests.exceptions.ConnectionError:
                    api_details[endpoint_name] = {
                        'status': 'connection_error',
                        'url': url,
                        'method': method,
                        'check_time': datetime.now().isoformat(),
                        'error': '连接失败'
                    }
                    all_accessible = False
                    error_msg = f"API接口 {endpoint_name} 连接失败"
                    result['errors'].append(error_msg)
                    logger.warning(error_msg)
                except Exception as e:
                    api_details[endpoint_name] = {
                        'status': 'error',
                        'url': url,
                        'method': method,
                        'check_time': datetime.now().isoformat(),
                        'error': str(e)
                    }
                    all_accessible = False
                    error_msg = f"访问API接口 {endpoint_name} 失败: {e}"
                    result['errors'].append(error_msg)
                    logger.error(error_msg)
            
            result['details'] = api_details
            
            if all_accessible:
                result['status'] = 'passed'
                result['score'] = 100
                logger.info("所有API接口可正常访问")
            else:
                result['status'] = 'failed'
                # 计算得分：每个接口16.67分
                accessible_count = sum(1 for api in api_details.values() if api.get('status') == 'accessible')
                result['score'] = round(accessible_count * 16.67, 2)
                logger.warning(f"部分API接口不可访问，得分: {result['score']}")
            
        except Exception as e:
            result['status'] = 'error'
            result['score'] = 0
            result['errors'].append(f"验证API接口可访问性时发生异常: {e}")
            logger.error(f"验证API接口可访问性失败: {e}")
        
        return result
    
    def verify_plugin_framework(self) -> Dict[str, Any]:
        """验证插件框架功能"""
        result = {
            'status': 'pending',
            'score': 0,
            'details': {},
            'errors': []
        }
        
        try:
            # 尝试导入插件框架模块
            import sys
            plugin_framework_path = self.app_dir / "src" / "plugin_framework"
            
            if not plugin_framework_path.exists():
                result['status'] = 'failed'
                result['score'] = 0
                result['errors'].append(f"插件框架目录不存在: {plugin_framework_path}")
                logger.error(f"插件框架目录不存在: {plugin_framework_path}")
                return result
            
            # 添加路径到sys.path
            sys.path.insert(0, str(self.app_dir / "src"))
            
            try:
                # 尝试导入PluginRegistry
                from plugin_framework.plugin_registry import PluginRegistry
                
                # 创建实例
                registry = PluginRegistry()
                
                # 扫描插件
                plugins = registry.scan_plugins()
                
                plugin_details = {
                    'status': 'loaded',
                    'registry_class': 'PluginRegistry',
                    'plugins_found': list(plugins.keys()),
                    'total_plugins': len(plugins),
                    'check_time': datetime.now().isoformat()
                }
                
                result['details'] = plugin_details
                
                # 检查是否找到预期的插件
                expected_plugins = [
                    'math_sujiao_v1.0.0',
                    'chinese_sujiao_v1.0.0', 
                    'english_sujiao_v1.0.0',
                    'science_sujiao_v1.0.0',
                    'history_sujiao_v1.0.0'
                ]
                
                found_expected = sum(1 for plugin in expected_plugins if plugin in plugins)
                
                if found_expected >= 3:
                    result['status'] = 'passed'
                    result['score'] = 100
                    logger.info(f"插件框架功能正常，发现 {len(plugins)} 个插件")
                else:
                    result['status'] = 'failed'
                    result['score'] = found_expected * 20  # 每个预期插件20分
                    error_msg = f"插件框架功能不完整，仅发现 {found_expected}/5 个预期插件"
                    result['errors'].append(error_msg)
                    logger.warning(error_msg)
                
            except ImportError as e:
                result['status'] = 'failed'
                result['score'] = 0
                error_msg = f"导入插件框架模块失败: {e}"
                result['errors'].append(error_msg)
                logger.error(error_msg)
            except Exception as e:
                result['status'] = 'failed'
                result['score'] = 0
                error_msg = f"插件框架功能验证失败: {e}"
                result['errors'].append(error_msg)
                logger.error(error_msg)
            
        except Exception as e:
            result['status'] = 'error'
            result['score'] = 0
            result['errors'].append(f"验证插件框架功能时发生异常: {e}")
            logger.error(f"验证插件框架功能失败: {e}")
        
        return result
    
    def verify_core_teaching_functions(self) -> Dict[str, Any]:
        """验证核心教学功能"""
        result = {
            'status': 'pending',
            'score': 0,
            'details': {},
            'errors': []
        }
        
        try:
            # 尝试测试核心教学功能
            import sys
            sys.path.insert(0, str(self.app_dir / "src"))
            
            test_results = []
            all_passed = True
            
            # 1. 测试英语单词学习功能
            try:
                from 英语单词学习Agent.irt_word_agent import IRTWordAgent
                agent = IRTWordAgent()
                
                # 测试单词提取功能
                vocab = agent.extract_vocabulary("Butterfly Life Cycle")
                
                test_results.append({
                    'function': '英语单词提取',
                    'status': 'passed',
                    'details': f"提取到 {len(vocab.get('vocabulary', []))} 个单词"
                })
                
            except Exception as e:
                all_passed = False
                test_results.append({
                    'function': '英语单词提取',
                    'status': 'failed',
                    'error': str(e)
                })
            
            # 2. 测试数学错题诊断功能
            try:
                from 数学错题诊断引擎.math_diagnostic_engine import MathDiagnosticEngine
                engine = MathDiagnosticEngine()
                
                # 测试诊断报告生成
                report = engine.generate_diagnostic_report("分数加减法", "五年级")
                
                test_results.append({
                    'function': '数学错题诊断',
                    'status': 'passed',
                    'details': '诊断报告生成成功'
                })
                
            except Exception as e:
                all_passed = False
                test_results.append({
                    'function': '数学错题诊断',
                    'status': 'failed',
                    'error': str(e)
                })
            
            # 3. 测试语文阅读理解功能
            try:
                from 语文阅读理解引擎.reading_comprehension_engine import ReadingComprehensionEngine
                engine = ReadingComprehensionEngine()
                
                # 测试题目生成
                questions = engine.generate_questions("小王子节选", "四年级", 5)
                
                test_results.append({
                    'function': '语文阅读理解',
                    'status': 'passed',
                    'details': f"生成 {len(questions)} 个问题"
                })
                
            except Exception as e:
                all_passed = False
                test_results.append({
                    'function': '语文阅读理解',
                    'status': 'failed',
                    'error': str(e)
                })
            
            result['details'] = {
                'test_results': test_results,
                'total_tests': len(test_results),
                'passed_tests': sum(1 for t in test_results if t.get('status') == 'passed'),
                'check_time': datetime.now().isoformat()
            }
            
            if all_passed:
                result['status'] = 'passed'
                result['score'] = 100
                logger.info("所有核心教学功能测试通过")
            else:
                result['status'] = 'failed'
                passed_count = sum(1 for t in test_results if t.get('status') == 'passed')
                result['score'] = round(passed_count / len(test_results) * 100, 2)
                error_msg = f"核心教学功能部分失败，通过率: {passed_count}/{len(test_results)}"
                result['errors'].append(error_msg)
                logger.warning(error_msg)
            
        except Exception as e:
            result['status'] = 'error'
            result['score'] = 0
            result['errors'].append(f"验证核心教学功能时发生异常: {e}")
            logger.error(f"验证核心教学功能失败: {e}")
        
        return result
    
    def verify_cross_disciplinary_functions(self) -> Dict[str, Any]:
        """验证跨学科协同功能"""
        result = {
            'status': 'pending',
            'score': 0,
            'details': {},
            'errors': []
        }
        
        try:
            import sys
            sys.path.insert(0, str(self.app_dir / "src"))
            
            test_results = []
            all_passed = True
            
            # 1. 测试跨学科协同引擎
            try:
                from 多学科协同.cross_disciplinary_engine import CrossDisciplinaryEngine
                engine = CrossDisciplinaryEngine()
                
                # 测试诊断报告生成
                report = engine.generate_diagnostic_report(
                    subject="数学",
                    grade="五年级",
                    student_id="test_student"
                )
                
                test_results.append({
                    'function': '跨学科诊断报告',
                    'status': 'passed',
                    'details': '跨学科诊断报告生成成功'
                })
                
            except Exception as e:
                all_passed = False
                test_results.append({
                    'function': '跨学科诊断报告',
                    'status': 'failed',
                    'error': str(e)
                })
            
            # 2. 测试多模态学情分析
            try:
                from 多模态学情分析引擎.multimodal_learning_analyzer import MultimodalLearningAnalyzer
                analyzer = MultimodalLearningAnalyzer()
                
                # 测试分析功能
                analysis = analyzer.analyze_reading_session({
                    "text": "测试文本",
                    "duration": 300
                })
                
                test_results.append({
                    'function': '多模态学情分析',
                    'status': 'passed',
                    'details': '学情分析功能正常'
                })
                
            except Exception as e:
                all_passed = False
                test_results.append({
                    'function': '多模态学情分析',
                    'status': 'failed',
                    'error': str(e)
                })
            
            result['details'] = {
                'test_results': test_results,
                'total_tests': len(test_results),
                'passed_tests': sum(1 for t in test_results if t.get('status') == 'passed'),
                'check_time': datetime.now().isoformat()
            }
            
            if all_passed:
                result['status'] = 'passed'
                result['score'] = 100
                logger.info("所有跨学科协同功能测试通过")
            else:
                result['status'] = 'failed'
                passed_count = sum(1 for t in test_results if t.get('status') == 'passed')
                result['score'] = round(passed_count / len(test_results) * 100, 2)
                error_msg = f"跨学科协同功能部分失败，通过率: {passed_count}/{len(test_results)}"
                result['errors'].append(error_msg)
                logger.warning(error_msg)
            
        except Exception as e:
            result['status'] = 'error'
            result['score'] = 0
            result['errors'].append(f"验证跨学科协同功能时发生异常: {e}")
            logger.error(f"验证跨学科协同功能失败: {e}")
        
        return result
    
    def run_verification(self) -> Dict[str, Any]:
        """执行完整的部署验证"""
        logger.info("开始部署就绪验证...")
        
        timestamp = datetime.now()
        verification_results = {}
        
        # 执行所有验证项
        for item in self.verification_items:
            item_id = item['id']
            item_name = item['name']
            
            logger.info(f"验证项: {item_name}")
            
            # 根据ID调用对应的验证方法
            if item_id == 'system_services':
                result = self.verify_system_services()
            elif item_id == 'database_connectibility':
                result = self.verify_database_connectivity()
            elif item_id == 'api_accessibility':
                result = self.verify_api_accessibility()
            elif item_id == 'plugin_framework':
                result = self.verify_plugin_framework()
            elif item_id == 'core_teaching_functions':
                result = self.verify_core_teaching_functions()
            elif item_id == 'cross_disciplinary_functions':
                result = self.verify_cross_disciplinary_functions()
            else:
                result = {
                    'status': 'skipped',
                    'score': 0,
                    'details': {'reason': '未知的验证项'},
                    'errors': [f'未知验证项: {item_id}']
                }
            
            verification_results[item_id] = {
                'name': item_name,
                'weight': item['weight'],
                'result': result
            }
        
        # 计算总体得分
        total_score = 0
        total_weight = 0
        passed_items = []
        failed_items = []
        
        for item_id, item_data in verification_results.items():
            weight = item_data['weight']
            score = item_data['result']['score']
            
            total_score += score * weight
            total_weight += weight
            
            if item_data['result']['status'] == 'passed':
                passed_items.append(item_data['name'])
            else:
                failed_items.append(item_data['name'])
        
        overall_score = round(total_score / total_weight, 2) if total_weight > 0 else 0
        overall_status = 'passed' if overall_score >= 80 else 'failed'
        
        # 汇总报告
        report = {
            'metadata': {
                'verification_timestamp': timestamp.isoformat(),
                'system_base_url': self.base_url,
                'app_directory': str(self.app_dir),
                'report_id': f"deployment_verification_{timestamp.strftime('%Y%m%d_%H%M%S')}"
            },
            'verification_results': verification_results,
            'summary': {
                'overall_score': overall_score,
                'overall_status': overall_status,
                'passed_items': passed_items,
                'failed_items': failed_items,
                'total_items': len(verification_results),
                'passed_count': len(passed_items),
                'failed_count': len(failed_items)
            }
        }
        
        # 保存报告
        self._save_verification_report(report)
        
        logger.info(f"部署就绪验证完成，总体得分: {overall_score}")
        
        return report
    
    def _save_verification_report(self, report: Dict[str, Any]) -> None:
        """保存验证报告"""
        try:
            timestamp = datetime.fromisoformat(report['metadata']['verification_timestamp'])
            report_date = timestamp.strftime("%Y%m%d_%H%M%S")
            
            # 保存JSON报告
            json_file = self.report_dir / f"deployment_verification_{report_date}.json"
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            
            # 生成Markdown报告
            md_file = self.report_dir / f"deployment_verification_{report_date}.md"
            self._generate_markdown_report(report, md_file)
            
            logger.info(f"验证报告已保存: {json_file}")
            
        except Exception as e:
            logger.error(f"保存验证报告失败: {e}")
    
    def _generate_markdown_report(self, report: Dict[str, Any], output_file: Path) -> None:
        """生成Markdown格式的验证报告"""
        try:
            metadata = report['metadata']
            results = report['verification_results']
            summary = report['summary']
            
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(f"# 智能伴学系统部署就绪验证报告\n\n")
                f.write(f"**验证时间**: {metadata['verification_timestamp']}\n")
                f.write(f"**系统URL**: {metadata['system_base_url']}\n")
                f.write(f"**应用目录**: {metadata['app_directory']}\n")
                f.write(f"**报告ID**: {metadata['report_id']}\n\n")
                
                f.write("## 执行摘要\n\n")
                f.write(f"| 评估维度 | 得分 | 状态 |\n")
                f.write(f"|----------|------|------|\n")
                f.write(f"| 总体得分 | {summary['overall_score']} | {'✅ 通过' if summary['overall_status'] == 'passed' else '❌ 未通过'} |\n")
                f.write(f"| 通过项数 | {summary['passed_count']}/{summary['total_items']} | - |\n")
                f.write(f"| 失败项数 | {summary['failed_count']}/{summary['total_items']} | - |\n")
                
                f.write(f"\n**总体结论**: ")
                if summary['overall_status'] == 'passed':
                    f.write(f"✅ 系统部署就绪，可以投入使用。")
                else:
                    f.write(f"❌ 系统部署存在问题，需要修复后才能投入使用。")
                f.write(f"\n\n")
                
                f.write("## 详细验证结果\n\n")
                
                for item_id, item_data in results.items():
                    item_name = item_data['name']
                    item_result = item_data['result']
                    
                    f.write(f"### {item_name}\n\n")
                    f.write(f"- **状态**: {item_result['status']}\n")
                    f.write(f"- **得分**: {item_result['score']}/100\n")
                    f.write(f"- **权重**: {item_data['weight']*100:.0f}%\n")
                    
                    if item_result['errors']:
                        f.write(f"\n**错误信息**:\n")
                        for error in item_result['errors']:
                            f.write(f"  - {error}\n")
                    
                    f.write("\n")
                
                f.write("## 建议与行动计划\n\n")
                
                if summary['overall_status'] == 'passed':
                    f.write("✅ **所有验证项已通过**，建议按以下步骤进行：\n")
                    f.write("1. 启动系统监控，确保服务持续稳定运行\n")
                    f.write("2. 通知试点学校开始使用系统\n")
                    f.write("3. 定期收集用户反馈，持续优化系统功能\n")
                else:
                    f.write("❌ **存在未通过的验证项**，建议按以下优先级进行修复：\n")
                    
                    # 根据失败项给出具体建议
                    for item_id, item_data in results.items():
                        if item_data['result']['status'] != 'passed':
                            item_name = item_data['name']
                            weight = item_data['weight']
                            
                            if item_id == 'system_services':
                                f.write(f"1. **高优先级**: 修复系统服务问题，确保所有必需服务正常运行\n")
                            elif item_id == 'database_connectivity':
                                f.write(f"2. **高优先级**: 修复数据库连接问题，确保数据存储和访问正常\n")
                            elif item_id == 'api_accessibility':
                                f.write(f"3. **中优先级**: 修复API接口问题，确保所有核心接口可访问\n")
                            elif item_id == 'plugin_framework':
                                f.write(f"4. **中优先级**: 修复插件框架问题，确保插件能正常加载和管理\n")
                            elif item_id == 'core_teaching_functions':
                                f.write(f"5. **高优先级**: 修复核心教学功能问题，确保语数外教学功能可用\n")
                            elif item_id == 'cross_disciplinary_functions':
                                f.write(f"6. **中优先级**: 修复跨学科协同功能问题，确保多学科教学功能正常\n")
                    
                    f.write(f"\n**时间建议**: 高优先级问题应在24小时内修复，中优先级问题应在3天内修复。\n")
                
                f.write("\n---\n\n")
                f.write("*报告生成: 智能伴学系统部署验证工具*\n")
                f.write("*验证工具版本: 1.0.0*\n")
            
            logger.info(f"Markdown报告已生成: {output_file}")
            
        except Exception as e:
            logger.error(f"生成Markdown报告失败: {e}")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='智能伴学系统部署就绪验证工具')
    parser.add_argument('--base-url', default='http://localhost:8080', help='系统基础URL')
    parser.add_argument('--system-db', default='data/system.db', help='系统数据库路径')
    parser.add_argument('--app-dir', default='/opt/smart-learning', help='应用目录路径')
    parser.add_argument('--output-dir', default='outputs/部署验证', help='输出目录')
    
    args = parser.parse_args()
    
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(0)
    
    # 初始化验证器
    verifier = DeploymentVerifier(
        base_url=args.base_url,
        system_db_path=args.system_db,
        app_dir=args.app_dir
    )
    
    try:
        # 执行验证
        report = verifier.run_verification()
        
        summary = report['summary']
        
        print("="*60)
        print("部署就绪验证完成")
        print("="*60)
        
        print(f"📊 验证结果摘要:")
        print(f"   总体得分: {summary['overall_score']}/100")
        print(f"   总体状态: {'✅ 通过' if summary['overall_status'] == 'passed' else '❌ 未通过'}")
        print(f"   通过项数: {summary['passed_count']}/{summary['total_items']}")
        print(f"   失败项数: {summary['failed_count']}/{summary['total_items']}")
        
        print(f"\n📈 详细验证结果:")
        for item_id, item_data in report['verification_results'].items():
            status_icon = '✅' if item_data['result']['status'] == 'passed' else '❌'
            print(f"   {status_icon} {item_data['name']}: {item_data['result']['score']}/100")
        
        print(f"\n📁 报告文件:")
        report_dir = Path(args.output_dir)
        json_files = list(report_dir.glob(f"deployment_verification_*.json"))
        if json_files:
            latest_report = max(json_files, key=lambda x: x.stat().st_mtime)
            print(f"   JSON报告: {latest_report}")
        
        md_files = list(report_dir.glob(f"deployment_verification_*.md"))
        if md_files:
            latest_md = max(md_files, key=lambda x: x.stat().st_mtime)
            print(f"   Markdown报告: {latest_md}")
        
        print("="*60)
        
        # 根据验证结果返回退出码
        if summary['overall_status'] == 'passed':
            sys.exit(0)
        else:
            sys.exit(1)
        
    except Exception as e:
        logger.error(f"验证执行失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()