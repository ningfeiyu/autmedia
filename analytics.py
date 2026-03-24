"""
analytics.py — 数据分析与反馈模块
=====================================
模拟抓取发布后的阅读量、点赞、转发等数据，并自动筛选爆款内容。
可以根据表现好的内容特征（关键词、模型、策略）指导后续生产。
单独运行测试: python analytics.py
"""

import json
import os
import random
from datetime import datetime

PUBLISH_LOG = "data/publish_log.json"
ANALYTICS_FILE = "data/analytics_report.json"

# ========== 模拟数据特征 ==========
# 某些关键词或平台天然带有更高流量权重
PLATFORM_WEIGHTS = {
    "wechat": 1.2,
    "douyin": 5.0,        # 视频类流量基数大
    "xiaohongshu": 2.5,
    "zhihu": 0.8,
    "toutiao": 2.2,
    "bilibili": 3.5,
}

KEYWORD_BOOSTS = ["DeepSeek", "AI", "比特币", "副业", "暴涨"]


def simulate_performance(publish_record: dict) -> dict:
    """
    为单条发布记录模拟产生交互数据（阅读量、点赞等）
    """
    platform = publish_record.get("platform", "unknown")
    weight = PLATFORM_WEIGHTS.get(platform, 1.0)
    
    # 获取原始内容信息（从标题识别关键词）
    title = publish_record.get("title", "")
    is_hot_topic = any(kw in title for kw in KEYWORD_BOOSTS)
    boost = 2.0 if is_hot_topic else 1.0
    
    # 随机生成数据
    views = int(random.lognormvariate(5, 2) * weight * boost)
    likes = int(views * random.uniform(0.01, 0.05))
    comments = int(likes * random.uniform(0.05, 0.2))
    shares = int(likes * random.uniform(0.02, 0.1))
    
    return {
        "views": views,
        "likes": likes,
        "comments": comments,
        "shares": shares,
        "score": (views * 1 + likes * 10 + comments * 20 + shares * 50) / 100, # 综合权重分数
        "updated_at": datetime.now().isoformat()
    }


def update_all_performance():
    """
    更新发布日志中所有记录的表现数据
    """
    if not os.path.exists(PUBLISH_LOG):
        print(f"⚠️ [analytics] 发布日志不存在: {PUBLISH_LOG}")
        return []
    
    with open(PUBLISH_LOG, "r", encoding="utf-8") as f:
        logs = json.load(f)
    
    print(f"[analytics] 📊 正在分析 {len(logs)} 条发布记录...")
    
    updated_logs = []
    for entry in logs:
        # 如果是单条记录（即 batch_publish 的结果）
        if "platforms" in entry:
            content_id = entry["content_id"]
            title = entry["title"]
            for platform, details in entry["platforms"].items():
                if details.get("status") == "success":
                    # 如果还没有 performance 数据或已过期，则更新
                    if "performance" not in details:
                        details["performance"] = simulate_performance({"platform": platform, "title": title})
            updated_logs.append(entry)
        else:
            updated_logs.append(entry)
            
    with open(PUBLISH_LOG, "w", encoding="utf-8") as f:
        json.dump(updated_logs, f, ensure_ascii=False, indent=2)
    
    return updated_logs


def get_top_performing_contents(limit: int = 5) -> list[dict]:
    """
    获取表现最好的爆款内容（用于再生产）
    """
    if not os.path.exists(PUBLISH_LOG):
        return []
        
    with open(PUBLISH_LOG, "r", encoding="utf-8") as f:
        logs = json.load(f)
    
    flat_results = []
    for entry in logs:
        content_id = entry.get("content_id")
        title = entry.get("title")
        for platform, details in entry.get("platforms", {}).items():
            if "performance" in details:
                perf = details["performance"]
                flat_results.append({
                    "content_id": content_id,
                    "title": title,
                    "platform": platform,
                    "score": perf["score"],
                    "views": perf["views"],
                    "likes": perf["likes"]
                })
                
    # 按分数从高到低排序
    top_results = sorted(flat_results, key=lambda x: x["score"], reverse=True)
    return top_results[:limit]


def generate_report():
    """生成简单的分析报表数据"""
    logs = update_all_performance()
    if not logs: return
    
    total_views = 0
    platform_stats = {}
    
    for entry in logs:
        for platform, details in entry.get("platforms", {}).items():
            if "performance" in details:
                v = details["performance"]["views"]
                total_views += v
                if platform not in platform_stats:
                    platform_stats[platform] = {"views": 0, "count": 0}
                platform_stats[platform]["views"] += v
                platform_stats[platform]["count"] += 1
                
    report = {
        "generated_at": datetime.now().isoformat(),
        "total_views": total_views,
        "platform_distribution": platform_stats,
        "top_contents": get_top_performing_contents(5)
    }
    
    os.makedirs(os.path.dirname(ANALYTICS_FILE), exist_ok=True)
    with open(ANALYTICS_FILE, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"[analytics] ✅ 报表已生成 → {ANALYTICS_FILE}")
    print(f"📈 累计总阅读量: {total_views:,}")
    return report

# ========== 单独测试入口 ==========
if __name__ == "__main__":
    print("📊 [analytics] 开始分析系统数据...\n")
    # 模拟一些历史数据
    if not os.path.exists(PUBLISH_LOG):
        print("❌ 未发现发布日志，请先运行 publisher.py 测试。")
    else:
        report = generate_report()
        print("\n🏆 今日爆款排行榜:")
        for i, item in enumerate(report["top_contents"], 1):
            print(f"  {i}. [{item['platform']}] {item['title'][:30]}... (阅读:{item['views']:,})")
