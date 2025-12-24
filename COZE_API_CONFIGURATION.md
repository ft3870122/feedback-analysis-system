# Coze API 配置教程

本文档详细介绍如何在 Coze 平台注册账号、创建应用、获取 API Key，并将其配置到反馈分析系统中。

## 目录
- [1. Coze 平台注册与登录](#1-coze-平台注册与登录)
- [2. 创建 Coze 应用](#2-创建-coze-应用)
- [3. 获取 API Key](#3-获取-api-key)
- [4. 配置 API 访问权限](#4-配置-api-访问权限)
- [5. 配置反馈分析系统](#5-配置反馈分析系统)
- [6. API 调用测试](#6-API-调用测试)
- [7. 常见问题与故障排除](#7-常见问题与故障排除)

## 1. Coze 平台注册与登录

### 1.1 访问 Coze 平台

1. 打开浏览器，访问 [Coze 官方网站](https://www.coze.com)

2. 点击右上角的 **"注册"** 或 **"登录"** 按钮

### 1.2 注册账号

如果您还没有 Coze 账号，请按照以下步骤注册：

1. 点击 **"注册"** 按钮
2. 选择注册方式：
   - 手机号注册
   - 邮箱注册
   - 第三方账号登录（如微信、GitHub 等）
3. 按照提示完成验证步骤
4. 设置账号密码
5. 阅读并同意用户协议和隐私政策
6. 完成注册

### 1.3 登录账号

如果您已有 Coze 账号，请按照以下步骤登录：

1. 点击 **"登录"** 按钮
2. 输入您的账号和密码
3. 完成验证（如短信验证码、图形验证码等）
4. 点击 **"登录"** 按钮

## 2. 创建 Coze 应用

### 2.1 进入开发者中心

1. 登录成功后，点击顶部导航栏中的 **"开发者中心"** 或 **"Developer Center"**

2. 如果是首次访问，您可能需要完成开发者身份认证

### 2.2 创建新应用

1. 在开发者中心页面，点击 **"创建应用"** 或 **"Create Application"** 按钮

2. 填写应用基本信息：
   - **应用名称**：例如 "Feedback Analysis System"
   - **应用描述**：简要描述您的应用用途，例如 "用户反馈分析与标签生成系统"
   - **应用类型**：选择 "API 服务" 或 "API Service"
   - **行业领域**：选择适合您应用的行业，例如 "信息技术" 或 "互联网"

3. 点击 **"创建"** 或 **"Create"** 按钮

### 2.3 配置应用功能

创建应用后，您需要配置应用的功能：

1. 在应用详情页面，找到 **"功能配置"** 或 **"Function Configuration"** 部分

2. 启用以下功能（如果可用）：
   - 文本生成
   - 文本分类
   - 关键词提取
   - 情感分析

3. 保存配置

## 3. 获取 API Key

### 3.1 进入 API 密钥管理

1. 在应用详情页面，找到 **"API 密钥"** 或 **"API Keys"** 选项卡

2. 点击 **"创建 API 密钥"** 或 **"Create API Key"** 按钮

### 3.2 创建 API 密钥

1. 为 API 密钥设置一个名称，例如 "Feedback Analysis API"

2. 选择密钥权限范围：
   - 建议选择 **"读取和写入"** 或 **"Read and Write"** 权限
   - 确保包含您需要的所有 API 权限

3. 点击 **"创建"** 或 **"Create"** 按钮

### 3.3 保存 API 密钥

1. 创建成功后，系统会显示 API Key 和 Secret Key（如果有）

2. **重要**：立即复制并保存这些密钥信息，因为它们只会显示一次
   - API Key: `sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`
   - Secret Key: `xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx` (如果有)

3. 将这些信息存储在安全的地方，不要泄露给他人

## 4. 配置 API 访问权限

### 4.1 设置 IP 白名单

为了提高安全性，建议设置 IP 白名单：

1. 在 API 密钥管理页面，找到 **"IP 白名单"** 或 **"IP Whitelist"** 设置

2. 点击 **"添加 IP"** 或 **"Add IP"** 按钮

3. 输入您的阿里云 ECS 实例的公网 IP 地址

4. 点击 **"保存"** 或 **"Save"** 按钮

### 4.2 设置 API 调用限额

1. 在 API 密钥管理页面，找到 **"调用限额"** 或 **"Rate Limits"** 设置

2. 根据您的需求设置限额：
   - 每日调用次数：建议设置为 2000 或更高（系统需要每日处理约 1100 条数据）
   - 每分钟调用次数：建议设置为 60 或更高
   - 每秒调用次数：建议设置为 5 或更高

3. 点击 **"保存"** 或 **"Save"** 按钮

## 5. 配置反馈分析系统

### 5.1 编辑环境变量文件

1. 登录到您的阿里云 ECS 实例

2. 进入反馈分析系统项目目录：
   ```bash
   cd /home/user/vibecoding/workspace/feedback-analysis-system
   ```

3. 编辑 `.env` 文件：
   ```bash
   vim .env
   ```

### 5.2 配置 Coze API 参数

在 `.env` 文件中，找到 Coze API 配置部分，并填入您的 API 信息：

```
# Coze API Configuration
COZE_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx  # 替换为您的 API Key
COZE_API_BASE_URL=https://api.coze.com/v1  # 确认 API 基础 URL 是否正确
```

### 5.3 保存配置并重启服务

1. 保存 `.env` 文件并退出编辑器

2. 重启 Docker 容器以应用新的配置：
   ```bash
   docker-compose restart
   ```

## 6. API 调用测试

### 6.1 测试 API 连接

您可以使用以下命令测试 Coze API 连接是否正常：

```bash
# 进入 Python 应用容器
docker exec -it feedback-python-app bash

# 运行 Python 交互式环境
python

# 在 Python 环境中测试 API 连接
from app.coze_api import CozeAPI
coze = CozeAPI()
# 测试生成反馈数据
feedback_data = coze.generate_feedback_data(10)
print(f"生成了 {len(feedback_data)} 条反馈数据")
# 测试生成标签规则
tag_rules = coze.generate_tag_rules(feedback_data)
print(f"生成了 {len(tag_rules)} 条标签规则")
```

### 6.2 检查日志

如果 API 调用出现问题，可以查看应用日志以获取更多信息：

```bash
docker logs feedback-python-app | grep -i "coze"
```

## 7. 常见问题与故障排除

### 7.1 API 调用失败

**问题**：API 调用返回错误信息

**解决方案**：
1. 检查 API Key 是否正确
2. 确认 IP 地址已添加到白名单
3. 验证 API 调用限额是否足够
4. 检查网络连接是否正常
5. 查看详细错误日志以获取更多信息

### 7.2 生成数据质量问题

**问题**：生成的反馈数据或标签规则质量不佳

**解决方案**：
1. 调整 Coze API 的提示词模板（在 `coze_api.py` 文件中）
2. 增加样本数据量
3. 优化关键词提取算法
4. 考虑使用更专业的提示词工程技术

### 7.3 API 调用频率限制

**问题**：遇到 API 调用频率限制错误

**解决方案**：
1. 增加 API 调用之间的延迟
2. 减少批量处理的大小
3. 申请提高 API 调用限额
4. 实现重试机制，使用指数退避策略

### 7.4 其他常见问题

**问题**：系统无法连接到 Coze API

**解决方案**：
1. 确认 Coze API 服务是否正常运行（可访问 Coze 官网查看服务状态）
2. 检查 ECS 实例的网络连接和防火墙设置
3. 验证 API 基础 URL 是否正确
4. 确认 API Key 是否过期或被撤销

**问题**：生成的分析结论不准确

**解决方案**：
1. 优化统计数据的生成逻辑
2. 调整 Coze API 的提示词，使其更明确地要求生成准确的分析结论
3. 增加更多的上下文信息传递给 API
4. 考虑使用更专业的分析模型

## 附录：API 调用示例

以下是反馈分析系统中使用的主要 Coze API 调用示例：

### 生成模拟反馈数据

```python
# 生成 100 条模拟反馈数据
feedback_data = coze.generate_feedback_data(100)
```

### 基于反馈数据生成标签规则

```python
# 基于样本反馈数据生成标签规则
tag_rules = coze.generate_tag_rules(sample_feedback_data)
```

### 生成分析结论

```python
# 基于统计数据生成分析结论
analysis_summary = coze.generate_analysis_summary(statistics_data)
```

## 联系支持

如果您在配置 Coze API 过程中遇到任何问题，可以通过以下方式获取支持：

1. Coze 官方文档：https://docs.coze.com
2. Coze 开发者社区：https://community.coze.com
3. Coze 技术支持：support@coze.com

如需反馈分析系统的技术支持，请联系您的系统管理员或技术团队。