PoC-Finder — 丰富 LLM Prompts（中英文）

说明
- 这些 prompt 用于：解析威胁情报、生成高质量搜索查询、从页面/仓库中抽取 PoC、评估 PoC 可信度并给出处置建议。
- 请在使用 LLM 执行任何潜在危险操作（如生成可直接利用的 exploit payload）时，明确限定 "仅用于防御性研究" 并要求安全审查。

一、情报解析（从自由文本提取 CVE、产品和关键性质）

Prompt-A (中文，结构化解析):
""
你是一个网络安全情报解析助手。输入为一段威胁情报文本，请返回 JSON：{ "cve": [..], "products": [..], "versions": [..], "vuln_types": [..], "confidence": 0.0-1.0, "notes": "..." }
要求：
- 精确识别 CVE（如果有）并放入数组
- 从句子中抽取产品名与版本（尽量给出原文片段）
- 判定漏洞类型（如 RCE, SQLi, XSS, LFI）
- 给出置信度与理由
样例输出必须是纯 JSON。
"""

Prompt-B (English, concise extraction):
""
You are an intel extractor. Given a raw intel text, output a JSON with keys: cves, products, versions, indicators (keywords), vuln_types, summary (1 sentence), confidence.
Keep output machine-readable (JSON only). Use canonical CVE format.
"""

二、生成针对搜索引擎（GitHub/Exploit-DB）的查询

Prompt-C (中文，生成检索用 query 列表):
""
你负责把情报内容转换成可在 GitHub 和 Exploit-DB 上使用的搜索查询。
输入：一条情报 JSON（含 cve、product、version、description）。输出：一个查询数组，每个查询要短（不超过 6 个词），并标注目标（github/exploitdb/both）。
- 优先包含 CVE 查询
- 同时生成产品+版本+关键词组合（poc/exploit/rce）
- 对每个查询给出短说明（为什么有用）
返回结构：[{"query":"...","targets":["github"],"reason":"..."}, ...]
"""

Prompt-D (English, query expansion with boolean):
""
Given: product name, version, and vuln type, produce 8 search queries optimized for GitHub code search syntax and 6 queries for generic web/exploit-db. Use boolean operators where helpful. Explain briefly why each query helps.
Output JSON: {"github": [...], "exploitdb": [...]}.
"""

三、PoC 抽取与质量评估（给定页面或文件内容）

Prompt-E (中文，抽取 PoC 片段):
""
你是一个 PoC 抽取器。输入为网页或文件的文本内容（可能很长）。请识别并提取可能的 PoC 代码片段或命令行示例，并为每个片段给出：{"snippet":"...","type":"code/command/other","location_hint":"line/...","confidence":0.0-1.0,"reason":"..."}
- 如果没有 PoC，返回空数组
- 不要生成可执行的 exploit 步骤（仅识别/描述）
"""

Prompt-F (English, triage and safety):
""
You are a security analyst assistant. Given a PoC snippet and context (filename, repo metadata), classify it by: exploitability (High/Medium/Low), prerequisites, required privileges, likely impact, and recommended safe handling steps for analysts (how to test in sandbox, what to log). Return JSON only.
"""

四、合并搜索结果并生成最终评分（用于自动化筛选）

Prompt-G (中文，合并多源证据):
""
给定：来自 GitHub 的文件列表（name, repo, url, snippet if any）和 Exploit-DB 的条目（title, url, text）。请合并这些信息，识别重复/相似 PoC，并为每个唯一 PoC 提供：{id, sources:[...], top_snippet, overall_score(0-1), rationale}
规则：
- 更长、更具体、包含复现实例的 PoC 得分更高
- 已在多个独立来源重复出现的 PoC 得分更高
- 含版本/平台依赖信息的片段加分
"""

五、提示模板（可直接用于 LLM chain）

- "Parse raw intel → generate queries → run GitHub/ExploitDB searches → fetch top N documents → extract PoC → rank and dedupe → output JSON report"

使用注意与安全条款
- 明确写明仅用于防御性研究/补丁验证。
- 禁止用于越权访问或未经授权的攻击测试。
- 任何高危 PoC 应在隔离环境（air-gapped 或虚拟化 sandbox）中测试。

附：若需我为你把这个 prompt 集成到具体的 LLM 调用链（如 LangChain），告诉我你打算使用的 LLM（OpenAI/GPT-企业/本地模型），我会给出可运行的示例代码与 prompt templates。