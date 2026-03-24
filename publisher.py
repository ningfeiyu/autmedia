"""
publisher.py — 多平台发布模块
=================================
模拟向微信公众号、抖音、小红书、知乎等平台发布内容
所有 API 为 Mock，添加了真实接口替换说明
单独运行测试: python publisher.py
"""

import json
import os
import random
import time
from datetime import datetime
from typing import Optional

PUBLISH_LOG = "data/publish_log.json"

# ========== 平台配置 ==========
PLATFORMS = {
    "wechat":    {"name": "微信公众号", "max_words": 5000, "types": ["article"]},
    "douyin":    {"name": "抖音",       "max_words": 1000, "types": ["video_script"]},
    "xiaohongshu": {"name": "小红书",   "max_words": 1000, "types": ["article", "video_script"]},
    "zhihu":     {"name": "知乎",       "max_words": 5000, "types": ["article"]},
    "toutiao":   {"name": "今日头条",   "max_words": 3000, "types": ["article"]},
    "bilibili":  {"name": "B站",        "max_words": 1000, "types": ["video_script"]},
}


# =====================================================================
#  Mock 发布器（每个平台一个函数，可单独替换为真实实现）
# =====================================================================

def publish_to_wechat(content: dict, account_id: str = "default") -> dict:
    """
    发布到微信公众号
    真实接口: POST https://api.weixin.qq.com/cgi-bin/draft/add
    需要: access_token (OAuth2)
    """
    # 模拟网络延迟
    time.sleep(random.uniform(0.1, 0.5))
    # 模拟偶发失败 (10% 概率)
    if random.random() < 0.10:
        raise ConnectionError("微信 API 超时，请稍后重试")
    return {
        "platform": "wechat",
        "account_id": account_id,
        "article_id": f"wx_{random.randint(100000, 999999)}",
        "url": f"https://mp.weixin.qq.com/s/{random.randint(10**10,10**11)}",
        "status": "success",
    }


def publish_to_douyin(content: dict, account_id: str = "default") -> dict:
    """
    发布到抖音
    真实接口: POST https://open.douyin.com/api/douyin/v1/video/create/
    需要: access_token (抖音开放平台 OAuth)
    """
    time.sleep(random.uniform(0.2, 0.8))
    if random.random() < 0.12:
        raise ConnectionError("抖音 API 限流，稍候重试")
    return {
        "platform": "douyin",
        "account_id": account_id,
        "item_id": f"dy_{random.randint(10**12, 10**13)}",
        "url": f"https://v.douyin.com/{random.randint(10**6, 10**7)}",
        "status": "success",
    }


def publish_to_xiaohongshu(content: dict, account_id: str = "default") -> dict:
    """
    发布到小红书
    真实接口: 目前无官方 API，需使用 Playwright 模拟浏览器操作
    参考: https://github.com/hankchanocd/xiaohongshu-publisher
    """
    time.sleep(random.uniform(0.3, 1.0))
    if random.random() < 0.08:
        raise ConnectionError("小红书登录状态失效")
    return {
        "platform": "xiaohongshu",
        "account_id": account_id,
        "note_id": f"xhs_{random.randint(10**10, 10**11)}",
        "url": f"https://www.xiaohongshu.com/explore/{random.randint(10**10, 10**11)}",
        "status": "success",
    }


def publish_to_zhihu(content: dict, account_id: str = "default") -> dict:
    """
    发布到知乎
    真实接口: POST https://www.zhihu.com/api/v4/articles
    需要: cookie (z_c0)
    """
    time.sleep(random.uniform(0.2, 0.6))
    if random.random() < 0.08:
        raise ConnectionError("知乎 Cookie 过期")
    return {
        "platform": "zhihu",
        "account_id": account_id,
        "article_id": f"zh_{random.randint(10**7, 10**8)}",
        "url": f"https://zhuanlan.zhihu.com/p/{random.randint(10**8, 10**9)}",
        "status": "success",
    }


def publish_to_toutiao(content: dict, account_id: str = "default") -> dict:
    """
    发布到今日头条
    真实接口: 头条号开放平台 API
    """
    time.sleep(random.uniform(0.2, 0.5))
    if random.random() < 0.10:
        raise ConnectionError("头条审核队列满")
    return {
        "platform": "toutiao",
        "account_id": account_id,
        "article_id": f"tt_{random.randint(10**12, 10**13)}",
        "url": f"https://toutiao.com/article/{random.randint(10**12, 10**13)}",
        "status": "success",
    }


def publish_to_bilibili(content: dict, account_id: str = "default") -> dict:
    """
    发布到 B 站专栏 / 动态
    真实接口: POST https://api.bilibili.com/x/article/creative/draft/addupdate
    需要: cookie (SESSDATA, bili_jct)
    """
    time.sleep(random.uniform(0.3, 0.8))
    if random.random() < 0.07:
        raise ConnectionError("B站发布频率限制")
    return {
        "platform": "bilibili",
        "account_id": account_id,
        "cvid": f"bili_{random.randint(10**6, 10**7)}",
        "url": f"https://www.bilibili.com/read/cv{random.randint(10**6, 10**7)}",
        "status": "success",
    }


PUBLISHER_MAP = {
    "wechat":      publish_to_wechat,
    "douyin":      publish_to_douyin,
    "xiaohongshu": publish_to_xiaohongshu,
    "zhihu":       publish_to_zhihu,
    "toutiao":     publish_to_toutiao,
    "bilibili":    publish_to_bilibili,
}


# =====================================================================
#  发布主逻辑
# =====================================================================

def publish_content(
    content: dict,
    platforms: list[str] = None,
    account_id: str = "account_1",
    max_retries: int = 2,
) -> dict:
    """
    将单篇内容发布到指定平台列表
    :param content: 内容字典
    :param platforms: 目标平台列表，默认发布到所有兼容平台
    :param account_id: 账号标识（支持矩阵多账号）
    :param max_retries: 失败重试次数
    :return: 发布结果汇总
    """
    if platforms is None:
        content_type = content.get("type", "article")
        platforms = [p for p, cfg in PLATFORMS.items() if content_type in cfg["types"]]

    results = {"content_id": content["id"], "title": content["title"][:40], "platforms": {}}

    for platform in platforms:
        publisher_fn = PUBLISHER_MAP.get(platform)
        if not publisher_fn:
            print(f"  ⚠️  未知平台: {platform}")
            continue

        # 字数截断
        cfg = PLATFORMS[platform]
        body = content.get("body", "")
        if len(body) > cfg["max_words"]:
            body = body[:cfg["max_words"]] + "\n...(更多内容见原文)"

        for attempt in range(1, max_retries + 1):
            try:
                resp = publisher_fn(content, account_id=account_id)
                resp["published_at"] = datetime.now().isoformat()
                results["platforms"][platform] = resp
                print(f"  ✅ [{cfg['name']}] 发布成功 → {resp.get('url', '')}")
                break
            except Exception as e:
                if attempt == max_retries:
                    results["platforms"][platform] = {"status": "failed", "error": str(e)}
                    print(f"  ❌ [{cfg['name']}] 发布失败 ({attempt}次重试): {e}")
                else:
                    print(f"  🔄 [{cfg['name']}] 第{attempt}次重试...")
                    time.sleep(1)

    return results


def batch_publish(
    contents: list[dict],
    platforms: list[str] = None,
    accounts: list[str] = None,
    interval_sec: float = 2.0,
) -> list[dict]:
    """
    批量发布多篇内容（支持账号矩阵轮换）
    :param contents:     内容列表
    :param platforms:    目标平台
    :param accounts:     账号列表（轮换使用）
    :param interval_sec: 发布间隔（防限流）
    :return: 所有发布结果
    """
    if accounts is None:
        accounts = ["account_1"]

    all_results = []
    print(f"\n[publisher] 📤 开始批量发布 {len(contents)} 篇内容...\n")

    for i, content in enumerate(contents):
        account = accounts[i % len(accounts)]  # 账号矩阵轮换
        print(f"  [{i+1}/{len(contents)}] 标题: {content['title'][:40]}  账号: {account}")
        result = publish_content(content, platforms=platforms, account_id=account)
        all_results.append(result)

        if i < len(contents) - 1:
            # 随机间隔，模拟人工发布行为
            sleep_time = interval_sec + random.uniform(0, 1)
            time.sleep(sleep_time)

    save_publish_log(all_results)
    return all_results


def save_publish_log(results: list[dict], filepath: str = PUBLISH_LOG):
    """保存发布日志"""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    existing = []
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            existing = json.load(f)

    merged = results + existing
    merged = merged[:5000]
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)
    print(f"\n[publisher] 💾 发布日志已保存 → {filepath}")


def load_publish_log(filepath: str = PUBLISH_LOG) -> list[dict]:
    """读取发布日志"""
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


# ========== 单独测试入口 ==========
if __name__ == "__main__":
    from trend_collector import collect_all_trends
    from content_generator import generate_from_trends
    from rewriter import rewrite_batch

    print("📤 [publisher] 开始发布测试...\n")
    trends = collect_all_trends(limit_per_source=2)
    contents = generate_from_trends(trends[:2], mode="article")
    rewrites = rewrite_batch(contents, num_variants=1)

    # 发布到指定平台
    all_results = batch_publish(
        rewrites[:2],
        platforms=["zhihu", "toutiao", "xiaohongshu"],
        accounts=["account_1", "account_2"],
        interval_sec=0.5,  # 测试时缩短间隔
    )

    success = sum(
        1 for r in all_results
        for p_result in r.get("platforms", {}).values()
        if p_result.get("status") == "success"
    )
    total = sum(len(r.get("platforms", {})) for r in all_results)
    print(f"\n📊 发布汇总: {success}/{total} 成功")
