"""
scheduler.py — 自动化调度系统
=====================================
负责定时驱动整个流水线：抓取 -> 生成 -> 改写 -> 发布 -> 分析 -> 再循环。
使用 APScheduler 管理任务。
单独运行测试: python scheduler.py
"""

import time
import logging
from datetime import datetime
from apscheduler.schedulers.blocking import BlockingScheduler

# 导入其它模块
import trend_collector
import content_generator
import rewriter
import publisher
import analytics

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("scheduler")

def full_pipeline_task():
    """
    核心任务：完整的自媒体自动化流程
    """
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    logger.info(f"🚀 [Pipeline] 开始执行全流程定时任务 - {now}")
    
    try:
        # 1. 采集热点
        logger.info("Step 1: 正在采集全网热点...")
        trends = trend_collector.collect_all_trends(limit_per_source=3)
        trend_collector.save_trends(trends)
        
        # 2. 生成内容 (取前 3 个最热的)
        logger.info("Step 2: 正在根据热点生成 AI 内容...")
        new_contents = content_generator.generate_from_trends(trends[:3], mode="both")
        content_generator.save_contents(new_contents)
        
        # 3. 内容改写 (生成不同版本)
        logger.info("Step 3: 正在执行差异化改写...")
        rewritten_list = rewriter.rewrite_batch(new_contents, num_variants=2)
        rewriter.save_rewrites(rewritten_list)
        
        # 4. 发布内容 (选择几个改写版本发布)
        logger.info("Step 4: 正在推送到各个社交平台...")
        # 模拟矩阵账号
        accounts = ["matrix_tech_01", "matrix_money_02", "matrix_ai_03"]
        publish_results = publisher.batch_publish(
            rewritten_list[:4], 
            accounts=accounts,
            interval_sec=5.0
        )
        
        # 5. 数据分析
        logger.info("Step 5: 正在进行数据回填与报表分析...")
        analytics.generate_report()
        
        logger.info("✅ [Pipeline] 定时任务执行完毕，等待下一次循环。")
        
    except Exception as e:
        logger.error(f"❌ [Pipeline] 任务执行出错: {str(e)}", exc_info=True)


def analytics_only_task():
    """
    辅助任务：仅定时刷新数据报表
    """
    logger.info("📊 [Scheduler] 正在单独刷新分析数据...")
    analytics.generate_report()


def start_scheduler():
    """启动调度器"""
    scheduler = BlockingScheduler()
    
    # 设置定时规则
    # 1. 每隔 4 小时执行一次完整流水线
    scheduler.add_job(full_pipeline_task, 'interval', hours=4, next_run_time=datetime.now())
    
    # 2. 每天凌晨 1 点对前一天数据做总分析
    scheduler.add_job(analytics_only_task, 'cron', hour=1)
    
    logger.info("🕰️  [Scheduler] 系统调度已启动，进入监听状态...")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("⏹️  [Scheduler] 已停止运行。")


if __name__ == "__main__":
    start_scheduler()
