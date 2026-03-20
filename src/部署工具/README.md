# 智能伴学系统部署工具

本目录包含智能伴学系统试点部署所需的技术脚本和工具，为实际部署提供完整的技术准备。

## 工具清单

### 1. 系统部署脚本 (`deploy.sh`)

**功能**：自动化部署智能伴学系统到Linux生产环境，支持一键部署。

**支持系统**：
- Ubuntu 22.04 LTS（推荐）
- Ubuntu 20.04 LTS
- CentOS 7+
- RHEL 7+

**部署组件**：
- Python 3.10+ 环境
- MySQL 8.0+ 数据库
- Redis 6.0+ 缓存
- Nginx 1.18+ Web服务器
- Supervisor 4.0+ 进程管理

**主要功能**：
- 操作系统环境检查与依赖安装
- 数据库自动配置与安全初始化
- 应用代码部署与虚拟环境配置
- Supervisor进程管理配置
- Nginx反向代理配置
- 系统数据初始化
- 部署后健康检查

**使用方法**：
```bash
# 1. 下载智能伴学系统代码
git clone <repository-url>
cd smart-learning-system

# 2. 以root权限执行部署脚本
sudo ./src/部署工具/deploy.sh

# 3. 查看部署日志
tail -f /var/log/smartlearning_deploy.log
```

**重要提示**：
- 部署脚本会创建系统用户`smartlearning`并设置文件权限
- 数据库密码自动生成，保存至`/etc/smartlearning_db.conf`
- 部署完成后可通过 `http://服务器IP` 访问系统
- API健康检查地址：`http://服务器IP/api/v1/health`

### 2. 系统监控脚本 (`monitor.py`)

**功能**：定期检查系统核心服务状态、性能指标，生成监控报告和告警。

**监控指标**：
- **系统资源**：CPU使用率、内存使用率、磁盘使用率、系统负载
- **服务状态**：Nginx、Supervisor、Redis、MySQL运行状态
- **API健康**：响应时间、HTTP状态、接口可用性
- **数据库状态**：连接性、数据完整性

**告警功能**：
- 阈值告警：资源使用率超过设定阈值自动告警
- 服务状态告警：核心服务停止运行告警
- 冷却机制：相同告警30分钟内不重复发送

**报告生成**：
- 原始指标数据（JSON格式）
- 可视化图表（PNG格式）
- 监控摘要报告（Markdown格式）

**使用方法**：
```bash
# 1. 单次运行监控
python src/部署工具/monitor.py

# 2. 设置定时任务（每5分钟执行一次）
crontab -e
添加：*/5 * * * * cd /opt/smart-learning && venv/bin/python src/部署工具/monitor.py >> logs/cron_monitor.log 2>&1

# 3. 查看监控报告
ls -la outputs/监控报告/
cat outputs/监控报告/summary_report_*.md
```

### 3. 反馈收集工具

#### 3.1 反馈问卷模板
- **教师反馈模板**：`src/部署工具/教师反馈模板.md`
- **学生反馈模板**：`src/部署工具/学生反馈模板.md`

**用途**：收集试点期间教师和学生对系统的使用体验和反馈建议。

**内容特点**：
- 教师问卷：涵盖系统易用性、教学效果、功能建议等专业维度
- 学生问卷：采用适合小学生的简洁语言和图标，易于理解

**使用方法**：
1. 将Markdown模板转换为Word文档（可使用Pandoc）：
   ```bash
   pandoc src/部署工具/教师反馈模板.md -o 教师反馈问卷.docx
   pandoc src/部署工具/学生反馈模板.md -o 学生反馈问卷.docx
   ```
2. 打印纸质问卷或分发电子版给试点师生
3. 收集填写完成的问卷，提取数据

#### 3.2 反馈数据收集脚本 (`collect_feedback.py`)

**功能**：从反馈问卷中提取结构化数据并保存至数据库。

**支持格式**：
- CSV文件（推荐）
- JSON文件
- Excel文件（需安装pandas）

**主要功能**：
- 导入教师反馈数据到`teacher_feedback`表
- 导入学生反馈数据到`student_feedback`表
- 生成反馈数据摘要报告
- 支持数据去重和完整性检查

**使用方法**：
```bash
# 1. 导入教师反馈CSV文件
python src/部署工具/collect_feedback.py --import-teacher-csv data/feedback/teacher_feedback.csv

# 2. 导入学生反馈CSV文件
python src/部署工具/collect_feedback.py --import-student-csv data/feedback/student_feedback.csv

# 3. 导入JSON格式反馈数据
python src/部署工具/collect_feedback.py --import-teacher-json data/feedback/teacher_feedback.json

# 4. 生成反馈摘要报告
python src/部署工具/collect_feedback.py --generate-summary --summary-output outputs/反馈报告/summary.json

# 5. 查看数据库内容
sqlite3 data/feedback.db "SELECT * FROM teacher_feedback LIMIT 5;"
```

### 4. KPI评估脚本 (`evaluate_kpi.py`)

**功能**：从系统中提取学习数据，计算试点方案中定义的各项KPI指标。

**评估指标**：
1. **学习进步度**：学生使用系统前后的学习成绩提升情况
2. **知识点掌握率**：学生对核心知识点的掌握程度
3. **系统满意度**：教师和学生对系统的整体满意度
4. **使用频率**：师生每周使用系统的平均次数
5. **跨学科参与度**：学生参与跨学科学习活动的比例

**主要功能**：
- 从系统数据库提取学习记录和成绩数据
- 计算各项KPI指标得分
- 生成可视化KPI趋势图表
- 输出详细评估报告（JSON和Markdown格式）
- 提供改进建议和行动项

**使用方法**：
```bash
# 1. 生成完整的KPI评估报告
python src/部署工具/evaluate_kpi.py --generate-report

# 2. 指定数据库路径
python src/部署工具/evaluate_kpi.py --system-db data/production.db --feedback-db data/feedback.db --generate-report

# 3. 查看评估结果
ls -la outputs/评估报告/
cat outputs/评估报告/kpi_report_*.md
open outputs/评估报告/charts/kpi_scores_*.png
```

### 5. 部署就绪验证脚本 (`verify_deployment.py`)

**功能**：模拟用户访问核心接口，验证所有功能在部署后正常工作。

**验证项目**：
1. **系统服务状态**：Nginx、Supervisor、MySQL、Redis等服务运行状态
2. **数据库连接性**：系统数据库和反馈数据库连接正常
3. **API接口可访问性**：所有核心API接口可正常访问
4. **插件框架功能**：插件注册中心能正常加载和管理插件
5. **核心教学功能**：语数外核心教学功能可用
6. **跨学科协同功能**：跨学科教学功能正常

**输出结果**：
- 每个验证项的详细结果（通过/失败/错误）
- 总体得分和状态
- 具体错误信息和修复建议
- 完整的验证报告（JSON和Markdown格式）

**使用方法**：
```bash
# 1. 执行部署就绪验证
python src/部署工具/verify_deployment.py

# 2. 指定系统URL和目录
python src/部署工具/verify_deployment.py --base-url http://192.168.1.100 --app-dir /opt/smart-learning

# 3. 查看验证结果
cat outputs/部署验证/deployment_verification_*.md

# 4. 使用退出码判断验证结果
python src/部署工具/verify_deployment.py
echo $?  # 0表示通过，1表示未通过
```

## 目录结构

```
src/部署工具/
├── README.md                          # 本文档
├── deploy.sh                          # 系统部署脚本
├── monitor.py                         # 系统监控脚本
├── collect_feedback.py                # 反馈数据收集脚本
├── evaluate_kpi.py                    # KPI评估脚本
├── verify_deployment.py               # 部署就绪验证脚本
├── 教师反馈模板.md                     # 教师反馈问卷模板
└── 学生反馈模板.md                     # 学生反馈问卷模板
```

## 使用流程

### 阶段一：部署准备
1. 准备Linux服务器（推荐Ubuntu 22.04 LTS）
2. 确保服务器满足最低配置要求（4核CPU，8GB内存，50GB存储）
3. 开放必要的网络端口（80, 443, 8080）

### 阶段二：系统部署
1. 克隆系统代码到服务器
2. 执行 `deploy.sh` 脚本完成自动化部署
3. 验证部署结果，确保所有服务正常运行

### 阶段三：监控配置
1. 设置 `monitor.py` 定时任务，定期检查系统状态
2. 配置告警通知（邮件、短信等）
3. 定期查看监控报告，确保系统稳定运行

### 阶段四：反馈收集
1. 分发反馈问卷给试点师生
2. 收集填写完成的问卷，整理数据
3. 使用 `collect_feedback.py` 导入反馈数据
4. 分析反馈结果，提取改进建议

### 阶段五：KPI评估
1. 定期运行 `evaluate_kpi.py` 评估教学效果
2. 分析KPI达成情况，识别优化方向
3. 根据评估结果调整系统功能和教学内容

### 阶段六：持续验证
1. 定期执行 `verify_deployment.py` 确保系统持续可用
2. 根据验证结果进行必要的维护和优化
3. 持续改进系统，提升用户体验和教学效果

## 注意事项

### 安全提示
1. 部署完成后立即修改MySQL root密码
2. 检查 `/etc/smartlearning_db.conf` 文件权限（应为600）
3. 配置防火墙，仅开放必要的端口
4. 定期更新系统和依赖库的安全补丁

### 性能建议
1. 监控系统资源使用率，及时扩容
2. 定期清理日志文件，避免磁盘空间不足
3. 优化数据库查询，提升响应速度
4. 配置CDN加速静态资源访问

### 故障排除
1. **服务启动失败**：检查日志文件 `/opt/smart-learning/logs/`
2. **数据库连接错误**：验证数据库密码和权限设置
3. **API接口不可用**：确认应用服务是否正常启动
4. **监控告警过多**：调整监控阈值配置

## 技术支持

- **技术支持邮箱**：support@smartlearning.edu.cn
- **紧急联系电话**：400-xxx-xxxx
- **在线文档**：https://docs.smartlearning.edu.cn
- **社区论坛**：https://community.smartlearning.edu.cn

## 版本历史

| 版本 | 日期 | 主要更新 |
|------|------|----------|
| v1.0.0 | 2026-03-03 | 初始版本，包含部署、监控、反馈收集、KPI评估和验证工具 |

---

*最后更新: 2026-03-03*  
*维护团队: 智能伴学系统开发组*