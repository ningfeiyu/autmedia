"""
content_generator.py — AI 内容生成模块
=========================================
根据热点话题，调用大模型生成结构化内容（文章 / 短视频脚本 / 评论话术）
当前使用 Mock 模板，可替换为 OpenAI / DeepSeek / Qwen API
单独运行测试: python content_generator.py
"""

import json
import os
import random
import hashlib
from datetime import datetime
from typing import Literal

DATA_FILE = "data/contents.json"

# ========== 文章模板 (Mock, 替换为真实 LLM 调用) ==========
ARTICLE_TEMPLATES = [
    """{title}：我研究了30天，发现了这3个秘密

最近"{keyword}"这个话题火爆全网，作为一个深度研究者，我花了30天时间做了深入调研。

## 1. 大多数人不知道的真相
很多人对{keyword}的认知，还停留在表面。事实上，背后有一套完整的逻辑...

## 2. 核心机会在哪里
如果你想在{keyword}这个赛道分一杯羹，最核心的机会其实是：
- 第一：提前布局，比别人快一步
- 第二：聚焦垂直，做深一个细分领域  
- 第三：持续输出，建立个人品牌

## 3. 避坑指南
我见过太多人在{keyword}上踩坑，最常见的错误是...

## 总结
{keyword}的机会窗口不多了。如果你也在关注这个领域，欢迎评论区讨论。

##{keyword} ##AI创业 ##副业""",

    """关于"{title}"，我有话说

今天{keyword}又登上热搜，引发了广泛讨论。

站在行业从业者的角度，我想说几点不一样的看法：

**第一个观点：这不只是表面现象**
{keyword}背后折射出的，是整个行业的结构性变化...

**第二个观点：普通人的机会在哪里**
不要只看大公司怎么做，真正的红利往往在细分市场里...

**第三个观点：未来12个月的预测**
基于目前的趋势，我预测接下来会发生...

你怎么看？评论区见。""",

    """【深度解析】{title}

{keyword}这件事，表面上看是一个孤立事件，但实际上...

一、背景分析
当下的时代背景下，{keyword}的出现有其必然性...

二、影响层面
1. 对普通用户的影响
2. 对行业格局的影响  
3. 对投资逻辑的影响

三、行动建议
如果你想在{keyword}中获益，现在最应该做的是：
✅ 立刻了解基础知识
✅ 找到你的切入角度
✅ 小步快跑，快速验证

结语：机会从来不等人，{keyword}的窗口期只有6-12个月。"""
]

VIDEO_SCRIPT_TEMPLATES = [
    """【标题】{title}

【开场钩子（0-3秒）】
"90%的人不知道，{keyword}正在悄悄改变你的生活！"

【问题引入（3-8秒）】
你有没有发现，最近{keyword}突然火了？
但大多数人都还没意识到这背后的机会...

【核心内容（8-45秒）】
今天我就来给你拆解三个关键点：
第一：{keyword}为什么会在这个时机爆发？
第二：普通人怎么能从中获益？
第三：有哪些坑是一定要避开的？

【行动号召（45-60秒）】
如果你觉得这个内容有用，记得点赞收藏！
评论区告诉我，你最想了解{keyword}的哪个方面？

##{keyword} ##干货分享 ##涨知识""",

    """【爆款脚本模板 - {title}】

开场白：
"等等！先别划走！我就说3秒，你一定没想到{keyword}原来是这样的！"

正文节奏：
🎯 第一秒钩住你 → 提出反常识观点
📊 第二步数据说话 → 用具体数字增强可信度  
💡 第三步给解法 → 实操方案+个人经验
🔥 结尾反转 → 留下悬念，引发评论

文案：
"关于{keyword}，官方不说，大V不讲，但我今天必须告诉你..."
（正文3点core内容，每点15秒，总计60秒）

互动引导：
"学废了吗？点个赞，我们下期继续聊{keyword}的进阶用法！"
"""
]


def _extract_keyword(title: str) -> str:
    """从标题提取核心关键词（简化版，可替换为 NLP 分词）"""
    # 移除常见停用词，取最短的关键词组
    stopwords = ["的", "了", "在", "是", "：", "，", "。", "？", "！", "和", "与"]
    words = title.replace("：", " ").replace("，", " ").split()
    keywords = [w for w in words if len(w) > 1 and w not in stopwords]
    return keywords[0] if keywords else title[:5]


def generate_article(trend: dict) -> dict:
    """
    根据热点生成文章内容
    :param trend: trend_collector 输出的热点字典
    :return: 内容字典
    """
    title = trend["title"]
    keyword = _extract_keyword(title)
    template = random.choice(ARTICLE_TEMPLATES)
    body = template.format(title=title, keyword=keyword)

    content = {
        "id": f"art_{hashlib.md5(title.encode()).hexdigest()[:8]}",
        "trend_id": trend.get("id", ""),
        "type": "article",
        "title": title,
        "keyword": keyword,
        "category": trend.get("category", "通用"),
        "body": body,
        "word_count": len(body),
        "tags": [keyword, trend.get("category", ""), "干货", "深度分析"],
        "generated_at": datetime.now().isoformat(),
        "status": "draft",          # draft / published / archived
        "publish_count": 0,         # 已发布次数
        "performance": {},          # 发布后填充
        "source_heat": trend.get("heat", 0),
    }
    return content


def generate_video_script(trend: dict) -> dict:
    """
    根据热点生成短视频脚本（抖音/快手/视频号）
    """
    title = trend["title"]
    keyword = _extract_keyword(title)
    template = random.choice(VIDEO_SCRIPT_TEMPLATES)
    body = template.format(title=title, keyword=keyword)

    content = {
        "id": f"vid_{hashlib.md5((title + 'v').encode()).hexdigest()[:8]}",
        "trend_id": trend.get("id", ""),
        "type": "video_script",
        "title": f"【视频】{title}",
        "keyword": keyword,
        "category": trend.get("category", "通用"),
        "body": body,
        "word_count": len(body),
        "tags": [keyword, trend.get("category", ""), "短视频", "涨知识"],
        "generated_at": datetime.now().isoformat(),
        "status": "draft",
        "publish_count": 0,
        "performance": {},
        "source_heat": trend.get("heat", 0),
    }
    return content


def generate_from_trends(trends: list[dict], mode: Literal["article", "video", "both"] = "both") -> list[dict]:
    """
    批量从热点列表生成内容
    :param trends: 热点列表
    :param mode: article / video / both
    :return: 内容列表
    """
    contents = []
    for trend in trends:
        if mode in ("article", "both"):
            contents.append(generate_article(trend))
        if mode in ("video", "both"):
            contents.append(generate_video_script(trend))
    print(f"[content_generator] ✅ 生成 {len(contents)} 篇内容")
    return contents


def save_contents(contents: list[dict], filepath: str = DATA_FILE):
    """将生成的内容保存到 JSON 文件"""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    existing = []
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            existing = json.load(f)

    merged_ids = {c["id"] for c in existing}
    new_items = [c for c in contents if c["id"] not in merged_ids]
    merged = new_items + existing
    merged = merged[:1000]

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)
    print(f"[content_generator] 💾 保存 {len(new_items)} 篇新内容 → {filepath}")


def load_contents(filepath: str = DATA_FILE, status: str = None) -> list[dict]:
    """读取内容库，可按状态过滤"""
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)
    if status:
        data = [c for c in data if c.get("status") == status]
    return data


# ========== 单独测试入口 ==========
if __name__ == "__main__":
    from trend_collector import collect_all_trends

    print("🤖 [content_generator] 开始生成内容...\n")
    trends = collect_all_trends(limit_per_source=3)
    contents = generate_from_trends(trends[:4], mode="both")

    print(f"\n📄 内容示例 (共 {len(contents)} 篇):")
    for c in contents[:2]:
        print(f"\n{'='*60}")
        print(f"  类型: {c['type']}  |  关键词: {c['keyword']}")
        print(f"  标题: {c['title']}")
        print(f"  正文预览:\n{c['body'][:200]}...")

    save_contents(contents)
    print("\n✅ 内容已保存。")
