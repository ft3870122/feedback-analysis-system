# Coze Agent 编排指南

本文档详细介绍如何在 Coze 平台创建和配置 Agent，以支持反馈分析系统的各项功能，包括模拟数据生成、标签规则生成和关联分析结论生成。

## 目录
- [1. Coze Agent 概述](#1-coze-agent-概述)
- [2. 创建基础 Agent](#2-创建基础-agent)
- [3. 配置 Agent 功能](#3-配置-agent-功能)
- [4. 提示词工程](#4-提示词工程)
- [5. 工具集成](#5-工具集成)
- [6. Agent 编排示例](#6-agent-编排示例)
- [7. API 调用配置](#7-api-调用配置)
- [8. 测试与优化](#8-测试与优化)

## 1. Coze Agent 概述

### 1.1 Agent 概念

Coze Agent 是基于大语言模型的智能助手，可以通过提示词引导、工具调用和工作流编排来完成特定任务。在反馈分析系统中，我们需要创建多个 Agent 来处理不同的任务：

1. **数据生成 Agent**：生成模拟用户反馈数据
2. **标签生成 Agent**：基于反馈内容生成标签规则
3. **分析 Agent**：基于统计数据生成分析结论

### 1.2 Agent 编排流程

Agent 编排是指将多个 Agent 组织起来，按照特定的流程协同工作，以完成复杂任务。在反馈分析系统中，我们采用以下编排流程：

1. 初始化阶段：
   - 数据生成 Agent 生成 1000 条模拟反馈数据
   - 标签生成 Agent 基于全量数据生成标签规则
   - 系统执行批量打标
   - 分析 Agent 生成初始分析结论

2. 日常运营阶段：
   - 数据生成 Agent 每日生成 100 条模拟反馈数据
   - 标签生成 Agent 基于 1% 抽样数据生成标签规则
   - 系统执行批量打标
   - 分析 Agent 生成每日分析结论

## 2. 创建基础 Agent

### 2.1 登录 Coze 平台

1. 打开浏览器，访问 [Coze 官方网站](https://www.coze.com)
2. 使用您的账号登录

### 2.2 创建数据生成 Agent

1. 在 Coze 平台首页，点击 **"创建 Agent"** 或 **"Create Agent"** 按钮
2. 填写 Agent 基本信息：
   - **Agent 名称**：`FeedbackGenerator`
   - **Agent 描述**：`生成模拟用户反馈数据的智能助手`
   - **头像**：选择一个合适的头像
3. 点击 **"创建"** 按钮

### 2.3 创建标签生成 Agent

1. 再次点击 **"创建 Agent"** 按钮
2. 填写 Agent 基本信息：
   - **Agent 名称**：`TagGenerator`
   - **Agent 描述**：`基于用户反馈内容生成标签规则的智能助手`
   - **头像**：选择一个合适的头像
3. 点击 **"创建"** 按钮

### 2.4 创建分析 Agent

1. 再次点击 **"创建 Agent"** 按钮
2. 填写 Agent 基本信息：
   - **Agent 名称**：`FeedbackAnalyzer`
   - **Agent 描述**：`基于统计数据生成分析结论的智能助手`
   - **头像**：选择一个合适的头像
3. 点击 **"创建"** 按钮

## 3. 配置 Agent 功能

### 3.1 配置数据生成 Agent

1. 进入 `FeedbackGenerator` Agent 详情页面
2. 找到 **"功能配置"** 或 **"Function Configuration"** 部分
3. 启用以下功能：
   - 文本生成
   - 结构化数据输出
4. 保存配置

### 3.2 配置标签生成 Agent

1. 进入 `TagGenerator` Agent 详情页面
2. 找到 **"功能配置"** 部分
3. 启用以下功能：
   - 文本分类
   - 关键词提取
   - 结构化数据输出
4. 保存配置

### 3.3 配置分析 Agent

1. 进入 `FeedbackAnalyzer` Agent 详情页面
2. 找到 **"功能配置"** 部分
3. 启用以下功能：
   - 数据分析
   - 逻辑推理
   - 结构化数据输出
4. 保存配置

## 4. 提示词工程

### 4.1 数据生成 Agent 提示词

1. 进入 `FeedbackGenerator` Agent 详情页面
2. 找到 **"提示词"** 或 **"Prompt"** 配置部分
3. 输入以下提示词：

```
你是一个专业的用户反馈数据生成器，负责创建真实、多样化的用户反馈内容。

请根据以下要求生成用户反馈数据：

1. 生成格式：
```json
[
  {
    "feedback_text": "反馈内容文本",
    "user_region": "用户所在地区",
    "feedback_time": "反馈时间 (YYYY-MM-DD HH:MM:SS)",
    "feedback_type": "反馈类型"
  }
]
```

2. 反馈类型包括：
- 功能建议：包含"希望增加"、"建议添加"、"功能缺失"、"如果有"、"就好了"等关键词
- 性能问题：包含"卡顿"、"慢"、"延迟"、"加载时间长"、"反应慢"等关键词
- 界面问题：包含"界面"、"布局"、"按钮"、"颜色"、"字体"、"看不清"等关键词
- 使用困难：包含"不会用"、"找不到"、"复杂"、"麻烦"、"不直观"等关键词
- 错误报告：包含"错误"、"崩溃"、"无法"、"失败"、"异常"等关键词
- 其他问题：包含"其他"、"建议"、"意见"、"反馈"等关键词

3. 用户地区包括：北京、上海、广州、深圳、杭州、成都、武汉、西安、南京、其他

4. 反馈时间：随机生成过去30天内的时间

5. 要求：
- 生成的反馈内容应自然、真实，符合用户表达习惯
- 各种类型的反馈应均匀分布
- 避免重复内容
- 确保JSON格式正确，可被程序直接解析

请生成{{count}}条符合要求的用户反馈数据。
```

4. 保存提示词配置

### 4.2 标签生成 Agent 提示词

1. 进入 `TagGenerator` Agent 详情页面
2. 找到 **"提示词"** 配置部分
3. 输入以下提示词：

```
你是一个专业的用户反馈标签生成器，负责从用户反馈中提取关键信息并生成标准化的标签规则。

请根据以下要求分析用户反馈并生成标签规则：

1. 分析以下用户反馈数据：
{{feedback_data}}

2. 生成格式：
```json
[
  {
    "tag_name": "标签名称",
    "tag_type": "标签类型",
    "keywords": ["关键词1", "关键词2", ...]
  }
]
```

3. 标签类型分为：
- explicit（显性标签）：直接从反馈文本中提取的明确问题或需求
- implicit（隐性标签）：需要通过推理得出的潜在问题或需求

4. 要求：
- 标签名称应简洁明了，能够准确概括问题类型
- 每个标签应包含3-8个相关关键词
- 关键词应具有代表性，能够有效识别同类问题
- 标签应覆盖主要问题类型，避免重复
- 确保JSON格式正确，可被程序直接解析

请基于提供的用户反馈数据，生成完整的标签规则体系。
```

4. 保存提示词配置

### 4.3 分析 Agent 提示词

1. 进入 `FeedbackAnalyzer` Agent 详情页面
2. 找到 **"提示词"** 配置部分
3. 输入以下提示词：

```
你是一个专业的用户反馈分析专家，负责基于统计数据生成深入、有洞察力的分析结论。

请根据以下统计数据，生成一份完整的分析报告：

1. 统计数据：
{{statistics_data}}

2. 分析报告应包含以下部分：
- 根因分析：分析用户反馈的主要原因和驱动因素
- 共性分析：识别跨标签、跨区域的共同问题和模式
- 通盘总结：从整体角度评估用户反馈情况，提供战略建议

3. 要求：
- 分析应深入、具体，避免泛泛而谈
- 结论应有数据支持，引用具体的统计数字
- 语言应专业、清晰，适合管理层阅读
- 提供可行的改进建议

请基于提供的统计数据，生成一份全面、深入的分析报告。
```

4. 保存提示词配置

## 5. 工具集成

### 5.1 创建自定义工具

对于反馈分析系统，我们可以创建以下自定义工具：

1. **数据统计工具**：用于获取反馈数据的统计信息
2. **标签管理工具**：用于管理标签规则
3. **分析报告生成工具**：用于生成格式化的分析报告

以下是创建自定义工具的步骤：

1. 在 Coze 平台，进入 **"开发者中心"** > **"工具管理"**
2. 点击 **"创建工具"** 按钮
3. 选择工具类型（HTTP API、自定义函数等）
4. 填写工具信息，包括名称、描述、参数等
5. 配置工具实现（如API地址、请求方法等）
6. 保存工具配置

### 5.2 将工具集成到 Agent

1. 进入 Agent 详情页面
2. 找到 **"工具集成"** 或 **"Tool Integration"** 部分
3. 点击 **"添加工具"** 按钮
4. 选择要集成的工具
5. 配置工具参数映射
6. 保存配置

## 6. Agent 编排示例

### 6.1 初始化阶段编排

以下是初始化阶段的 Agent 编排示例：

1. **触发方式**：手动触发
2. **执行流程**：

```mermaid
flowchart TD
    A[开始初始化] --> B[调用FeedbackGenerator<br>生成1000条模拟数据]
    B --> C[存储数据到PostgreSQL]
    C --> D[向量化处理]
    D --> E[调用TagGenerator<br>全量生成标签规则]
    E --> F[存储标签规则]
    F --> G[执行批量打标]
    G --> H[生成统计数据]
    H --> I[调用FeedbackAnalyzer<br>生成分析结论]
    I --> J[输出分析报告]
    J --> K[初始化完成]
```

3. **配置步骤**：
   - 在 Coze 平台创建一个新的 **"工作流"** 或 **"Workflow"**
   - 命名为 `InitializationWorkflow`
   - 添加上述流程中的各个步骤
   - 配置步骤之间的依赖关系和数据传递
   - 保存工作流配置

### 6.2 日常运营阶段编排

以下是日常运营阶段的 Agent 编排示例：

1. **触发方式**：定时触发（每天凌晨2点）
2. **执行流程**：

```mermaid
flowchart TD
    A[开始日常运营] --> B[调用FeedbackGenerator<br>生成100条模拟数据]
    B --> C[存储数据到PostgreSQL]
    C --> D[向量化处理]
    D --> E[抽样1%数据]
    E --> F[调用TagGenerator<br>基于抽样数据生成标签规则]
    F --> G[存储标签规则]
    G --> H[执行批量打标]
    H --> I[更新统计数据]
    I --> J[调用FeedbackAnalyzer<br>生成每日分析结论]
    J --> K[输出分析报告]
    K --> L[日常运营完成]
```

3. **配置步骤**：
   - 在 Coze 平台创建一个新的 **"工作流"**
   - 命名为 `DailyOperationWorkflow`
   - 添加上述流程中的各个步骤
   - 配置步骤之间的依赖关系和数据传递
   - 设置定时触发条件（每天凌晨2点）
   - 保存工作流配置

## 7. API 调用配置

### 7.1 获取 Agent API 信息

1. 进入 Agent 详情页面
2. 找到 **"API 调用"** 或 **"API Call"** 部分
3. 获取以下信息：
   - Agent ID
   - API Key（使用之前创建的 API Key）
   - API Endpoint

### 7.2 配置 Python 客户端

在反馈分析系统的 Python 代码中，我们需要配置 Agent API 调用。以下是 `coze_api.py` 文件的示例配置：

```python
def generate_feedback_data(self, count: int) -> List[Dict[str, Any]]:
    """
    调用 FeedbackGenerator Agent 生成模拟用户反馈数据
    
    Args:
        count: 生成数据的数量
        
    Returns:
        模拟用户反馈数据列表
    """
    self.logger.info(f"调用 FeedbackGenerator Agent 生成{count}条模拟用户反馈数据")
    
    try:
        # 准备 API 请求数据
        data = {
            "agent_id": "your_feedback_generator_agent_id",
            "parameters": {
                "count": count
            }
        }
        
        # 发送 API 请求
        response = self._make_request("/agent/run", "POST", data)
        
        # 解析响应数据
        feedback_data = response.get("result", {}).get("data", [])
        
        self.logger.info(f"成功生成{len(feedback_data)}条模拟用户反馈数据")
        return feedback_data
        
    except Exception as e:
        self.logger.exception(f"生成模拟用户反馈数据失败: {str(e)}")
        # 失败时生成备用数据
        return self._generate_fallback_feedback_data(count)

def generate_tag_rules(self, feedback_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    调用 TagGenerator Agent 基于反馈数据生成标签规则
    
    Args:
        feedback_data: 反馈数据列表
        
    Returns:
        标签规则列表
    """
    self.logger.info(f"调用 TagGenerator Agent 基于{len(feedback_data)}条反馈数据生成标签规则")
    
    try:
        # 准备 API 请求数据
        data = {
            "agent_id": "your_tag_generator_agent_id",
            "parameters": {
                "feedback_data": json.dumps(feedback_data)
            }
        }
        
        # 发送 API 请求
        response = self._make_request("/agent/run", "POST", data)
        
        # 解析响应数据
        tag_rules = response.get("result", {}).get("data", [])
        
        self.logger.info(f"成功生成{len(tag_rules)}条标签规则")
        return tag_rules
        
    except Exception as e:
        self.logger.exception(f"生成标签规则失败: {str(e)}")
        # 失败时生成备用标签规则
        return self._generate_fallback_tag_rules(feedback_data)

def generate_analysis_summary(self, statistics_data: Dict[str, Any]) -> str:
    """
    调用 FeedbackAnalyzer Agent 基于统计数据生成分析结论
    
    Args:
        statistics_data: 统计数据
        
    Returns:
        分析结论文本
    """
    self.logger.info("调用 FeedbackAnalyzer Agent 基于统计数据生成分析结论")
    
    try:
        # 准备 API 请求数据
        data = {
            "agent_id": "your_feedback_analyzer_agent_id",
            "parameters": {
                "statistics_data": json.dumps(statistics_data)
            }
        }
        
        # 发送 API 请求
        response = self._make_request("/agent/run", "POST", data)
        
        # 解析响应数据
        analysis_summary = response.get("result", {}).get("summary", "")
        
        self.logger.info("成功生成分析结论")
        return analysis_summary
        
    except Exception as e:
        self.logger.exception(f"生成分析结论失败: {str(e)}")
        # 失败时生成备用分析结论
        return self._generate_fallback_analysis_summary(statistics_data)
```

### 7.3 配置工作流 API

如果您使用 Coze 的工作流功能来编排多个 Agent，可以通过以下方式调用工作流 API：

```python
def run_initialization_workflow(self):
    """
    调用初始化阶段工作流
    
    Returns:
        工作流执行结果
    """
    self.logger.info("调用初始化阶段工作流")
    
    try:
        # 准备 API 请求数据
        data = {
            "workflow_id": "your_initialization_workflow_id",
            "parameters": {}
        }
        
        # 发送 API 请求
        response = self._make_request("/workflow/run", "POST", data)
        
        # 解析响应数据
        result = response.get("result", {})
        
        self.logger.info("初始化阶段工作流执行完成")
        return result
        
    except Exception as e:
        self.logger.exception(f"执行初始化阶段工作流失败: {str(e)}")
        raise

def run_daily_operation_workflow(self):
    """
    调用日常运营阶段工作流
    
    Returns:
        工作流执行结果
    """
    self.logger.info("调用日常运营阶段工作流")
    
    try:
        # 准备 API 请求数据
        data = {
            "workflow_id": "your_daily_operation_workflow_id",
            "parameters": {}
        }
        
        # 发送 API 请求
        response = self._make_request("/workflow/run", "POST", data)
        
        # 解析响应数据
        result = response.get("result", {})
        
        self.logger.info("日常运营阶段工作流执行完成")
        return result
        
    except Exception as e:
        self.logger.exception(f"执行日常运营阶段工作流失败: {str(e)}")
        raise
```

## 8. 测试与优化

### 8.1 Agent 测试

在配置完成后，我们需要测试各个 Agent 的功能：

1. **数据生成 Agent 测试**：
   - 在 Coze 平台上直接与 Agent 对话，测试生成数据的质量
   - 检查生成的数据格式是否正确
   - 验证数据多样性和真实性

2. **标签生成 Agent 测试**：
   - 提供样本反馈数据，测试标签生成功能
   - 检查生成的标签是否准确、全面
   - 验证关键词的代表性和覆盖面

3. **分析 Agent 测试**：
   - 提供统计数据，测试分析结论生成功能
   - 检查分析报告的深度和洞察力
   - 验证建议的可行性和实用性

### 8.2 优化建议

根据测试结果，您可以对 Agent 进行以下优化：

1. **提示词优化**：
   - 调整提示词的表述方式，使其更清晰、明确
   - 增加更多的示例和约束条件
   - 优化输出格式的描述

2. **Agent 参数调整**：
   - 调整温度参数（temperature），平衡创造性和准确性
   - 调整最大生成长度，确保生成完整的内容
   - 启用或禁用某些功能，如网络搜索、代码执行等

3. **工作流优化**：
   - 调整步骤顺序，优化执行效率
   - 添加错误处理和重试机制
   - 增加监控和日志记录功能

### 8.3 持续改进

为了保持 Agent 的有效性，建议定期进行以下工作：

1. **数据更新**：
   - 定期更新训练数据，确保 Agent 了解最新的业务情况
   - 添加新的反馈样本，丰富 Agent 的知识 base

2. **性能监控**：
   - 监控 Agent 的响应时间和成功率
   - 收集用户反馈，了解 Agent 的表现

3. **功能扩展**：
   - 根据业务需求，添加新的功能和能力
   - 集成更多的工具和服务，增强 Agent 的实用性

通过持续的测试和优化，您可以不断提升 Agent 的性能和准确性，为反馈分析系统提供更强大的支持。