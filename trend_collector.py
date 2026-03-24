"""
trend_collector.py — 热点话题抓取模块
=====================================
从模拟数据源抓取热点话题（可替换为真实 API：微博热搜、知乎热榜、今日头条等）
单独运行测试: python trend_collector.py
"""

import json
import random
import time
import os
from datetime import datetime
from typing import Optional

# ========== 配置 ==========
DATA_FILE = "data/trends.json"  # 热点数据持久化路径


# ========== Mock 数据源 ==========
MOCK_HOT_TOPICS = [
    {"title": "DeepSeek R2 发布，性能超越 GPT-5", "category": "科技", "heat": 9800},
    {"title": "A股今日暴涨 3%，外资大举入场", "category": "财经", "heat": 8700},
    {"title": "比特币突破 10 万美元历史新高", "category": "加密货币", "heat": 9200},
    {"title": "AI 取代程序员：哪些岗位最危险？", "category": "职场", "heat": 7600},
    {"title": "马斯克宣布星链二期在华落地合作", "category": "科技", "heat": 7100},
    {"title": "抖音电商 GMV 破万亿，直播卖货新风口", "category": "电商", "heat": 6900},
    {"title": "2026 年最值得学的 10 项副业技能", "category": "副业", "heat": 8800},
    {"title": "ChatGPT-5 多模态演示引爆全网", "category": "AI", "heat": 9500},
    {"title": "香港稳定币政策出台，Web3 大时代来临", "category": "区块链", "heat": 6700},
    {"title": "00 后躺平文化 vs 斜杠青年：你选哪个？", "category": "生活", "heat": 7300},
    {"title": "Sora 视频生成新版惊艳亮相", "category": "AI", "heat": 9100},
    {"title": "副业年入 50 万的普通人都在做什么", "category": "副业", "heat": 8400},
]


def fetch_weibo_hot(limit: int = 10) -> list[dict]:
    """
    抓取微博热搜（当前为 Mock，替换为真实接口见注释）
    真实接口: https://weibo.com/ajax/side/hotSearch
    """
    # TODO: 替换为真实 requests.get 调用
    topics = random.sample(MOCK_HOT_TOPICS, min(limit, len(MOCK_HOT_TOPICS)))
    for t in topics:
        t["source"] = "微博"
        t["heat"] = t["heat"] + random.randint(-500, 500)
    return topics


def fetch_zhihu_hot(limit: int = 10) -> list[dict]:
    """
    抓取知乎热榜（当前为 Mock）
    真实接口: https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total
    """
    topics = random.sample(MOCK_HOT_TOPICS, min(limit, len(MOCK_HOT_TOPICS)))
    for t in topics:
        t["source"] = "知乎"
        t["heat"] = t["heat"] + random.randint(-300, 300)
    return topics


def fetch_toutiao_hot(limit: int = 10) -> list[dict]:
    """
    抓取今日头条热榜（当前为 Mock）
    真实接口: https://www.toutiao.com/hot-event/hot-board/
    """
    topics = random.sample(MOCK_HOT_TOPICS, min(limit, len(MOCK_HOT_TOPICS)))
    for t in topics:
        t["source"] = "头条"
        t["heat"] = t["heat"] + random.randint(-200, 200)
    return topics


def collect_all_trends(limit_per_source: int = 5) -> list[dict]:
    """
    从所有数据源汇总热点，去重后按热度排序
    返回: 带时间戳的热点列表
    """
    all_topics = []
    all_topics.extend(fetch_weibo_hot(limit_per_source))
    all_topics.extend(fetch_zhihu_hot(limit_per_source))
    all_topics.extend(fetch_toutiao_hot(limit_per_source))

    # 按标题去重（保留热度最高的）
    seen = {}
    for t in all_topics:
        title = t["title"]
        if title not in seen or t["heat"] > seen[title]["heat"]:
            seen[title] = t

    # 按热度降序排列
    result = sorted(seen.values(), key=lambda x: x["heat"], reverse=True)

    # 附加时间戳
    ts = datetime.now().isoformat()
    for t in result:
        t["collected_at"] = ts
        t["id"] = f"trend_{abs(hash(t['title'])) % 100000}"

    return result


def save_trends(trends: list[dict], filepath: str = DATA_FILE):
    """将热点数据保存到 JSON 文件"""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    # 读取已有数据
    existing = []
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            existing = json.load(f)

    # 合并（按 id 去重）
    merged_ids = {t["id"] for t in existing}
    new_items = [t for t in trends if t["id"] not in merged_ids]
    merged = new_items + existing
    merged = merged[:500]  # 只保留最近 500 条

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)

    print(f"[trend_collector] 💾 保存 {len(new_items)} 条新热点 → {filepath}")


def load_trends(filepath: str = DATA_FILE, limit: int = 20) -> list[dict]:
    """从文件读取历史热点"""
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data[:limit]


# ========== 单独测试入口 ==========
if __name__ == "__main__":
    print("🔍 [trend_collector] 开始抓取热点话题...\n")
    trends = collect_all_trends(limit_per_source=5)
    print(f"✅ 共抓取 {len(trends)} 条热点：\n")
    for i, t in enumerate(trends[:8], 1):
        print(f"  {i:2d}. [{t['source']}] 🔥{t['heat']:,}  {t['title']}")
    save_trends(trends)
    print("\n✅ 热点数据已保存。")
