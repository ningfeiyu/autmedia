"""
main.py — 系统主入口
=====================================
AI自媒体自动赚钱系统 (AI Media Automation System)
主要交互界面，支持手动触发和启动自动调度
"""

import sys
import os
import argparse
from datetime import datetime

# 确保当前目录在路径中
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import trend_collector
import content_generator
import rewriter
import publisher
import analytics
import scheduler

BANNER = r"""
    ___    ____   __  ___           ___           
   /   |  /  _/  /  |/  /___  ____/ (_)___ _     
  / /| |  / /   / /|_/ / __ \/ __  / / __ `/     
 / ___ |_/ /   / /  / / /_/ / /_/ / / /_/ /      
/_/  |_/___/  /_/  /_/\____/\__,_/_/\__,_/       
    _____           __                 
   / ___/__  ______/ /____  ____ ___   
   \__ \/ / / / ___/ __/ _ \/ __ `__ \  
  ___/ / /_/ (__  ) /_/  __/ / / / / /  
 /____/\\__, /____/\__/\___/_/ /_/ /_/   
       /____/      VERSION 1.0 (PRO)
"""

def run_once():
    """执行一次完整的自动化流程"""
    print("\n" + "="*50)
    print(f"🚀 [{datetime.now():%H:%M:%S}] 正在启动手动全流程执行...")
    print("="*50)
    
    # 1. 趋势采集
    trends = trend_collector.collect_all_trends(limit_per_source=2)
    trend_collector.save_trends(trends)
    
    # 2. 生成 
    contents = content_generator.generate_from_trends(trends[:2])
    content_generator.save_contents(contents)
    
    # 3. 改写
    variants = rewriter.rewrite_batch(contents, num_variants=2)
    rewriter.save_rewrites(variants)
    
    # 4. 发布
    # 选 3 篇发布
    log = publisher.batch_publish(variants[:3], interval_sec=1.0)
    
    # 5. 分析
    analytics.generate_report()
    
    print("\n" + "="*50)
    print("✅ 单次运行已圆满完成！")
    print("="*50)

def show_status():
    """查看系统当前数据概况"""
    trends = trend_collector.load_trends(limit=5)
    contents = content_generator.load_contents()
    report = analytics.load_publish_log()
    
    print("\n--- 📈 系统概况 ---")
    print(f"🔥 热点库数量: {len(trends)}+")
    print(f"📄 内容库数量: {len(contents)}+")
    print(f"📤 累计发布数: {len(report)}")
    
    print("\n--- 🏆 最近爆款预估 ---")
    top_list = analytics.get_top_performing_contents(3)
    for i, t in enumerate(top_list, 1):
        print(f"  {i}. {t['title'][:30]}... (阅:{t['views']:,})")
    print("-" * 20)

def main():
    parser = argparse.ArgumentParser(description="AI 自媒体自动赚钱系统")
    parser.add_argument('mode', choices=['once', 'start', 'status', 'clean'], 
                        help='运行模式: once(运行一次), start(启动定时调度), status(查看数据), clean(清理数据)')
    
    print(BANNER)
    
    if len(sys.argv) == 1:
        parser.print_help()
        return

    args = parser.parse_args()

    # 创建必要目录
    os.makedirs("data", exist_ok=True)
    os.makedirs("logs", exist_ok=True)

    if args.mode == 'once':
        run_once()
    elif args.mode == 'start':
        print("\n[System] 🤖 自动化调度已开启，请保持程序运行。")
        scheduler.start_scheduler()
    elif args.mode == 'status':
        show_status()
    elif args.mode == 'clean':
        confirm = input("⚠️  确定要删除 data 目录下的所有数据吗？(y/n): ")
        if confirm.lower() == 'y':
            import shutil
            if os.path.exists("data"):
                shutil.rmtree("data")
            print("🧹 数据已清理。")
        else:
            print("取消清理。")

if __name__ == "__main__":
    main()
