# TASK-007 独立验收报告

- **task_id**: `TASK-007`
- **contract_version**: `1`
- **developer**: Cursor（AO session `global-news-monitor-7`, model `composer-2.5`）
- **acceptor**: Antigravity（独立代码审查 + 离线测试 + BBC中文 RSS 实时连通性烟测）
- **base_commit**: `086f81bc175d980eb0490f28279bb04fbac74299`（父主线 `main` 基线：`989568bc036f0e6d758f879e925df8994dd79928`）
- **accepted_attempt**: `1`
- **accepted_head_sha**: `6a31ba276632ee6cc7371d3b7c1f4b3796215f53`
- **verdict**: `passed`
- **验收时间**: `2026-11-30T02:20:20Z`

## 验收明细（AC1–AC3）

- **AC1**：`passed` — `collector/boards.py` 新增 `"BBC中文": ("bbc.com", "https://feeds.bbci.co.uk/zhongwen/simp/rss.xml")`，纳入 `cn` 中文源集合，Google News 回退索引限定 `site:bbc.com/zhongwen when:7d`，且 `ThreadPoolExecutor(max_workers=len(SITES))`。
- **AC2**：`passed` — `collector/reading.py` 已将 `"BBC中文"` 纳入 `bbc.com` / `bbc.co.uk` 域名白名单，正常抽取正文与配图。
- **AC3**：`passed` — `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` 共 71 项离线测试全部 `OK`（真实退出码 `0`）；实时连通性只读烟测 `boards.fetch(("BBC中文", boards.SITES["BBC中文"]))` 返回 **42 条**中文新闻（前 5 条含台湾九合一选举分析、地方选举等要闻，时间戳均为 `+08:00`）。
