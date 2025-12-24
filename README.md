# 反馈分析系统部署指南

## 项目概述

反馈分析系统是一个基于AI的用户反馈数据处理平台，通过Coze AI生成模拟反馈数据，结合自动化标签生成、批量打标及关联分析，实现反馈数据的高效处理与深度解读，支撑决策优化。

系统采用两阶段触发模式：
1. **初始化阶段**：手动触发，生成1000条模拟数据并全量打标
2. **日常运营阶段**：自动定时触发，每日生成100条模拟数据并抽样打标

## 系统架构

![系统架构图](https://p26-flow-imagex-download-sign.byteimg.com/tos-cn-i-a9rns2rl98/fec01955581e4fcdb6cad12302990598.png~tplv-a9rns2rl98-24:720:720.png?rcl=202512241123423EC65EA534CC6795EE9E&rk3s=8e244e95&rrcfp=8a172a1a&x-expires=1767151422&x-signature=FP6zQEnjFXY7YZ%2BU60jbV%2FXXcmU%3D)

系统主要包含以下组件：
- **Python应用容器**：核心业务逻辑执行节点
- **PostgreSQL容器**：向量存储与批量计算节点
- **阿里云RDS MySQL**：结构化数据存储
- **Coze AI**：智能能力支撑节点

## 环境要求

- **阿里云ECS**：Ubuntu 22.04，建议2核4G及以上配置
- **Docker**：≥26.0.0
- **Docker Compose**：≥v2.25.0
- **阿里云RDS MySQL**：≥8.0（可选，用于数据备份）
- **Coze API Key**：用于调用AI能力

## 部署步骤

### 1. 环境准备

#### 1.1 更新系统并安装依赖

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装必要工具
sudo apt install -y git curl wget unzip apt-transport-https ca-certificates software-properties-common
```

#### 1.2 安装Docker和Docker Compose

```bash
# 安装Docker
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo apt-key add -
sudo add-apt-repository "deb [arch=amd64] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable"
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io

# 安装Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.25.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 验证安装
docker --version
docker-compose --version

# 添加当前用户到docker组
sudo usermod -aG docker $USER
newgrp docker
```

### 2. 项目部署

#### 2.1 克隆项目代码

```bash
git clone https://your-github-repo/feedback-analysis-system.git
cd feedback-analysis-system
```

#### 2.2 配置环境变量

```bash
# 复制环境变量示例文件
cp .env.example .env

# 编辑环境变量文件
vim .env
```

在`.env`文件中配置以下内容：

```
# Coze API Configuration
COZE_API_KEY=your_coze_api_key
COZE_API_BASE_URL=https://api.coze.com/v1

# MySQL RDS Configuration (可选)
MYSQL_HOST=your_mysql_rds_endpoint
MYSQL_PORT=3306
MYSQL_DATABASE=feedback_analysis
MYSQL_USER=feedback_user
MYSQL_PASSWORD=your_secure_password

# PostgreSQL Configuration
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DATABASE=feedback_analysis
POSTGRES_USER=feedback_user
POSTGRES_PASSWORD=your_secure_password

# Application Configuration
INITIAL_BATCH_SIZE=1000
DAILY_BATCH_SIZE=100
SAMPLE_RATE=0.01
VECTOR_MODEL=all-MiniLM-L6-v2
LOG_LEVEL=INFO
TIMEZONE=Asia/Shanghai
```

#### 2.3 构建和启动容器

```bash
# 构建Docker镜像
docker-compose build

# 启动容器集群
docker-compose up -d

# 验证容器状态
docker-compose ps
```

### 3. 初始化系统

#### 3.1 执行初始化脚本

```bash
# 手动触发初始化阶段任务
docker exec -it feedback-python-app python -m scripts.init_script
```

#### 3.2 监控初始化进度

```bash
# 查看Python应用日志
docker logs -f feedback-python-app
```

初始化完成后，您将看到类似以下的日志：
```
2024-01-01 00:00:00 | SUCCESS | app.main:run_initialization:123 - 初始化阶段任务执行完成
```

### 4. 配置日常运营

#### 4.1 配置定时任务

```bash
# 编辑crontab
crontab -e

# 添加每日执行脚本的定时任务（每天凌晨2点执行）
0 2 * * * docker exec -it feedback-python-app python -m scripts.daily_script

# 验证定时任务配置
crontab -l
```

## 使用指南

### 查看分析结果

```bash
# 查看Python应用日志获取分析结论
docker logs feedback-python-app | grep "分析结论"
```

### 手动执行日常任务

```bash
# 手动触发日常运营阶段任务
docker exec -it feedback-python-app python -m scripts.daily_script
```

### 查看容器日志

```bash
# 查看Python应用日志
docker logs -f feedback-python-app

# 查看PostgreSQL日志
docker logs -f feedback-postgres
```

### 连接到数据库

```bash
# 连接到PostgreSQL容器
docker exec -it feedback-postgres psql -U feedback_user -d feedback_analysis

# 连接到MySQL RDS（如果配置了）
mysql -h your_mysql_rds_endpoint -u feedback_user -p feedback_analysis
```

## 维护与监控

### 数据备份

```bash
# 备份PostgreSQL数据
docker exec -t feedback-postgres pg_dump -U feedback_user -d feedback_analysis > backup_$(date +%Y%m%d).sql

# 备份MySQL数据（如果配置了）
mysqldump -h your_mysql_rds_endpoint -u feedback_user -p feedback_analysis > mysql_backup_$(date +%Y%m%d).sql
```

### 容器管理

```bash
# 停止容器
docker-compose down

# 重启容器
docker-compose restart

# 查看容器资源使用情况
docker stats
```

### 日志管理

```bash
# 配置Docker日志轮转
sudo vim /etc/docker/daemon.json

# 添加以下配置
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "100m",
    "max-file": "3"
  }
}

# 重启Docker服务
sudo systemctl restart docker
```

## 故障排查

### 常见问题及解决方案

1. **容器启动失败**
   - 检查环境变量配置：`cat .env`
   - 查看容器日志：`docker logs [container_name]`
   - 确认端口未被占用：`netstat -tulpn | grep [port]`

2. **数据库连接失败**
   - 检查数据库凭证
   - 确认安全组配置正确
   - 验证网络连通性：`telnet [db_endpoint] [port]`

3. **Coze API调用失败**
   - 检查API Key是否有效
   - 确认ECS IP已添加到白名单
   - 查看API调用限额

4. **向量计算性能问题**
   - 优化向量索引
   - 考虑增加ECS实例规格
   - 调整批处理大小

### 紧急恢复流程

```bash
# 重启容器
docker-compose restart

# 或重建容器
docker-compose down
docker-compose up -d

# 恢复PostgreSQL数据
cat backup_YYYYMMDD.sql | docker exec -i feedback-postgres psql -U feedback_user -d feedback_analysis

# 恢复MySQL数据（如果配置了）
mysql -h your_mysql_rds_endpoint -u feedback_user -p feedback_analysis < mysql_backup_YYYYMMDD.sql
```

## 扩展与优化

### 性能优化

1. **向量计算优化**
   - 调整pgvector索引参数
   - 考虑使用GPU加速向量计算（如适用）

2. **批处理优化**
   - 调整批处理大小
   - 实现并行处理

### 功能扩展

1. **添加监控面板**
   - 集成Prometheus和Grafana
   - 创建自定义监控面板

2. **实现告警机制**
   - 配置邮件/短信告警
   - 集成企业微信/钉钉通知

3. **API接口扩展**
   - 开发RESTful API接口
   - 实现Web管理界面