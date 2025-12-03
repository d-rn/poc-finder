import re
from typing import List, Dict


def parse_intel_item(item: Dict) -> List[str]:
    """将单条情报解析成可用于搜索的查询字符串列表。

    简单策略：
    - 如果包含 CVE，则以 CVE 为主搜索
    - 同时生成基于产品、版本和描述的关键词组合
    """
    queries = []
    if not item:
        return queries

    cve = item.get("cve")
    product = item.get("product") or ""
    desc = item.get("description") or ""

    if cve:
        queries.append(cve)

    # 提取可能的产品与版本
    # 简单用空格分词并保留短语
    tokens = []
    if product:
        tokens.append(product)
    # 从描述中抓取产品名/版本模式
    m = re.findall(r"([A-Za-z0-9_\-]+\s*v?\d+(?:\.\d+)*)", desc)
    tokens.extend(m)

    # 生成组合查询
    for t in tokens:
        queries.append(t)
        queries.append(f"{t} exploit")
        queries.append(f"{t} poc")
        queries.append(f"{t} proof of concept")

    # 也同时用短描述关键词
    for kw in ["remote code execution", "rce", "sql injection", "xss", "command injection"]:
        if kw in desc.lower():
            queries.append(f"{product} {kw}")
            queries.append(kw)

    # 去重并限长
    seen = set()
    out = []
    for q in queries:
        q = q.strip()
        if not q:
            continue
        if q in seen:
            continue
        seen.add(q)
        out.append(q)
        if len(out) >= 20:
            break
    return out
