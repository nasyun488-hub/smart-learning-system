#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能伴学系统监控脚本
功能：定期检查系统核心服务状态、响应时间、资源占用情况
      生成监控报告并保存至 outputs/监控报告/ 目录
      集成异常检测和告警功能
版本：1.0.0
"""

import os
import sys
import time
import json
import subprocess
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

# 尝试导入依赖库，如未安装则尝试安装
try:
    import psutil
    import requests
    import pandas as pd
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
except ImportError as e:
    print(f"缺少依赖库: {e}，尝试安装...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "psutil", "requests", "pandas", "matplotlib"])
    import psutil
    import requests
    import pandas as pd
    import matplotlib.pyplot as plt
    from matplotlib import font_manager

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/monitor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 系统配置
class SystemConfig:
    """系统监控配置"""
    # 监控目标
    API_ENDPOINT = "http://localhost:8080/api/v1/health"
    DATABASE_CHECK = "mysql"  # 或 "sqlite"
    
    # 服务检查列表
    SERVICES = ["nginx", "supervisor", "redis", "mysql"]
    
    # 监控阈值
    CPU_THRESHOLD = 80.0  # CPU使用率阈值(%)，超过则警告
    MEMORY_THRESHOLD = 85.0  # 内存使用率阈值(%)
    DISK_THRESHOLD = 90.0  # 磁盘使用率阈值(%)
    RESPONSE_TIME_THRESHOLD = 2.0  # API响应时间阈值(秒)
    
    # 报告配置
    REPORT_DIR = Path("outputs/监控报告")
    REPORT_RETENTION_DAYS = 30  # 报告保留天数
    
    # 告警配置
    ALERT_ENABLED = True
    ALERT_COOLDOWN_MINUTES = 30  # 相同告警冷却时间
    ALERT_HISTORY_FILE = "logs/alert_history.json"

class SystemMonitor:
    """系统监控主类"""
    
    def __init__(self, config: SystemConfig = None):
        self.config = config or SystemConfig()
        self.alert_history = self._load_alert_history()
        self._ensure_directories()
        self._setup_matplotlib_font()
    
    def _ensure_directories(self) -> None:
        """确保必要的目录存在"""
        self.config.REPORT_DIR.mkdir(parents=True, exist_ok=True)
        Path("logs").mkdir(parents=True, exist_ok=True)
    
    def _setup_matplotlib_font(self) -> None:
        """设置matplotlib中文字体"""
        try:
            plt.rcParams['font.sans-serif'] = ['Noto Sans CJK JP']
            plt.rcParams['axes.unicode_minus'] = False
            logger.info("Matplotlib字体设置成功")
        except Exception as e:
            logger.warning(f"设置中文字体失败: {e}")
    
    def _load_alert_history(self) -> Dict:
        """加载告警历史"""
        history_file = self.config.ALERT_HISTORY_FILE
        if os.path.exists(history_file):
            try:
                with open(history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"加载告警历史失败: {e}")
        return {}
    
    def _save_alert_history(self) -> None:
        """保存告警历史"""
        try:
            with open(self.config.ALERT_HISTORY_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.alert_history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"保存告警历史失败: {e}")
    
    def check_system_resources(self) -> Dict[str, Any]:
        """检查系统资源使用情况"""
        metrics = {}
        
        try:
            # CPU使用率
            cpu_percent = psutil.cpu_percent(interval=1)
            metrics['cpu_percent'] = cpu_percent
            metrics['cpu_alert'] = cpu_percent > self.config.CPU_THRESHOLD
            
            # 内存使用率
            memory = psutil.virtual_memory()
            metrics['memory_percent'] = memory.percent
            metrics['memory_used_gb'] = memory.used / (1024**3)
            metrics['memory_total_gb'] = memory.total / (1024**3)
            metrics['memory_alert'] = memory.percent > self.config.MEMORY_THRESHOLD
            
            # 磁盘使用率
            disk = psutil.disk_usage('/')
            metrics['disk_percent'] = disk.percent
            metrics['disk_used_gb'] = disk.used / (1024**3)
            metrics['disk_total_gb'] = disk.total / (1024**3)
            metrics['disk_alert'] = disk.percent > self.config.DISK_THRESHOLD
            
            # 系统负载 (Linux)
            if hasattr(os, 'getloadavg'):
                load_avg = os.getloadavg()
                metrics['load_1min'], metrics['load_5min'], metrics['load_15min'] = load_avg
            
            # 网络连接数
            net_connections = len(psutil.net_connections())
            metrics['net_connections'] = net_connections
            
            logger.info(f"系统资源检查完成: CPU={cpu_percent}%, 内存={memory.percent}%, 磁盘={disk.percent}%")
            
        except Exception as e:
            logger.error(f"检查系统资源失败: {e}")
            metrics['error'] = str(e)
        
        return metrics
    
    def check_service_status(self) -> Dict[str, Any]:
        """检查核心服务状态"""
        service_status = {}
        
        for service in self.config.SERVICES:
            try:
                # 检查服务是否运行 (systemd)
                result = subprocess.run(
                    ['systemctl', 'is-active', service],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                
                is_active = result.stdout.strip() == 'active'
                service_status[service] = {
                    'status': 'running' if is_active else 'stopped',
                    'active': is_active,
                    'check_time': datetime.now().isoformat()
                }
                
                if not is_active:
                    logger.warning(f"服务 {service} 未运行")
                    
            except subprocess.TimeoutExpired:
                service_status[service] = {
                    'status': 'timeout',
                    'active': False,
                    'check_time': datetime.now().isoformat()
                }
                logger.warning(f"检查服务 {service} 超时")
            except Exception as e:
                service_status[service] = {
                    'status': 'error',
                    'active': False,
                    'error': str(e),
                    'check_time': datetime.now().isoformat()
                }
                logger.error(f"检查服务 {service} 失败: {e}")
        
        return service_status
    
    def check_api_health(self) -> Dict[str, Any]:
        """检查API接口健康和响应时间"""
        api_metrics = {}
        
        try:
            start_time = time.time()
            response = requests.get(
                self.config.API_ENDPOINT,
                timeout=10,
                headers={'User-Agent': 'SmartLearningMonitor/1.0'}
            )
            response_time = time.time() - start_time
            
            api_metrics['response_time'] = response_time
            api_metrics['response_time_alert'] = response_time > self.config.RESPONSE_TIME_THRESHOLD
            
            if response.status_code == 200:
                api_metrics['status'] = 'healthy'
                api_metrics['status_code'] = 200
                
                try:
                    data = response.json()
                    api_metrics['data'] = data
                except:
                    api_metrics['data'] = response.text
            else:
                api_metrics['status'] = 'unhealthy'
                api_metrics['status_code'] = response.status_code
                api_metrics['error'] = f"HTTP {response.status_code}"
                logger.warning(f"API接口异常: HTTP {response.status_code}")
                
            logger.info(f"API健康检查完成: 响应时间={response_time:.3f}秒, 状态={api_metrics.get('status')}")
            
        except requests.exceptions.Timeout:
            api_metrics['status'] = 'timeout'
            api_metrics['error'] = '请求超时'
            api_metrics['response_time'] = None
            logger.warning("API接口请求超时")
        except requests.exceptions.ConnectionError:
            api_metrics['status'] = 'connection_error'
            api_metrics['error'] = '连接失败'
            api_metrics['response_time'] = None
            logger.warning("API接口连接失败")
        except Exception as e:
            api_metrics['status'] = 'error'
            api_metrics['error'] = str(e)
            api_metrics['response_time'] = None
            logger.error(f"API健康检查失败: {e}")
        
        return api_metrics
    
    def check_database_status(self) -> Dict[str, Any]:
        """检查数据库状态"""
        db_metrics = {}
        
        if self.config.DATABASE_CHECK == "mysql":
            try:
                # 检查MySQL连接
                result = subprocess.run(
                    ['mysqladmin', 'ping'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                
                db_metrics['status'] = 'healthy' if 'alive' in result.stdout else 'unhealthy'
                db_metrics['check_time'] = datetime.now().isoformat()
                
                if db_metrics['status'] != 'healthy':
                    logger.warning("数据库连接异常")
                    
            except Exception as e:
                db_metrics['status'] = 'error'
                db_metrics['error'] = str(e)
                logger.error(f"数据库检查失败: {e}")
        
        elif self.config.DATABASE_CHECK == "sqlite":
            # 检查SQLite数据库文件
            db_file = "data/system.db"
            if os.path.exists(db_file):
                file_size = os.path.getsize(db_file)
                db_metrics['status'] = 'healthy'
                db_metrics['file_size_mb'] = file_size / (1024*1024)
                db_metrics['last_modified'] = datetime.fromtimestamp(
                    os.path.getmtime(db_file)
                ).isoformat()
            else:
                db_metrics['status'] = 'missing'
                logger.warning("SQLite数据库文件不存在")
        
        return db_metrics
    
    def generate_alert(self, alert_type: str, message: str, severity: str = "warning") -> None:
        """生成告警"""
        if not self.config.ALERT_ENABLED:
            return
        
        alert_key = f"{alert_type}_{severity}"
        current_time = datetime.now()
        
        # 检查冷却时间
        if alert_key in self.alert_history:
            last_alert_time = datetime.fromisoformat(self.alert_history[alert_key]['timestamp'])
            cooldown = timedelta(minutes=self.config.ALERT_COOLDOWN_MINUTES)
            
            if current_time - last_alert_time < cooldown:
                logger.debug(f"告警 {alert_key} 仍在冷却期，跳过")
                return
        
        # 记录新告警
        alert_data = {
            'type': alert_type,
            'message': message,
            'severity': severity,
            'timestamp': current_time.isoformat()
        }
        
        self.alert_history[alert_key] = alert_data
        self._save_alert_history()
        
        # 输出告警信息
        alert_msg = f"[{severity.upper()}] {alert_type}: {message}"
        if severity == "critical":
            logger.critical(alert_msg)
        elif severity == "warning":
            logger.warning(alert_msg)
        else:
            logger.info(alert_msg)
    
    def collect_all_metrics(self) -> Dict[str, Any]:
        """收集所有监控指标"""
        timestamp = datetime.now()
        metrics = {
            'timestamp': timestamp.isoformat(),
            'system_resources': self.check_system_resources(),
            'service_status': self.check_service_status(),
            'api_health': self.check_api_health(),
            'database_status': self.check_database_status()
        }
        
        # 生成告警
        self._generate_alerts_from_metrics(metrics)
        
        return metrics
    
    def _generate_alerts_from_metrics(self, metrics: Dict[str, Any]) -> None:
        """根据指标生成告警"""
        # CPU告警
        cpu_percent = metrics['system_resources'].get('cpu_percent')
        if cpu_percent and cpu_percent > self.config.CPU_THRESHOLD:
            self.generate_alert(
                'high_cpu_usage',
                f"CPU使用率过高: {cpu_percent}% (阈值: {self.config.CPU_THRESHOLD}%)",
                'warning'
            )
        
        # 内存告警
        memory_percent = metrics['system_resources'].get('memory_percent')
        if memory_percent and memory_percent > self.config.MEMORY_THRESHOLD:
            self.generate_alert(
                'high_memory_usage',
                f"内存使用率过高: {memory_percent}% (阈值: {self.config.MEMORY_THRESHOLD}%)",
                'warning'
            )
        
        # 磁盘告警
        disk_percent = metrics['system_resources'].get('disk_percent')
        if disk_percent and disk_percent > self.config.DISK_THRESHOLD:
            self.generate_alert(
                'high_disk_usage',
                f"磁盘使用率过高: {disk_percent}% (阈值: {self.config.DISK_THRESHOLD}%)",
                'critical'
            )
        
        # API响应时间告警
        response_time = metrics['api_health'].get('response_time')
        if response_time and response_time > self.config.RESPONSE_TIME_THRESHOLD:
            self.generate_alert(
                'slow_api_response',
                f"API响应时间过长: {response_time:.3f}秒 (阈值: {self.config.RESPONSE_TIME_THRESHOLD}秒)",
                'warning'
            )
        
        # 服务状态告警
        for service, status in metrics['service_status'].items():
            if not status.get('active', False):
                self.generate_alert(
                    f'service_{service}_down',
                    f"服务 {service} 未运行",
                    'critical'
                )
    
    def generate_monitoring_report(self, metrics: Dict[str, Any]) -> Path:
        """生成监控报告"""
        timestamp = datetime.fromisoformat(metrics['timestamp'])
        report_date = timestamp.strftime("%Y%m%d_%H%M%S")
        report_file = self.config.REPORT_DIR / f"monitoring_report_{report_date}.json"
        
        # 保存原始指标数据
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(metrics, f, indent=2, ensure_ascii=False)
        
        # 生成可视化图表
        chart_file = self._generate_monitoring_charts(metrics, report_date)
        
        # 生成摘要报告
        summary_file = self._generate_summary_report(metrics, report_date)
        
        logger.info(f"监控报告已生成: {report_file}")
        
        return report_file
    
    def _generate_monitoring_charts(self, metrics: Dict[str, Any], report_date: str) -> Path:
        """生成监控图表"""
        chart_dir = self.config.REPORT_DIR / "charts"
        chart_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            # 准备数据
            data = {
                'CPU使用率 (%)': [metrics['system_resources'].get('cpu_percent', 0)],
                '内存使用率 (%)': [metrics['system_resources'].get('memory_percent', 0)],
                '磁盘使用率 (%)': [metrics['system_resources'].get('disk_percent', 0)]
            }
            
            df = pd.DataFrame(data)
            
            # 创建柱状图
            fig, ax = plt.subplots(figsize=(10, 6))
            df.plot(kind='bar', ax=ax)
            ax.set_title(f"系统资源使用率监控 - {report_date}")
            ax.set_ylabel("使用率 (%)")
            ax.set_xlabel("资源类型")
            ax.set_ylim(0, 100)
            ax.grid(True, alpha=0.3)
            
            # 添加阈值线
            ax.axhline(y=self.config.CPU_THRESHOLD, color='orange', linestyle='--', alpha=0.7, label=f'CPU阈值 ({self.config.CPU_THRESHOLD}%)')
            ax.axhline(y=self.config.MEMORY_THRESHOLD, color='red', linestyle='--', alpha=0.7, label=f'内存阈值 ({self.config.MEMORY_THRESHOLD}%)')
            ax.axhline(y=self.config.DISK_THRESHOLD, color='darkred', linestyle='--', alpha=0.7, label=f'磁盘阈值 ({self.config.DISK_THRESHOLD}%)')
            
            ax.legend()
            plt.tight_layout()
            
            chart_file = chart_dir / f"resources_chart_{report_date}.png"
            plt.savefig(chart_file, dpi=150)
            plt.close()
            
            logger.info(f"监控图表已生成: {chart_file}")
            return chart_file
            
        except Exception as e:
            logger.error(f"生成监控图表失败: {e}")
            return None
    
    def _generate_summary_report(self, metrics: Dict[str, Any], report_date: str) -> Path:
        """生成监控摘要报告"""
        summary_file = self.config.REPORT_DIR / f"summary_report_{report_date}.md"
        
        timestamp = datetime.fromisoformat(metrics['timestamp'])
        system_res = metrics['system_resources']
        api_health = metrics['api_health']
        
        # 计算服务状态
        running_services = sum(1 for s in metrics['service_status'].values() if s.get('active', False))
        total_services = len(metrics['service_status'])
        
        # 生成Markdown报告
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write(f"# 智能伴学系统监控摘要报告\n\n")
            f.write(f"**报告时间**: {timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"**报告ID**: {report_date}\n\n")
            
            f.write("## 1. 系统资源概览\n\n")
            f.write("| 指标 | 当前值 | 状态 |\n")
            f.write("|------|--------|------|\n")
            
            cpu_status = "⚠ 警告" if system_res.get('cpu_alert') else "✓ 正常"
            f.write(f"| CPU使用率 | {system_res.get('cpu_percent', 'N/A')}% | {cpu_status} |\n")
            
            mem_status = "⚠ 警告" if system_res.get('memory_alert') else "✓ 正常"
            f.write(f"| 内存使用率 | {system_res.get('memory_percent', 'N/A')}% | {mem_status} |\n")
            
            disk_status = "⚠ 警告" if system_res.get('disk_alert') else "✓ 正常"
            f.write(f"| 磁盘使用率 | {system_res.get('disk_percent', 'N/A')}% | {disk_status} |\n")
            
            if system_res.get('load_1min'):
                f.write(f"| 1分钟负载 | {system_res.get('load_1min', 'N/A')} | - |\n")
            
            f.write("\n")
            
            f.write("## 2. 服务状态\n\n")
            f.write("| 服务名称 | 状态 | 检查时间 |\n")
            f.write("|----------|------|----------|\n")
            
            for service, status in metrics['service_status'].items():
                service_status = "✓ 运行中" if status.get('active') else "✗ 停止"
                f.write(f"| {service} | {service_status} | {status.get('check_time', 'N/A')} |\n")
            
            f.write(f"\n**服务运行率**: {running_services}/{total_services} ({running_services/total_services*100:.1f}%)\n\n")
            
            f.write("## 3. API接口健康\n\n")
            f.write(f"- **状态**: {api_health.get('status', 'unknown')}\n")
            f.write(f"- **响应时间**: {api_health.get('response_time', 'N/A'):.3f} 秒\n")
            
            if api_health.get('response_time_alert'):
                f.write("- **响应时间状态**: ⚠ 超过阈值\n")
            else:
                f.write("- **响应时间状态**: ✓ 正常\n")
            
            if api_health.get('status_code'):
                f.write(f"- **HTTP状态码**: {api_health.get('status_code')}\n")
            
            f.write("\n")
            
            f.write("## 4. 告警汇总\n\n")
            
            # 检查是否有告警
            alerts = []
            if system_res.get('cpu_alert'):
                alerts.append(f"CPU使用率过高 ({system_res.get('cpu_percent')}%)")
            if system_res.get('memory_alert'):
                alerts.append(f"内存使用率过高 ({system_res.get('memory_percent')}%)")
            if system_res.get('disk_alert'):
                alerts.append(f"磁盘使用率过高 ({system_res.get('disk_percent')}%)")
            if api_health.get('response_time_alert'):
                alerts.append(f"API响应时间过长 ({api_health.get('response_time'):.3f}秒)")
            
            if alerts:
                f.write("**当前告警**:\n")
                for alert in alerts:
                    f.write(f"- {alert}\n")
            else:
                f.write("**无告警** - 所有系统指标正常\n")
            
            f.write("\n")
            
            f.write("## 5. 建议与行动项\n\n")
            
            if system_res.get('disk_alert'):
                f.write("1. **紧急**: 磁盘空间不足，请立即清理或扩容\n")
            if running_services < total_services:
                f.write(f"2. **高优先级**: {total_services - running_services} 个服务未运行，请检查服务状态\n")
            if api_health.get('status') != 'healthy':
                f.write("3. **高优先级**: API接口异常，请检查应用服务日志\n")
            
            if not any([system_res.get('disk_alert'), running_services < total_services, api_health.get('status') != 'healthy']):
                f.write("1. 系统运行正常，建议继续定期监控\n")
                f.write("2. 检查备份任务是否正常运行\n")
                f.write("3. 审核系统日志，排查潜在问题\n")
        
        logger.info(f"摘要报告已生成: {summary_file}")
        return summary_file
    
    def cleanup_old_reports(self) -> None:
        """清理旧的监控报告"""
        cutoff_date = datetime.now() - timedelta(days=self.config.REPORT_RETENTION_DAYS)
        
        try:
            for report_file in self.config.REPORT_DIR.glob("*.json"):
                # 从文件名提取时间信息
                file_time_str = report_file.stem.split('_')[-1]
                try:
                    file_time = datetime.strptime(file_time_str, "%Y%m%d_%H%M%S")
                    if file_time < cutoff_date:
                        report_file.unlink()
                        logger.info(f"清理旧报告: {report_file}")
                except ValueError:
                    # 如果文件名格式不符，跳过
                    pass
        except Exception as e:
            logger.error(f"清理旧报告失败: {e}")
    
    def run_monitoring_cycle(self) -> Dict[str, Any]:
        """执行完整的监控周期"""
        logger.info("开始监控周期...")
        
        # 收集所有指标
        metrics = self.collect_all_metrics()
        
        # 生成报告
        report_file = self.generate_monitoring_report(metrics)
        
        # 清理旧报告
        self.cleanup_old_reports()
        
        logger.info("监控周期完成")
        return metrics

def main():
    """主函数"""
    print("智能伴学系统监控脚本启动...")
    
    # 初始化监控器
    monitor = SystemMonitor()
    
    try:
        # 执行监控周期
        metrics = monitor.run_monitoring_cycle()
        
        # 打印摘要信息
        timestamp = metrics['timestamp']
        cpu_percent = metrics['system_resources'].get('cpu_percent', 'N/A')
        memory_percent = metrics['system_resources'].get('memory_percent', 'N/A')
        api_status = metrics['api_health'].get('status', 'unknown')
        
        print("\n" + "="*50)
        print("监控摘要:")
        print(f"  时间: {timestamp}")
        print(f"  CPU使用率: {cpu_percent}%")
        print(f"  内存使用率: {memory_percent}%")
        print(f"  API状态: {api_status}")
        
        # 检查服务状态
        running_services = sum(1 for s in metrics['service_status'].values() if s.get('active', False))
        total_services = len(metrics['service_status'])
        print(f"  服务运行: {running_services}/{total_services}")
        
        print("="*50)
        
    except KeyboardInterrupt:
        print("\n监控被用户中断")
        sys.exit(0)
    except Exception as e:
        logger.error(f"监控执行失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()