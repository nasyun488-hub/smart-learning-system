#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能伴学系统监控脚本单元测试
测试核心功能模块的正确性
"""

import sys
import os
import unittest
import json
from pathlib import Path
from unittest.mock import patch, MagicMock

# 添加父目录到路径，以便导入模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from monitor import SystemConfig, SystemMonitor

class TestSystemConfig(unittest.TestCase):
    """测试系统配置类"""
    
    def test_config_initialization(self):
        """测试配置初始化"""
        config = SystemConfig()
        
        # 检查配置项
        self.assertEqual(config.API_ENDPOINT, "http://localhost:8080/api/v1/health")
        self.assertEqual(config.DATABASE_CHECK, "mysql")
        self.assertIn("nginx", config.SERVICES)
        self.assertIn("supervisor", config.SERVICES)
        
        # 检查阈值
        self.assertEqual(config.CPU_THRESHOLD, 80.0)
        self.assertEqual(config.MEMORY_THRESHOLD, 85.0)
        self.assertEqual(config.DISK_THRESHOLD, 90.0)
        self.assertEqual(config.RESPONSE_TIME_THRESHOLD, 2.0)
    
    def test_report_directory(self):
        """测试报告目录配置"""
        config = SystemConfig()
        self.assertTrue(str(config.REPORT_DIR).endswith("outputs/监控报告"))

class TestSystemMonitor(unittest.TestCase):
    """测试系统监控器"""
    
    def setUp(self):
        """测试前准备"""
        self.config = SystemConfig()
        self.monitor = SystemMonitor(self.config)
    
    def test_monitor_initialization(self):
        """测试监控器初始化"""
        self.assertIsInstance(self.monitor.config, SystemConfig)
        self.assertIsInstance(self.monitor.alert_history, dict)
    
    @patch('monitor.psutil.cpu_percent')
    def test_check_system_resources_cpu(self, mock_cpu_percent):
        """测试检查系统资源（CPU）"""
        # 模拟CPU使用率
        mock_cpu_percent.return_value = 45.0
        
        metrics = self.monitor.check_system_resources()
        
        # 检查返回的数据结构
        self.assertIn('cpu_percent', metrics)
        self.assertEqual(metrics['cpu_percent'], 45.0)
        self.assertIsInstance(metrics['cpu_percent'], (int, float))
    
    @patch('monitor.psutil.virtual_memory')
    def test_check_system_resources_memory(self, mock_virtual_memory):
        """测试检查系统资源（内存）"""
        # 模拟内存使用情况
        mock_memory = MagicMock()
        mock_memory.percent = 65.0
        mock_memory.used = 4 * 1024**3  # 4GB
        mock_memory.total = 8 * 1024**3  # 8GB
        mock_virtual_memory.return_value = mock_memory
        
        metrics = self.monitor.check_system_resources()
        
        self.assertIn('memory_percent', metrics)
        self.assertEqual(metrics['memory_percent'], 65.0)
    
    @patch('monitor.subprocess.run')
    def test_check_service_status(self, mock_subprocess):
        """测试检查服务状态"""
        # 模拟子进程输出
        mock_result = MagicMock()
        mock_result.stdout = "active"
        mock_subprocess.return_value = mock_result
        
        status = self.monitor.check_service_status()
        
        self.assertIn('nginx', status)
        self.assertTrue(status['nginx']['active'])
    
    @patch('monitor.requests.get')
    def test_check_api_health_success(self, mock_get):
        """测试检查API健康（成功）"""
        # 模拟API响应
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": "healthy", "version": "5.0.0"}
        mock_get.return_value = mock_response
        
        api_metrics = self.monitor.check_api_health()
        
        self.assertEqual(api_metrics['status'], 'healthy')
        self.assertEqual(api_metrics['status_code'], 200)
    
    @patch('monitor.requests.get')
    def test_check_api_health_timeout(self, mock_get):
        """测试检查API健康（超时）"""
        # 模拟请求超时
        mock_get.side_effect = TimeoutError("请求超时")
        
        api_metrics = self.monitor.check_api_health()
        
        self.assertEqual(api_metrics['status'], 'timeout')
    
    def test_generate_alert(self):
        """测试生成告警"""
        with patch.object(self.monitor, '_save_alert_history') as mock_save:
            self.monitor.generate_alert('test_alert', '测试告警消息', 'warning')
            
            # 检查告警历史是否更新
            self.assertIn('test_alert_warning', self.monitor.alert_history)
            mock_save.assert_called_once()
    
    @patch.object(SystemMonitor, 'check_system_resources')
    @patch.object(SystemMonitor, 'check_service_status')
    @patch.object(SystemMonitor, 'check_api_health')
    def test_collect_all_metrics(self, mock_api, mock_service, mock_resources):
        """测试收集所有指标"""
        # 模拟各个检查方法返回
        mock_resources.return_value = {'cpu_percent': 45.0}
        mock_service.return_value = {'nginx': {'active': True}}
        mock_api.return_value = {'status': 'healthy'}
        
        metrics = self.monitor.collect_all_metrics()
        
        self.assertIn('system_resources', metrics)
        self.assertIn('service_status', metrics)
        self.assertIn('api_health', metrics)
        self.assertIn('timestamp', metrics)

class TestMonitoringReport(unittest.TestCase):
    """测试监控报告生成"""
    
    def setUp(self):
        self.config = SystemConfig()
        self.monitor = SystemMonitor(self.config)
    
    @patch.object(SystemMonitor, '_generate_monitoring_charts')
    @patch.object(SystemMonitor, '_generate_summary_report')
    def test_generate_monitoring_report(self, mock_summary, mock_charts):
        """测试生成监控报告"""
        # 模拟指标数据
        test_metrics = {
            'timestamp': '2026-03-03T10:30:00',
            'system_resources': {'cpu_percent': 45.0},
            'service_status': {'nginx': {'active': True}},
            'api_health': {'status': 'healthy'}
        }
        
        # 模拟方法返回
        mock_charts.return_value = Path('/tmp/test_chart.png')
        mock_summary.return_value = Path('/tmp/test_summary.md')
        
        with patch('builtins.open', unittest.mock.mock_open()) as mock_file:
            report_file = self.monitor.generate_monitoring_report(test_metrics)
            
            # 检查文件是否被打开写入
            self.assertTrue(mock_file.called)
    
    @patch.object(SystemMonitor, 'collect_all_metrics')
    def test_run_monitoring_cycle(self, mock_collect):
        """测试运行监控周期"""
        # 模拟收集的指标
        test_metrics = {
            'timestamp': '2026-03-03T10:30:00',
            'system_resources': {'cpu_percent': 45.0},
            'service_status': {'nginx': {'active': True}},
            'api_health': {'status': 'healthy'}
        }
        mock_collect.return_value = test_metrics
        
        with patch.object(self.monitor, 'generate_monitoring_report'):
            metrics = self.monitor.run_monitoring_cycle()
            
            self.assertEqual(metrics, test_metrics)

if __name__ == '__main__':
    unittest.main(verbosity=2)