"""
Coze API 交互模块
"""
import os
import json
import time
import random
import logging
from typing import List, Dict, Any, Optional
import requests
from loguru import logger
from pydantic import BaseModel, Field


class CozeAPI:
    """Coze API 交互类"""
    
    def __init__(self):
        """初始化Coze API客户端"""
        self.logger = logger.bind(module="coze_api")
        self.api_key = os.getenv("COZE_API_KEY")
        self.api_base_url = os.getenv("COZE_API_BASE_URL", "https://api.coze.com/v1")
        
        if not self.api_key:
            raise ValueError("COZE_API_KEY 环境变量未设置")
        
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        self.logger.info("Coze API客户端初始化完成")
    
    def _make_request(self, endpoint: str, method: str = "POST", data: Optional[Dict] = None) -> Dict:
        """
        发送API请求
        
        Args:
            endpoint: API端点
            method: 请求方法
            data: 请求数据
            
        Returns:
            API响应数据
        """
        url = f"{self.api_base_url}{endpoint}"
        self.logger.debug(f"发送{method}请求到 {url}")
        
        try:
            if method == "POST":
                response = requests.post(url, headers=self.headers, json=data, timeout=30)
            elif method == "GET":
                response = requests.get(url, headers=self.headers, params=data, timeout=30)
            else:
                raise ValueError(f"不支持的请求方法: {method}")
            
            response.raise_for_status()
            result = response.json()
            
            self.logger.debug(f"API响应: {json.dumps(result)[:200]}...")
            return result
            
        except requests.exceptions.RequestException as e:
            self.logger.exception(f"API请求失败: {str(e)}")
            raise
        except Exception as e:
            self.logger.exception(f"API请求处理失败: {str(e)}")
            raise
    
    def generate_feedback_data(self, count: int) -> List[Dict[str, Any]]:
        """
        生成模拟用户反馈数据
        
        Args:
            count: 生成数据的数量
            
        Returns:
            模拟用户反馈数据列表
        """
        self.logger.info(f"生成{count}条模拟用户反馈数据")
        
        # 模拟数据生成（实际项目中应调用Coze API）
        # 这里使用模拟数据代替API调用
        feedback_data = []
        
        # 模拟反馈类型和内容
        feedback_types = [
            {"type": "功能建议", "keywords": ["希望增加", "建议添加", "功能缺失", "如果有", "就好了"]},
            {"type": "性能问题", "keywords": ["卡顿", "慢", "延迟", "加载时间长", "反应慢"]},
            {"type": "界面问题", "keywords": ["界面", "布局", "按钮", "颜色", "字体", "看不清"]},
            {"type": "使用困难", "keywords": ["不会用", "找不到", "复杂", "麻烦", "不直观"]},
            {"type": "错误报告", "keywords": ["错误", "崩溃", "无法", "失败", "异常"]},
            {"type": "其他问题", "keywords": ["其他", "建议", "意见", "反馈"]}
        ]
        
        # 模拟用户区域
        regions = ["北京", "上海", "广州", "深圳", "杭州", "成都", "武汉", "西安", "南京", "其他"]
        
        # 模拟反馈内容模板
        templates = [
            "{keyword}{content}",
            "{content}，{keyword}",
            "{keyword}，{content}",
            "{content}。{keyword}"
        ]
        
        # 模拟具体内容
        contents = [
            "这个功能对我很重要",
            "希望能尽快优化",
            "影响了我的使用体验",
            "建议参考其他产品的设计",
            "期待下个版本能改进",
            "希望能重视这个问题",
            "已经反馈过很多次了",
            "严重影响工作效率",
            "希望能得到回复",
            "建议增加用户调研"
        ]
        
        for i in range(count):
            feedback_type = random.choice(feedback_types)
            keyword = random.choice(feedback_type["keywords"])
            template = random.choice(templates)
            content = random.choice(contents)
            
            feedback_text = template.format(keyword=keyword, content=content)
            
            # 生成过去30天内的随机时间
            days_ago = random.randint(0, 30)
            feedback_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time() - days_ago * 24 * 3600))
            
            feedback_data.append({
                "feedback_text": feedback_text,
                "user_region": random.choice(regions),
                "feedback_time": feedback_time,
                "feedback_type": feedback_type["type"]
            })
        
        self.logger.info(f"成功生成{len(feedback_data)}条模拟用户反馈数据")
        return feedback_data
    
    def generate_tag_rules(self, feedback_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        基于反馈数据生成标签规则
        
        Args:
            feedback_data: 反馈数据列表
            
        Returns:
            标签规则列表
        """
        self.logger.info(f"基于{len(feedback_data)}条反馈数据生成标签规则")
        
        # 模拟标签规则生成（实际项目中应调用Coze API）
        tag_rules = []
        
        # 预定义的标签规则模板
        predefined_tags = [
            {"name": "功能建议", "type": "explicit", "keywords": ["建议", "增加", "添加", "希望", "如果有"]},
            {"name": "性能问题", "type": "explicit", "keywords": ["卡顿", "慢", "延迟", "加载时间长", "反应慢"]},
            {"name": "界面优化", "type": "explicit", "keywords": ["界面", "布局", "按钮", "颜色", "字体"]},
            {"name": "使用体验", "type": "implicit", "keywords": ["不会用", "找不到", "复杂", "麻烦", "不直观"]},
            {"name": "错误报告", "type": "explicit", "keywords": ["错误", "崩溃", "无法", "失败", "异常"]},
            {"name": "客服咨询", "type": "implicit", "keywords": ["咨询", "问题", "帮助", "怎么", "如何"]},
            {"name": "投诉建议", "type": "implicit", "keywords": ["投诉", "不满", "失望", "差劲", "糟糕"]},
            {"name": "版本建议", "type": "explicit", "keywords": ["版本", "更新", "升级", "下个版本", "新版本"]}
        ]
        
        # 从预定义标签中随机选择，并可能根据反馈内容动态生成新标签
        for tag in predefined_tags:
            # 检查是否有反馈内容匹配该标签的关键词
            matched_feedback = False
            for feedback in feedback_data:
                for keyword in tag["keywords"]:
                    if keyword in feedback["feedback_text"]:
                        matched_feedback = True
                        break
                if matched_feedback:
                    break
            
            if matched_feedback:
                tag_rules.append({
                    "tag_name": tag["name"],
                    "tag_type": tag["type"],
                    "keywords": tag["keywords"]
                })
        
        # 可能根据反馈内容动态生成一些新标签
        feedback_texts = " ".join([f["feedback_text"] for f in feedback_data])
        
        # 简单的关键词提取逻辑（实际项目中应使用更复杂的NLP方法）
        new_keywords = []
        if "价格" in feedback_texts or "费用" in feedback_texts:
            new_keywords.append({"name": "价格建议", "type": "implicit", "keywords": ["价格", "费用", "太贵", "便宜", "优惠"]})
        
        if "客服" in feedback_texts or "服务" in feedback_texts:
            new_keywords.append({"name": "客服服务", "type": "explicit", "keywords": ["客服", "服务", "态度", "响应", "解决"]})
        
        tag_rules.extend(new_keywords)
        
        self.logger.info(f"成功生成{len(tag_rules)}条标签规则")
        return tag_rules
    
    def generate_analysis_summary(self, statistics_data: Dict[str, Any]) -> str:
        """
        基于统计数据生成分析结论
        
        Args:
            statistics_data: 统计数据
            
        Returns:
            分析结论文本
        """
        self.logger.info("基于统计数据生成分析结论")
        
        # 模拟分析结论生成（实际项目中应调用Coze API）
        
        # 提取关键统计信息
        total_feedback = statistics_data.get("total_feedback", 0)
        tag_statistics = statistics_data.get("tag_statistics", [])
        region_statistics = statistics_data.get("region_statistics", [])
        keyword_statistics = statistics_data.get("keyword_statistics", [])
        
        # 生成根因分析
        top_tags = sorted(tag_statistics, key=lambda x: x["count"], reverse=True)[:3]
        root_causes = []
        for tag in top_tags:
            if tag["tag_type"] == "explicit":
                root_causes.append(f"功能层面：{tag['tag_name']}问题占比{tag['percentage']:.1f}%")
            else:
                root_causes.append(f"体验层面：{tag['tag_name']}问题占比{tag['percentage']:.1f}%")
        
        # 生成共性分析
        common_patterns = []
        if keyword_statistics:
            top_keywords = sorted(keyword_statistics, key=lambda x: x["count"], reverse=True)[:3]
            common_patterns.append(f"用户普遍关注的关键词：{', '.join([k['keyword'] for k in top_keywords])}")
        
        if region_statistics:
            top_regions = sorted(region_statistics, key=lambda x: x["count"], reverse=True)[:3]
            common_patterns.append(f"反馈主要来自：{', '.join([r['region'] for r in top_regions])}")
        
        # 生成通盘总结
        summary = f"""
# 用户反馈分析报告

## 根因分析
{chr(10).join([f"- {cause}" for cause in root_causes])}

## 共性分析
{chr(10).join([f"- {pattern}" for pattern in common_patterns])}

## 通盘总结
1. 本次共分析{total_feedback}条用户反馈，涵盖{len(tag_statistics)}个标签类别
2. 主要问题集中在{top_tags[0]['tag_name']}（{top_tags[0]['percentage']:.1f}%）、{top_tags[1]['tag_name']}（{top_tags[1]['percentage']:.1f}%）和{top_tags[2]['tag_name']}（{top_tags[2]['percentage']:.1f}%）
3. 建议优先解决{top_tags[0]['tag_name']}问题，提升用户体验
4. 针对{top_regions[0]['region']}地区用户反馈较多的情况，建议进行专项调研
5. 关键词"{top_keywords[0]['keyword']}"出现频率最高，建议重点关注相关功能优化
"""
        
        self.logger.info("成功生成分析结论")
        return summary