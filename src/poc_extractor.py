import re
from typing import List, Dict

CODE_FENCE_RE = re.compile(r"```(.*?)```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"\n\s{4,}.*")


def extract_poc_from_text(text: str) -> List[Dict]:
    """从文本中抽取可能的 PoC 代码片段或命令行片段。

    返回片段列表，每个片段包含 `snippet` 与 `type` 与 `score`。
    """
    out = []
    if not text:
        return out

    # 抽取代码块
    for m in CODE_FENCE_RE.finditer(text):
        body = m.group(1).strip()
        if len(body) < 30:
            continue
        out.append({"snippet": body, "type": "code_fence", "score": 0.8})

    # 抽取缩进块（简单 heuristics）
    for m in INLINE_CODE_RE.finditer(text):
        snippet = m.group(0).strip()
        if len(snippet) < 30:
            continue
        out.append({"snippet": snippet, "type": "indented", "score": 0.6})

    # 抽取常见命令行/wget/curl/payload 行
    for line in text.splitlines():
        if any(k in line.lower() for k in ["curl ", "wget ", "python -c", "perl -e", "nc ", "ncat "]):
            out.append({"snippet": line.strip(), "type": "command", "score": 0.5})

    # 简单去重
    seen = set()
    uniq = []
    for s in out:
        k = s["snippet"][:200]
        if k in seen:
            continue
        seen.add(k)
        uniq.append(s)
    return uniq


def rank_pocs(pocs: List[Dict]) -> List[Dict]:
    """基于长度、类型等对 PoC 片段排序并打分（原型）。"""
    for p in pocs:
        score = p.get("score", 0.1)
        # 简单提升长代码块得分
        l = len(p.get("snippet", ""))
        if l > 200:
            score += 0.15
        if p.get("type") == "code_fence":
            score += 0.05
        p["score"] = min(1.0, score)
    return sorted(pocs, key=lambda x: x.get("score", 0), reverse=True)
