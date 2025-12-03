import argparse
import json
import time
import sys
from pathlib import Path
from typing import List
from concurrent.futures import ThreadPoolExecutor, as_completed

# ensure project root is on sys.path so `src` package imports work when running
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.intel_ingest import parse_intel_item
from src.search.github_search import github_search_code, github_search_repos, github_fetch_file_content
from src.search.exploitdb_search import exploitdb_search, exploitdb_fetch_exploit
from src.poc_extractor import extract_poc_from_text, rank_pocs


def process_item(item: dict) -> dict:
    queries = parse_intel_item(item)
    results = {"intel_id": item.get("id"), "queries": [], "github_code": [], "github_repos": [], "exploitdb": []}

    for q in queries[:8]:
        try:
            code_hits = github_search_code(q, per_page=5)
        except Exception as e:
            code_hits = [{"error": str(e)}]
        try:
            repo_hits = github_search_repos(q, per_page=5)
        except Exception as e:
            repo_hits = [{"error": str(e)}]
        try:
            edb = exploitdb_search(q, max_results=5)
        except Exception as e:
            edb = [{"error": str(e)}]

        results["queries"].append(q)
        results["github_code"].extend(code_hits)
        results["github_repos"].extend(repo_hits)
        results["exploitdb"].extend(edb)
        time.sleep(1)

    # 对 exploit-db 链接抓取并抽取 PoC
    # 并发抓取 Exploit-DB 页面与 GitHub 文件内容，抽取 PoC
    edb_expanded = []
    github_expanded = []
    with ThreadPoolExecutor(max_workers=6) as exc:
        tasks = {}
        # schedule exploit-db fetches
        for e in results["exploitdb"][:20]:
            if isinstance(e, dict) and e.get("url"):
                tasks[exc.submit(exploitdb_fetch_exploit, e["url"]) ] = ("edb", e)

        # schedule github file content fetches
        for c in results["github_code"][:30]:
            repo = c.get("repository")
            path = c.get("path")
            if repo and path:
                tasks[exc.submit(github_fetch_file_content, repo, path)] = ("github", c)

        for fut in as_completed(tasks):
            kind, meta = tasks[fut]
            try:
                res = fut.result()
            except Exception as ex:
                if kind == "edb":
                    edb_expanded.append({"meta": meta, "error": str(ex)})
                else:
                    github_expanded.append({"meta": meta, "error": str(ex)})
                continue

            if kind == "edb":
                doc = res
                pocs = extract_poc_from_text(doc.get("text", ""))
                ranked = rank_pocs(pocs)
                edb_expanded.append({"meta": meta, "pocs": ranked})
            else:
                content = res
                pocs = []
                if content:
                    pocs = extract_poc_from_text(content)
                    pocs = rank_pocs(pocs)
                github_expanded.append({"meta": meta, "content_preview": (content[:300] if content else None), "pocs": pocs})

    results["exploitdb_expanded"] = edb_expanded
    results["github_code_expanded"] = github_expanded
    return results


def main(input_path: str, output_path: str):
    p = Path(input_path)
    data = json.loads(p.read_text())
    out = []
    for item in data:
        print(f"Processing {item.get('id')}")
        r = process_item(item)
        out.append(r)
    Path(output_path).write_text(json.dumps(out, indent=2, ensure_ascii=False))
    print(f"Wrote results to {output_path}")


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', required=True)
    ap.add_argument('--output', required=True)
    args = ap.parse_args()
    main(args.input, args.output)
