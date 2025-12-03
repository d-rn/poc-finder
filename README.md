PoC Finder — Threat Intel → PoC Search

简介
- 本项目用于将威胁情报（CVE、产品名、漏洞描述等）自动转换为针对公开漏洞库（如 GitHub、Exploit-DB）搜索 PoC（Proof-of-Concept）的查询，并对检索到的结果进行简单抽取与打分。
- 仅用于防御性研究、补丁验证与威胁响应。禁止用于未授权的攻击或恶意用途。

快速开始（Windows PowerShell）

1) 创建并激活虚拟环境
```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
```

2) 安装依赖
```powershell
pip install -r requirements.txt
```

3) 设置 GitHub Token（可选但建议，用于提高搜索限额）
```powershell
$env:GITHUB_TOKEN = "ghp_xxx"
```

4) 运行示例
```powershell
python src\main.py --input sample_intel.json --output results.json
```

文件结构
- `src/main.py`: CLI 入口
- `src/intel_ingest.py`: 将原始情报解析为可搜索的查询
- `src/search/github_search.py`: GitHub 搜索适配器
- `src/search/exploitdb_search.py`: Exploit-DB 简单抓取接口
- `src/poc_extractor.py`: 从检索到的文档中抽取 PoC 片段并打分
- `prompts/prompts.md`: 丰富的 LLM prompts（中英文），用于辅助搜索/抽取/评估

注意
- 该项目为原型：依赖公共网站结构，抓取可能因网站改版或反爬机制失效。生产环境请加速率限制、代理、并遵守目标站点使用条款。
- 请仅在合法授权范围内使用检索到的 PoC。