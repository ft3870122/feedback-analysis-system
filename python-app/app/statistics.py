"""
统计分析模块
"""
import os
import re
import json
from typing import List, Dict, Any, Optional
from collections import Counter
from loguru import logger
from pydantic import BaseModel, Field


class StatisticsAnalyzer:
    """统计分析类，用于生成统计数据和分析结论"""
    
    def __init__(self, db_manager=None, coze_api=None):
        """
        初始化统计分析器
        
        Args:
            db_manager: 数据库管理器实例
            coze_api: Coze API实例
        """
        self.logger = logger.bind(module="statistics")
        
        self.db_manager = db_manager
        self.coze_api = coze_api
        
        if self.db_manager is None:
            self.logger.error("数据库管理器未提供")
            raise ValueError("数据库管理器未提供")
        
        if self.coze_api is None:
            self.logger.error("Coze API未提供")
            raise ValueError("Coze API未提供")
        
        self.logger.info("统计分析器初始化完成")
    
    def extract_keywords(self, text: str) -> List[str]:
        """
        从文本中提取关键词
        
        Args:
            text: 输入文本
            
        Returns:
            关键词列表
        """
        if not text:
            return []
        
        # 简单的关键词提取逻辑（实际项目中应使用更复杂的NLP方法）
        # 这里我们使用正则表达式提取中文词语和英文单词
        
        # 提取中文词语
        chinese_words = re.findall(r'[\u4e00-\u9fa5]{2,}', text)
        
        # 提取英文单词
        english_words = re.findall(r'[a-zA-Z]{2,}', text)
        
        # 合并结果
        keywords = chinese_words + english_words
        
        return keywords
    
    def generate_statistics(self) -> Dict[str, Any]:
        """
        生成统计数据
        
        Returns:
            统计数据字典
        """
        self.logger.info("开始生成统计数据")
        
        statistics_data = {
            "total_feedback": 0,
            "tag_statistics": [],
            "region_statistics": [],
            "keyword_statistics": []
        }
        
        try:
            # 获取所有反馈数据
            if self.db_manager.pg_conn.closed:
                self.db_manager._reconnect_postgres()
            
            with self.db_manager.pg_conn.cursor() as cur:
                # 1. 统计总反馈数
                cur.execute("""
                SELECT COUNT(*) FROM t_customer_feedback
                """)
                total_feedback = cur.fetchone()[0]
                statistics_data["total_feedback"] = total_feedback
                
                self.logger.info(f"总反馈数: {total_feedback}")
                
                # 2. 统计标签分布
                cur.execute("""
                SELECT tr.id, tr.tag_name, tr.tag_type, COUNT(ft.id) as count
                FROM t_tag_rule_pg tr
                LEFT JOIN t_feedback_tag_pg ft ON tr.id = ft.tag_id
                GROUP BY tr.id, tr.tag_name, tr.tag_type
                ORDER BY count DESC
                """)
                tag_rows = cur.fetchall()
                
                tag_statistics = []
                for row in tag_rows:
                    tag_id, tag_name, tag_type, count = row
                    percentage = (count / total_feedback * 100) if total_feedback > 0 else 0
                    
                    tag_statistics.append({
                        "tag_id": tag_id,
                        "tag_name": tag_name,
                        "tag_type": tag_type,
                        "count": count,
                        "percentage": percentage
                    })
                
                statistics_data["tag_statistics"] = tag_statistics
                
                self.logger.info(f"标签统计: {len(tag_statistics)}个标签")
                
                # 3. 统计区域分布
                cur.execute("""
                SELECT user_region, COUNT(*) as count
                FROM t_customer_feedback
                GROUP BY user_region
                ORDER BY count DESC
                """)
                region_rows = cur.fetchall()
                
                region_statistics = []
                for row in region_rows:
                    region, count = row
                    percentage = (count / total_feedback * 100) if total_feedback > 0 else 0
                    
                    region_statistics.append({
                        "region": region,
                        "count": count,
                        "percentage": percentage
                    })
                
                statistics_data["region_statistics"] = region_statistics
                
                self.logger.info(f"区域统计: {len(region_statistics)}个区域")
                
                # 4. 提取关键词并统计
                cur.execute("""
                SELECT feedback_text FROM t_customer_feedback
                """)
                feedback_texts = [row[0] for row in cur.fetchall() if row[0]]
                
                # 提取所有关键词
                all_keywords = []
                for text in feedback_texts:
                    keywords = self.extract_keywords(text)
                    all_keywords.extend(keywords)
                
                # 统计关键词频率
                keyword_counter = Counter(all_keywords)
                keyword_statistics = []
                
                # 取前20个最常见的关键词
                for keyword, count in keyword_counter.most_common(20):
                    percentage = (count / len(feedback_texts) * 100) if feedback_texts else 0
                    
                    keyword_statistics.append({
                        "keyword": keyword,
                        "count": count,
                        "percentage": percentage
                    })
                
                statistics_data["keyword_statistics"] = keyword_statistics
                
                self.logger.info(f"关键词统计: {len(keyword_statistics)}个关键词")
            
            # 存储统计数据到MySQL
            self.db_manager.store_statistics(statistics_data)
            
            self.logger.info("统计数据生成完成")
            
            return statistics_data
            
        except Exception as e:
            self.logger.exception(f"生成统计数据失败: {str(e)}")
            raise
    
    def generate_analysis_summary(self) -> str:
        """
        生成分析结论摘要
        
        Returns:
            分析结论文本
        """
        self.logger.info("开始生成分析结论摘要")
        
        try:
            # 获取最新的统计数据
            statistics_data = self.generate_statistics()
            
            # 调用Coze API生成分析结论
            analysis_summary = self.coze_api.generate_analysis_summary(statistics_data)
            
            self.logger.info("分析结论摘要生成完成")
            
            return analysis_summary
            
        except Exception as e:
            self.logger.exception(f"生成分析结论摘要失败: {str(e)}")
            raise
    
    def generate_detailed_analysis(self) -> Dict[str, Any]:
        """
        生成详细的分析报告
        
        Returns:
            详细分析报告
        """
        self.logger.info("开始生成详细分析报告")
        
        try:
            # 获取统计数据
            statistics_data = self.generate_statistics()
            
            # 生成详细分析
            detailed_analysis = {
                "statistics": statistics_data,
                "summary": self.coze_api.generate_analysis_summary(statistics_data),
                "recommendations": self.generate_recommendations(statistics_data),
                "trends": self.analyze_trends(statistics_data)
            }
            
            self.logger.info("详细分析报告生成完成")
            
            return detailed_analysis
            
        except Exception as e:
            self.logger.exception(f"生成详细分析报告失败: {str(e)}")
            raise
    
    def generate_recommendations(self, statistics_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        基于统计数据生成改进建议
        
        Args:
            statistics_data: 统计数据
            
        Returns:
            改进建议列表
        """
        recommendations = []
        
        # 基于标签统计生成建议
        tag_statistics = statistics_data.get("tag_statistics", [])
        if tag_statistics:
            top_tags = tag_statistics[:3]
            
            for tag in top_tags:
                if tag["percentage"] > 10:  # 只对占比超过10%的问题提供建议
                    recommendation = {
                        "tag": tag["tag_name"],
                        "priority": "高" if tag["percentage"] > 20 else "中",
                        "suggestion": f"针对{tag['tag_name']}问题，建议优先进行优化，当前占比{tag['percentage']:.1f}%"
                    }
                    recommendations.append(recommendation)
        
        # 基于区域统计生成建议
        region_statistics = statistics_data.get("region_statistics", [])
        if region_statistics and len(region_statistics) > 1:
            top_region = region_statistics[0]
            second_region = region_statistics[1]
            
            if top_region["percentage"] > second_region["percentage"] * 2:
                recommendations.append({
                    "region": top_region["region"],
                    "priority": "中",
                    "suggestion": f"{top_region['region']}地区反馈量明显高于其他地区（占比{top_region['percentage']:.1f}%），建议针对该地区用户进行专项调研"
                })
        
        # 基于关键词统计生成建议
        keyword_statistics = statistics_data.get("keyword_statistics", [])
        if keyword_statistics:
            negative_keywords = ["慢", "卡顿", "复杂", "麻烦", "不直观", "错误", "崩溃"]
            
            for keyword_data in keyword_statistics:
                keyword = keyword_data["keyword"]
                if keyword in negative_keywords and keyword_data["percentage"] > 5:
                    recommendations.append({
                        "keyword": keyword,
                        "priority": "高",
                        "suggestion": f"关键词'{keyword}'出现频率较高（{keyword_data['percentage']:.1f}%），建议重点关注相关问题"
                    })
        
        return recommendations
    
    def analyze_trends(self, statistics_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        分析趋势
        
        Args:
            statistics_data: 统计数据
            
        Returns:
            趋势分析结果
        """
        # 这里简化处理，实际项目中应该比较不同时间段的数据
        trends = {
            "overall_trend": "稳定",
            "tag_trends": [],
            "region_trends": []
        }
        
        # 分析标签趋势
        tag_statistics = statistics_data.get("tag_statistics", [])
        for tag in tag_statistics[:5]:  # 只分析前5个标签
            if tag["percentage"] > 20:
                trend = "上升" if tag["count"] > 100 else "稳定"
            else:
                trend = "稳定"
            
            trends["tag_trends"].append({
                "tag": tag["tag_name"],
                "trend": trend,
                "current_percentage": tag["percentage"]
            })
        
        return trends