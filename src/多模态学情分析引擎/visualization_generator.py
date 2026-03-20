#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
可视化报告生成模块
生成可视化学情报告：注意力曲线、情绪变化热力图，实现实时干预提醒
"""

import matplotlib.pyplot as plt
import numpy as np
import json
from datetime import datetime, timedelta
import os

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Noto Sans CJK JP']
plt.rcParams['axes.unicode_minus'] = False

class VisualizationGenerator:
    """可视化报告生成器"""
    
    def __init__(self, output_dir="outputs/多模态分析报告"):
        """初始化生成器"""
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 注意力下降阈值（触发干预）
        self.attention_drop_threshold = 0.3
        
        # 颜色映射
        self.emotion_colors = {
            '开心': '#FF6B6B',      # 红色
            '专注': '#4ECDC4',      # 青色
            '困惑': '#FFD166',      # 黄色
            '分心': '#06D6A0',      # 绿色
            '中性': '#118AB2',      # 蓝色
            '疲劳': '#073B4C'       # 深蓝
        }
    
    def generate_attention_curve(self, attention_scores, timestamps=None, student_name="学生"):
        """
        生成注意力曲线图
        
        Args:
            attention_scores: 注意力评分列表 (0-1)
            timestamps: 时间戳列表，可选
            student_name: 学生姓名
        
        Returns:
            str: 生成的文件路径
        """
        if not attention_scores:
            return None
        
        n_points = len(attention_scores)
        
        # 如果没有提供时间戳，使用序列
        if timestamps is None:
            timestamps = list(range(n_points))
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
        
        # 主曲线图
        ax1.plot(timestamps, attention_scores, 'b-o', linewidth=2, markersize=8)
        ax1.fill_between(timestamps, attention_scores, 0, alpha=0.3, color='blue')
        
        # 添加阈值线
        ax1.axhline(y=self.attention_drop_threshold, color='r', linestyle='--', linewidth=2, alpha=0.7)
        ax1.text(timestamps[0], self.attention_drop_threshold + 0.02, 
                '注意力下降阈值', color='red', fontsize=10)
        
        # 高亮低注意力区域
        low_attention_indices = [i for i, score in enumerate(attention_scores) 
                               if score < self.attention_drop_threshold]
        if low_attention_indices:
            for idx in low_attention_indices:
                ax1.scatter(timestamps[idx], attention_scores[idx], 
                          color='red', s=100, zorder=5)
        
        ax1.set_title(f'{student_name} - 学习注意力曲线', fontsize=16, fontweight='bold')
        ax1.set_xlabel('时间序列', fontsize=12)
        ax1.set_ylabel('注意力评分 (0-1)', fontsize=12)
        ax1.set_ylim(0, 1.1)
        ax1.grid(True, alpha=0.3)
        ax1.legend(['注意力变化', f'阈值 ({self.attention_drop_threshold})'], loc='upper right')
        
        # 子图：统计摘要
        stats_data = self._calculate_attention_statistics(attention_scores)
        
        # 创建统计表格
        cell_text = [
            ['平均注意力', f"{stats_data['mean']:.2f}"],
            ['中位数', f"{stats_data['median']:.2f}"],
            ['标准差', f"{stats_data['std']:.2f}"],
            ['最低值', f"{stats_data['min']:.2f}"],
            ['最高值', f"{stats_data['max']:.2f}"],
            ['低注意力时长', f"{stats_data['low_percentage']:.1%}"]
        ]
        
        ax2.axis('tight')
        ax2.axis('off')
        ax2.set_title('注意力统计摘要', fontsize=14, fontweight='bold')
        
        # 创建表格
        table = ax2.table(cellText=cell_text,
                         colLabels=['指标', '数值'],
                         cellLoc='center',
                         loc='center',
                         colColours=['#f0f0f0', '#f0f0f0'])
        
        table.auto_set_font_size(False)
        table.set_fontsize(11)
        table.scale(1, 1.8)
        
        # 调整布局
        plt.tight_layout()
        
        # 保存文件
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{student_name}_注意力曲线_{timestamp}.png"
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        return filepath
    
    def generate_emotion_heatmap(self, emotion_data, session_duration=30, student_name="学生"):
        """
        生成情绪变化热力图
        
        Args:
            emotion_data: 情绪数据列表，每个元素是包含情绪标签和强度等的字典
            session_duration: 学习会话时长（分钟）
            student_name: 学生姓名
        
        Returns:
            str: 生成的文件路径
        """
        if not emotion_data:
            return None
        
        # 创建情绪时间序列矩阵
        time_steps = min(len(emotion_data), 30)  # 最多30个时间点
        emotions = list(self.emotion_colors.keys())
        
        # 创建情绪强度矩阵
        intensity_matrix = np.zeros((len(emotions), time_steps))
        
        # 填充矩阵
        for i, data_point in enumerate(emotion_data[:time_steps]):
            emotion = data_point.get('emotion', '中性')
            intensity = data_point.get('intensity', 0.5)
            
            if emotion in emotions:
                emotion_idx = emotions.index(emotion)
                intensity_matrix[emotion_idx, i] = intensity
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))
        
        # 热力图
        im = ax1.imshow(intensity_matrix, cmap='YlOrRd', aspect='auto', interpolation='nearest')
        
        # 设置坐标轴
        ax1.set_yticks(np.arange(len(emotions)))
        ax1.set_yticklabels(emotions)
        
        # 时间轴
        time_labels = [f"{int((i * session_duration) / time_steps)}min" 
                      for i in range(time_steps)]
        ax1.set_xticks(np.arange(time_steps))
        ax1.set_xticklabels(time_labels[:time_steps], rotation=45)
        
        ax1.set_title(f'{student_name} - 学习情绪变化热力图', fontsize=16, fontweight='bold')
        ax1.set_xlabel('学习时间', fontsize=12)
        ax1.set_ylabel('情绪状态', fontsize=12)
        
        # 添加颜色条
        cbar = plt.colorbar(im, ax=ax1)
        cbar.set_label('情绪强度', fontsize=12)
        
        # 情绪饼图：总体情绪分布
        emotion_counts = {}
        for data_point in emotion_data:
            emotion = data_point.get('emotion', '中性')
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        # 计算百分比
        total = sum(emotion_counts.values())
        labels = []
        sizes = []
        colors = []
        
        for emotion, count in emotion_counts.items():
            if emotion in self.emotion_colors and count > 0:
                percentage = count / total
                if percentage >= 0.05:  # 只显示占比5%以上的情绪
                    labels.append(f"{emotion}\n({percentage:.1%})")
                    sizes.append(percentage)
                    colors.append(self.emotion_colors[emotion])
        
        if sizes:
            ax2.pie(sizes, labels=labels, colors=colors, autopct='', startangle=90)
            ax2.axis('equal')
            ax2.set_title('学习期间总体情绪分布', fontsize=14, fontweight='bold')
        else:
            ax2.text(0.5, 0.5, '情绪数据不足', ha='center', va='center', fontsize=14)
            ax2.axis('off')
        
        # 调整布局
        plt.tight_layout()
        
        # 保存文件
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{student_name}_情绪热力图_{timestamp}.png"
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        return filepath
    
    def generate_comprehensive_report(self, 
                                     attention_scores, 
                                     emotion_data,
                                     student_name="学生",
                                     session_duration=30):
        """
        生成综合学情报告（包含图表和干预建议）
        
        Returns:
            dict: 报告数据和文件路径
        """
        # 生成可视化图表
        attention_curve_path = self.generate_attention_curve(
            attention_scores, student_name=student_name
        )
        
        emotion_heatmap_path = self.generate_emotion_heatmap(
            emotion_data, session_duration, student_name=student_name
        )
        
        # 计算统计指标
        attention_stats = self._calculate_attention_statistics(attention_scores)
        emotion_stats = self._analyze_emotion_patterns(emotion_data)
        
        # 生成干预建议
        interventions = self._generate_intervention_recommendations(
            attention_stats, emotion_stats
        )
        
        # 整合报告数据
        report_data = {
            'student_name': student_name,
            'session_duration_minutes': session_duration,
            'generation_time': datetime.now().isoformat(),
            
            'attention_analysis': {
                'scores': attention_scores,
                'statistics': attention_stats,
                'attention_curve_chart': attention_curve_path
            },
            
            'emotion_analysis': {
                'data_points': emotion_data,
                'statistics': emotion_stats,
                'emotion_heatmap_chart': emotion_heatmap_path
            },
            
            'intervention_recommendations': interventions,
            
            'real_time_alerts': self._generate_real_time_alerts(
                attention_scores, emotion_data
            )
        }
        
        # 保存JSON报告
        json_filename = f"{student_name}_学情报告_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        json_path = os.path.join(self.output_dir, json_filename)
        
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)
        
        # 生成文本摘要
        text_summary = self._generate_text_summary(report_data)
        text_path = os.path.join(self.output_dir, 
                                f"{student_name}_报告摘要_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
        
        with open(text_path, 'w', encoding='utf-8') as f:
            f.write(text_summary)
        
        return {
            'json_report': json_path,
            'text_summary': text_path,
            'attention_chart': attention_curve_path,
            'emotion_chart': emotion_heatmap_path,
            'report_data': report_data
        }
    
    def _calculate_attention_statistics(self, attention_scores):
        """计算注意力统计指标"""
        if not attention_scores:
            return {}
        
        scores_array = np.array(attention_scores)
        
        return {
            'mean': float(np.mean(scores_array)),
            'median': float(np.median(scores_array)),
            'std': float(np.std(scores_array)),
            'min': float(np.min(scores_array)),
            'max': float(np.max(scores_array)),
            'low_attention_periods': int(np.sum(scores_array < self.attention_drop_threshold)),
            'low_percentage': float(np.mean(scores_array < self.attention_drop_threshold)),
            'stability': float(1.0 - np.std(scores_array))  # 稳定性指标
        }
    
    def _analyze_emotion_patterns(self, emotion_data):
        """分析情绪模式"""
        if not emotion_data:
            return {}
        
        # 统计情绪频率
        emotion_counts = {}
        intensity_sum = {}
        
        for data_point in emotion_data:
            emotion = data_point.get('emotion', '中性')
            intensity = data_point.get('intensity', 0.5)
            
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
            intensity_sum[emotion] = intensity_sum.get(emotion, 0) + intensity
        
        # 计算平均强度
        emotion_avg_intensity = {}
        for emotion, count in emotion_counts.items():
            emotion_avg_intensity[emotion] = intensity_sum[emotion] / count
        
        # 识别主导情绪
        dominant_emotion = max(emotion_counts.items(), key=lambda x: x[1])[0]
        
        # 计算情绪变化频率
        emotion_changes = 0
        for i in range(1, len(emotion_data)):
            if emotion_data[i].get('emotion') != emotion_data[i-1].get('emotion'):
                emotion_changes += 1
        
        return {
            'total_data_points': len(emotion_data),
            'emotion_distribution': emotion_counts,
            'average_intensities': emotion_avg_intensity,
            'dominant_emotion': dominant_emotion,
            'emotion_change_frequency': emotion_changes,
            'stability_index': 1.0 - (emotion_changes / max(1, len(emotion_data) - 1))
        }
    
    def _generate_intervention_recommendations(self, attention_stats, emotion_stats):
        """生成干预建议"""
        recommendations = []
        
        # 基于注意力的干预
        if attention_stats.get('low_percentage', 0) > 0.3:
            recommendations.append({
                'type': '注意力干预',
                'priority': '高',
                'suggestion': '检测到较多低注意力时段，建议：\n1. 调整任务难度\n2. 增加互动频率\n3. 分段学习（25分钟专注，5分钟休息）',
                'evidence': f"低注意力时段占比 {attention_stats['low_percentage']:.1%}"
            })
        
        if attention_stats.get('stability', 1) < 0.6:
            recommendations.append({
                'type': '稳定性干预',
                'priority': '中',
                'suggestion': '注意力波动较大，建议：\n1. 减少外部干扰\n2. 设定明确的小目标\n3. 使用计时器保持节奏',
                'evidence': f"注意力稳定性指数 {attention_stats['stability']:.2f}"
            })
        
        # 基于情绪的干预
        if emotion_stats.get('dominant_emotion') in ['困惑', '分心', '疲劳']:
            recommendations.append({
                'type': '情绪支持',
                'priority': '高',
                'suggestion': '检测到负面情绪主导，建议：\n1. 提供即时鼓励\n2. 调整学习内容趣味性\n3. 适当休息放松',
                'evidence': f"主导情绪: {emotion_stats['dominant_emotion']}"
            })
        
        if emotion_stats.get('stability_index', 1) < 0.5:
            recommendations.append({
                'type': '情绪稳定性',
                'priority': '中',
                'suggestion': '情绪变化频繁，建议：\n1. 创造稳定学习环境\n2. 建立学习仪式感\n3. 保持教师/家长情绪稳定',
                'evidence': f"情绪变化频率: {emotion_stats['emotion_change_frequency']}次"
            })
        
        # 通用建议
        if not recommendations:
            recommendations.append({
                'type': '保持建议',
                'priority': '低',
                'suggestion': '学习状态良好，继续保持当前节奏和互动模式',
                'evidence': '各指标均在正常范围内'
            })
        
        return recommendations
    
    def _generate_real_time_alerts(self, attention_scores, emotion_data):
        """生成实时干预提醒"""
        alerts = []
        
        # 检查最近的注意力数据
        if attention_scores:
            recent_scores = attention_scores[-5:]  # 最近5个时间点
            recent_avg = np.mean(recent_scores)
            
            if recent_avg < self.attention_drop_threshold:
                alerts.append({
                    'time': datetime.now().isoformat(),
                    'type': '注意力下降',
                    'severity': '高',
                    'message': f"近期平均注意力 {recent_avg:.2f} 低于阈值 {self.attention_drop_threshold}",
                    'action': '立即进行互动或调整任务'
                })
        
        # 检查情绪数据
        if emotion_data:
            recent_emotions = emotion_data[-5:]
            negative_count = sum(1 for data in recent_emotions 
                               if data.get('emotion') in ['困惑', '分心', '疲劳'])
            
            if negative_count >= 3:  # 最近5次中有3次以上负面情绪
                alerts.append({
                    'time': datetime.now().isoformat(),
                    'type': '负面情绪累积',
                    'severity': '中',
                    'message': f"近期负面情绪出现频率较高 ({negative_count}/5)",
                    'action': '提供鼓励或调整学习内容'
                })
        
        return alerts
    
    def _generate_text_summary(self, report_data):
        """生成文本摘要"""
        student_name = report_data.get('student_name', '学生')
        att_stats = report_data.get('attention_analysis', {}).get('statistics', {})
        emotion_stats = report_data.get('emotion_analysis', {}).get('statistics', {})
        interventions = report_data.get('intervention_recommendations', [])
        
        summary = f"""学情分析报告摘要
=======================

学生: {student_name}
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

一、注意力分析
--------------
平均注意力: {att_stats.get('mean', 0):.2f}
注意力最低值: {att_stats.get('min', 0):.2f}
注意力稳定性: {att_stats.get('stability', 1):.2f}
低注意力时段占比: {att_stats.get('low_percentage', 0):.1%}

二、情绪分析
------------
主导情绪: {emotion_stats.get('dominant_emotion', '无数据')}
情绪稳定性: {emotion_stats.get('stability_index', 1):.2f}
情绪变化次数: {emotion_stats.get('emotion_change_frequency', 0)}次

三、干预建议
------------
"""
        if interventions:
            for i, rec in enumerate(interventions, 1):
                summary += f"{i}. [{rec['type']}] {rec['suggestion']}\n"
        else:
            summary += "无特殊干预建议，学习状态良好。\n"
        
        summary += f"""
四、实时提醒
------------
"""
        alerts = report_data.get('real_time_alerts', [])
        if alerts:
            for alert in alerts:
                summary += f"• {alert['message']}\n"
                summary += f"  建议操作: {alert['action']}\n"
        else:
            summary += "无实时提醒。\n"
        
        summary += f"""
五、后续建议
------------
1. 定期回顾学习进度和注意力变化
2. 根据学生反馈调整学习内容
3. 结合学科特点设计互动环节
4. 保持学习环境的稳定性和一致性

报告生成系统: 多模态学情分析引擎 v2.0
"""
        return summary


# 示例使用
if __name__ == "__main__":
    # 创建可视化生成器
    visualizer = VisualizationGenerator()
    
    # 生成示例数据
    np.random.seed(42)
    n_points = 30
    
    # 注意力数据（有波动）
    attention_scores = []
    for i in range(n_points):
        base = 0.6
        trend = 0.1 * (i / n_points)
        noise = np.random.normal(0, 0.15)
        # 模拟中期注意力下降
        if 10 < i < 20:
            dip = 0.3 * ((i - 15) ** 2 / 25)
        else:
            dip = 0
        
        score = base + trend + noise - dip
        score = max(0.1, min(1.0, score))
        attention_scores.append(score)
    
    # 情绪数据
    emotions = ['开心', '专注', '困惑', '分心', '中性']
    emotion_data = []
    
    for i in range(n_points):
        # 模拟情绪变化
        if i < 10:
            emotion = '专注'
        elif i < 15:
            emotion = '困惑'
        elif i < 25:
            emotion = '中性'
        else:
            emotion = '开心'
        
        # 强度波动
        intensity = 0.5 + np.random.normal(0, 0.2)
        intensity = max(0.2, min(1.0, intensity))
        
        emotion_data.append({
            'emotion': emotion,
            'intensity': intensity,
            'timestamp': f"00:{i*2:02d}"
        })
    
    # 生成综合报告
    print("正在生成可视化报告...")
    report = visualizer.generate_comprehensive_report(
        attention_scores=attention_scores,
        emotion_data=emotion_data,
        student_name="示例学生",
        session_duration=30
    )
    
    print(f"\n报告生成完成!")
    print(f"JSON报告: {report['json_report']}")
    print(f"文本摘要: {report['text_summary']}")
    print(f"注意力曲线: {report['attention_chart']}")
    print(f"情绪热力图: {report['emotion_chart']}")
    
    # 打印摘要
    print("\n报告摘要:")
    print("-" * 40)
    
    att_stats = report['report_data']['attention_analysis']['statistics']
    print(f"平均注意力: {att_stats['mean']:.2f}")
    print(f"低注意力时段: {att_stats['low_percentage']:.1%}")
    
    interventions = report['report_data']['intervention_recommendations']
    if interventions:
        print("\n干预建议:")
        for rec in interventions:
            print(f"  [{rec['type']}] {rec['suggestion']}")
    else:
        print("\n无特殊干预建议")