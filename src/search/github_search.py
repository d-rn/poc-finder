import os
import base64
import requests
from typing import List, Dict, Optional

GITHUB_API = "https://api.github.com"


def github_search_code(query: str, per_page: int = 10) -> List[Dict]:
    """使用 GitHub Code Search API 搜索代码片段。

    需要环境变量 `GITHUB_TOKEN`（可选，但建议）。
    返回简化的结果列表。
    """
    token = os.environ.get("GITHUB_TOKEN")
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"token {token}"

    params = {"q": query, "per_page": per_page}
    url = f"{GITHUB_API}/search/code"
    resp = requests.get(url, headers=headers, params=params, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    items = []
    for it in data.get("items", [])[:per_page]:
        items.append({
            "name": it.get("name"),
            "path": it.get("path"),
            "repository": it.get("repository", {}).get("full_name"),
            "html_url": it.get("html_url"),
            "score": it.get("score"),
        })
    return items


def github_search_repos(query: str, per_page: int = 10) -> List[Dict]:
    token = os.environ.get("GITHUB_TOKEN")
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"token {token}"
    params = {"q": query, "per_page": per_page}
    url = f"{GITHUB_API}/search/repositories"
    resp = requests.get(url, headers=headers, params=params, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    out = []
    for it in data.get("items", [])[:per_page]:
        out.append({
            "full_name": it.get("full_name"),
            "html_url": it.get("html_url"),
            "description": it.get("description"),
            "stars": it.get("stargazers_count"),
        })
    return out


def github_get_default_branch(full_name: str) -> Optional[str]:
    """Return repository default branch (eg. 'main' or 'master') or None"""
    token = os.environ.get("GITHUB_TOKEN")
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"token {token}"
    url = f"{GITHUB_API}/repos/{full_name}"
    try:
        resp = requests.get(url, headers=headers, timeout=15)
    except Exception:
        return None
    if resp.status_code != 200:
        return None
    data = resp.json()
    return data.get("default_branch")


def github_fetch_file_content(full_name: str, path: str) -> Optional[str]:
    """Try to fetch file content via GitHub Contents API (returns decoded text)"""
    token = os.environ.get("GITHUB_TOKEN")
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"token {token}"
    url = f"{GITHUB_API}/repos/{full_name}/contents/{path}"
    try:
        resp = requests.get(url, headers=headers, timeout=15)
    except Exception:
        resp = None
    if resp and resp.status_code == 200:
        data = resp.json()
        content = data.get("content")
        encoding = data.get("encoding")
        if content and encoding == "base64":
            try:
                raw = base64.b64decode(content).decode("utf-8", errors="replace")
                return raw
            except Exception:
                return None

    # Fallback: try raw.githubusercontent.com with default branch guess
    default_branch = github_get_default_branch(full_name) or "main"
    raw_url = f"https://raw.githubusercontent.com/{full_name}/{default_branch}/{path}"
    try:
        resp2 = requests.get(raw_url, timeout=15, headers={"User-Agent": "PoC-Finder/1.0"})
    except Exception:
        return None
    if resp2.status_code == 200:
        return resp2.text
    return None
