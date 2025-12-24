"""
反馈分析系统主程序入口
"""
import os
import sys
import time
import logging
import schedule
from dotenv import load_dotenv
from loguru import logger

# 加载环境变量
load_dotenv()

# 配置日志
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
logger.remove()
logger.add(
    sys.stdout,
    level=LOG_LEVEL,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
)
logger.add(
    "app.log",
    level=LOG_LEVEL,
    rotation="10 MB",
    retention="7 days",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} - {message}"
)

# 导入应用模块
from app.coze_api import CozeAPI
from app.database import DatabaseManager
from app.vectorization import Vectorizer
from app.batch_tagging import BatchTagger
from app.statistics import StatisticsAnalyzer

# 应用配置
INITIAL_BATCH_SIZE = int(os.getenv("INITIAL_BATCH_SIZE", "1000"))
DAILY_BATCH_SIZE = int(os.getenv("DAILY_BATCH_SIZE", "100"))
SAMPLE_RATE = float(os.getenv("SAMPLE_RATE", "0.01"))


class FeedbackAnalysisSystem:
    """反馈分析系统主类"""
    
    def __init__(self):
        """初始化系统"""
        self.logger = logger.bind(module="main")
        self.logger.info("初始化反馈分析系统...")
        
        # 初始化各个组件
        self.coze_api = CozeAPI()
        self.db_manager = DatabaseManager()
        self.vectorizer = Vectorizer()
        self.batch_tagger = BatchTagger(
            db_manager=self.db_manager,
            vectorizer=self.vectorizer,
            coze_api=self.coze_api
        )
        self.statistics_analyzer = StatisticsAnalyzer(
            db_manager=self.db_manager,
            coze_api=self.coze_api
        )
        
        self.logger.info("系统初始化完成")
    
    def run_initialization(self):
        """执行初始化阶段任务"""
        self.logger.info("开始执行初始化阶段任务...")
        
        try:
            # 1. 生成初始模拟数据
            self.logger.info(f"生成{INITIAL_BATCH_SIZE}条初始模拟反馈数据...")
            feedback_data = self.coze_api.generate_feedback_data(INITIAL_BATCH_SIZE)
            
            # 2. 存储初始数据到PostgreSQL
            self.logger.info("存储初始数据到PostgreSQL...")
            feedback_ids = self.db_manager.store_feedback_data(feedback_data)
            
            # 3. 向量化初始数据
            self.logger.info("向量化初始反馈数据...")
            self.vectorizer.vectorize_feedback_batch(feedback_ids)
            
            # 4. 全量生成标签规则
            self.logger.info("全量生成标签规则...")
            self.batch_tagger.generate_tag_rules_full()
            
            # 5. 批量打标
            self.logger.info("执行全量批量打标...")
            self.batch_tagger.perform_batch_tagging(feedback_ids)
            
            # 6. 生成初始统计数据
            self.logger.info("生成初始统计数据...")
            self.statistics_analyzer.generate_statistics()
            
            # 7. 生成分析结论
            self.logger.info("生成管理层分析结论...")
            analysis_result = self.statistics_analyzer.generate_analysis_summary()
            self.logger.info(f"初始化阶段分析结论: {analysis_result}")
            
            self.logger.success("初始化阶段任务执行完成")
            
        except Exception as e:
            self.logger.exception(f"初始化阶段任务执行失败: {str(e)}")
            raise
    
    def run_daily_process(self):
        """执行日常运营阶段任务"""
        self.logger.info("开始执行日常运营阶段任务...")
        
        try:
            # 1. 生成每日模拟数据
            self.logger.info(f"生成{DAILY_BATCH_SIZE}条每日模拟反馈数据...")
            feedback_data = self.coze_api.generate_feedback_data(DAILY_BATCH_SIZE)
            
            # 2. 存储每日数据到PostgreSQL
            self.logger.info("存储每日数据到PostgreSQL...")
            feedback_ids = self.db_manager.store_feedback_data(feedback_data)
            
            # 3. 向量化每日数据
            self.logger.info("向量化每日反馈数据...")
            self.vectorizer.vectorize_feedback_batch(feedback_ids)
            
            # 4. 抽样生成标签规则
            self.logger.info(f"抽样{int(DAILY_BATCH_SIZE * SAMPLE_RATE)}条数据生成标签规则...")
            sample_ids = self.db_manager.get_feedback_sample(feedback_ids, SAMPLE_RATE)
            self.batch_tagger.generate_tag_rules_sample(sample_ids)
            
            # 5. 批量打标
            self.logger.info("执行每日批量打标...")
            self.batch_tagger.perform_batch_tagging(feedback_ids)
            
            # 6. 更新统计数据
            self.logger.info("更新统计数据...")
            self.statistics_analyzer.generate_statistics()
            
            # 7. 生成每日分析结论
            self.logger.info("生成每日管理层分析结论...")
            analysis_result = self.statistics_analyzer.generate_analysis_summary()
            self.logger.info(f"日常运营阶段分析结论: {analysis_result}")
            
            self.logger.success("日常运营阶段任务执行完成")
            
        except Exception as e:
            self.logger.exception(f"日常运营阶段任务执行失败: {str(e)}")
            raise
    
    def start_scheduler(self):
        """启动定时任务调度器"""
        self.logger.info("启动定时任务调度器...")
        
        # 配置每日执行任务（例如每天凌晨2点执行）
        schedule.every().day.at("02:00").do(self.run_daily_process)
        
        self.logger.info("定时任务调度器启动完成，等待执行...")
        
        # 保持程序运行
        while True:
            schedule.run_pending()
            time.sleep(60)


def main():
    """主函数"""
    try:
        # 初始化系统
        system = FeedbackAnalysisSystem()
        
        # 检查是否需要执行初始化
        if len(sys.argv) > 1 and sys.argv[1] == "--init":
            system.run_initialization()
        else:
            # 启动定时任务调度器
            system.start_scheduler()
            
    except KeyboardInterrupt:
        logger.info("程序被用户中断")
    except Exception as e:
        logger.exception(f"程序执行失败: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()