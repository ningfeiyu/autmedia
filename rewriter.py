"""
rewriter.py — 内容改写模块
=============================
对已生成内容进行多维改写，实现差异化发布，避免平台检测重复内容
技术: 同义词替换 + 句式重排 + 结构变换 (可接入 LLM 做深度改写)
单独运行测试: python rewriter.py
"""

import json
import os
import copy
import random
import hashlib
from datetime import datetime

DATA_FILE    = "data/contents.json"
REWRITE_FILE = "data/rewrites.json"

# ========== 同义词词典 (可扩展) ==========
SYNONYMS = {
    "发现": ["找到", "捕捉到", "注意到", "察觉到", "揭示出"],
    "分析": ["拆解", "解读", "剖析", "梳理", "研究"],
    "机会": ["红利", "风口", "契机", "时机", "窗口期"],
    "普通人": ["大多数人", "普通用户", "一般人", "素人", "你我这样的人"],
    "干货": ["硬核内容", "实用指南", "核心方法论", "精华内容", "深度干货"],
    "分享": ["解析", "拆解", "讲述", "揭秘", "带来"],
    "重要": ["关键", "核心", "至关重要", "不得不知", "举足轻重"],
    "知道": ["了解", "掌握", "搞懂", "明白", "理解"],
    "今天": ["本期", "这次", "今日", "当下"],
    "一定": ["务必", "必须", "绝对", "千万要", "强烈建议"],
}

# ========== 开场钩子变体 ==========
HOOK_VARIANTS = [
    "大多数人还不知道，",
    "颠覆认知！",
    "刷新三观的一篇文章：",
    "我敢打赌，99%的人都不清楚",
    "看完这篇，你会感谢我的！",
    "这件事没人跟你说，但我必须讲：",
    "一个改变你认知的发现：",
    "别人不讲，我来讲！",
]

# ========== 结语变体 ==========
ENDING_VARIANTS = [
    "\n\n💬 你怎么看？欢迎评论区讨论！",
    "\n\n🔔 关注我，每天分享不一样的视角。",
    "\n\n👇 点个赞，让更多人看到这篇文章！",
    "\n\n📌 收藏起来，以后用得上！",
    "\n\n🙌 有不同意见？评论区见，我会一一回复。",
]

# ========== 结构变换策略 ==========
STRUCTURE_TRANSFORMS = [
    "add_hook",         # 在开头加钩子
    "swap_paragraphs",  # 交换段落顺序
    "add_ending",       # 更换结语
    "replace_synonyms", # 替换同义词
    "change_title",     # 修改标题措辞
]


def _replace_synonyms(text: str, replace_ratio: float = 0.4) -> str:
    """随机替换文本中的关键词为同义词"""
    for word, syns in SYNONYMS.items():
        if word in text and random.random() < replace_ratio:
            text = text.replace(word, random.choice(syns), 1)
    return text


def _add_hook(text: str) -> str:
    """在内容开头插入吸引眼球的钩子"""
    hook = random.choice(HOOK_VARIANTS)
    return hook + "\n\n" + text


def _add_ending(text: str) -> str:
    """在内容末尾追加互动引导语"""
    ending = random.choice(ENDING_VARIANTS)
    return text.rstrip() + ending


def _swap_paragraphs(text: str) -> str:
    """随机交换中间段落（保留首尾）"""
    paras = [p for p in text.split("\n\n") if p.strip()]
    if len(paras) <= 3:
        return text
    # 保留第一段和最后一段，打乱中间段落
    first, *middle, last = paras
    random.shuffle(middle)
    return "\n\n".join([first] + middle + [last])


def _change_title(title: str, keyword: str) -> str:
    """变换标题格式"""
    title_templates = [
        f"深度:{title}",
        f"{keyword}，你真的了解吗？",
        f"被忽视的{keyword}真相",
        f"【独家】{title}",
        f"{keyword}爆火背后的秘密",
        f'说说我对"{title}"的真实看法',
    ]
    return random.choice(title_templates)


def rewrite_content(content: dict, num_variants: int = 3) -> list[dict]:
    """
    对单篇内容生成多个差异化版本
    :param content: 原始内容字典
    :param num_variants: 生成的变体数量
    :return: 变体列表
    """
    variants = []
    used_transforms = []

    for i in range(num_variants):
        variant = copy.deepcopy(content)
        body = variant["body"]
        title = variant["title"]

        # 随机选择 2-3 种变换策略
        strategies = random.sample(STRUCTURE_TRANSFORMS, k=random.randint(2, 3))
        used_transforms.append(strategies)

        for strategy in strategies:
            if strategy == "add_hook":
                body = _add_hook(body)
            elif strategy == "swap_paragraphs":
                body = _swap_paragraphs(body)
            elif strategy == "add_ending":
                body = _add_ending(body)
            elif strategy == "replace_synonyms":
                body = _replace_synonyms(body)
            elif strategy == "change_title":
                title = _change_title(title, content.get("keyword", ""))

        # 生成唯一 ID
        suffix = hashlib.md5(f"{content['id']}_v{i}".encode()).hexdigest()[:6]
        variant.update({
            "id": f"{content['id']}_r{suffix}",
            "parent_id": content["id"],
            "title": title,
            "body": body,
            "word_count": len(body),
            "variant_index": i + 1,
            "rewrite_strategies": strategies,
            "rewritten_at": datetime.now().isoformat(),
            "status": "draft",
            "publish_count": 0,
            "performance": {},
        })
        variants.append(variant)

    print(f"[rewriter] ✅ 原文 '{content['title'][:30]}...' → 生成 {num_variants} 个变体")
    return variants


def rewrite_batch(contents: list[dict], num_variants: int = 2) -> list[dict]:
    """批量改写内容列表"""
    all_variants = []
    for content in contents:
        variants = rewrite_content(content, num_variants=num_variants)
        all_variants.extend(variants)
    return all_variants


def save_rewrites(rewrites: list[dict], filepath: str = REWRITE_FILE):
    """保存改写内容"""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    existing = []
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            existing = json.load(f)

    merged_ids = {c["id"] for c in existing}
    new_items = [c for c in rewrites if c["id"] not in merged_ids]
    merged = (new_items + existing)[:2000]

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)
    print(f"[rewriter] 💾 保存 {len(new_items)} 条改写版本 → {filepath}")


def load_rewrites(filepath: str = REWRITE_FILE, status: str = None) -> list[dict]:
    """读取改写内容库"""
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
    from content_generator import generate_from_trends

    print("✍️  [rewriter] 开始改写内容...\n")
    trends = collect_all_trends(limit_per_source=2)
    contents = generate_from_trends(trends[:2], mode="article")
    rewrites = rewrite_batch(contents, num_variants=3)

    print(f"\n📄 改写示例 (共 {len(rewrites)} 条):")
    if rewrites:
        r = rewrites[0]
        print(f"\n  原始ID: {r['parent_id']} → 变体ID: {r['id']}")
        print(f"  策略: {r['rewrite_strategies']}")
        print(f"  新标题: {r['title']}")
        print(f"  正文预览:\n{r['body'][:250]}...")

    save_rewrites(rewrites)
    print("\n✅ 改写内容已保存。")
