# TASK-007 任务合同：新增「BBC中文」简体中文官方 RSS 信源

- **task_id**: `TASK-007`
- **contract_version**: `1`
- **owner**: `fanjie`（规划与独立验收：Antigravity；研发执行：Cursor via AO）
- **base_commit**: `989568bc036f0e6d758f879e925df8994dd79928`（`main` 基线；工作分支为 `feat/add-bbc-chinese`）
- **dependencies**: 无
- **role_bindings**:
  - `planner`: `antigravity`
  - `developer`: `cursor`（AO harness=`cursor`, model=`composer-2.5`）
  - `acceptor`: `antigravity`
- **limits**: `max_revisions=2; max_developer_runs=3; max_acceptor_runs=3; max_infrastructure_retries=1; timeout_min=60; allow_paid_api=false`

---

## 1. Objective（任务目标）

按负责人要求「增加 BBC 中文」，在采集选稿主流程中新增「BBC中文」官方简体中文 RSS 信源（每轮最多 5 条，自动享受现有体育/WWE 过滤、跨站同事件合并、正文/配图补全、Polymarket 盘口匹配及北京时区 `+08:00` 统一转换），并完善正文域名白名单及对应离线单元测试。

---

## 2. Scope In（包含范围）

1. **`collector/boards.py`**：
   - 在 `SITES` 中新增 `"BBC中文": ("bbc.com", "https://feeds.bbci.co.uk/zhongwen/simp/rss.xml")`；
   - `fetch()` 中将 `"BBC中文"` 纳入中文源集合 `cn = name in ("凤凰卫视", "新华网", "人民日报", "BBC中文")`；
   - 当 `"BBC中文"` 的官方 RSS 失败需回退 Google News 索引时，检索词使用 `site:bbc.com/zhongwen when:7d`（避免回退时混入英文 BBC 条目）；
   - `collect()` 中线程池并发数使用 `max_workers=len(SITES)`（确保全部站点并发拉取）。
2. **`collector/reading.py`**：
   - `enrich()` 中将 `if source == "英国广播公司":` 扩展为 `if source in ("英国广播公司", "BBC中文"):` 以同时允许 `bbc.com` 与 `bbc.co.uk` 域名抽取正文与配图。
3. **`tests/test_collector.py`**：
   - 新增针对 `BBC中文` 的离线单元测试：
     - 验证 `SITES["BBC中文"] == ("bbc.com", "https://feeds.bbci.co.uk/zhongwen/simp/rss.xml")`；
     - Mock `boards.read` 验证 `fetch(("BBC中文", SITES["BBC中文"]))` 优先解析官方简体中文 RSS 并输出 `+08:00` 时间戳；RSS 失败时回退的 Google News URL 包含 `site%3Abbc.com%2Fzhongwen` 与 `hl=zh-CN`；
     - 验证 `reading.enrich()` 对 `source_name="BBC中文"` 且域名为 `www.bbc.com` 或 `www.bbc.co.uk` 的文章均可正常补全 `reading_text` 与 `image_url`。

---

## 3. Scope Out（排除范围）

- 不改动数据库迁移或 Cloudflare Worker 前端逻辑；
- 不新增第三方依赖或付费 API；
- 不执行 `git push`、`gh pr create`、`wrangler deploy`。

---

## 4. Allowed Paths

- `collector/boards.py`
- `collector/reading.py`
- `tests/test_collector.py`

---

## 5. Acceptance Criteria

- **AC1**：`collector/boards.py` 正确配置 `BBC中文` 官方简体 RSS，中文检索回退精确限定 `site:bbc.com/zhongwen`，线程池并发数为 `len(SITES)`。
- **AC2**：`collector/reading.py` 对 `source_name="BBC中文"` 同时放行 `bbc.com` 与 `bbc.co.uk` 并正常补全正文与配图。
- **AC3**：`tests/test_collector.py` 覆盖 `BBC中文` 配置、RSS 解析、`site:bbc.com/zhongwen` 回退及 `reading.enrich` 域名放行，`PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` 全部 `OK`（退出码 `0`）。

---

## 6. Deliverables & Test Commands

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

完成后在当前 AO worktree 本地 `git commit`，并通过 `/Users/fanjie/.local/bin/ao report --done` 上报（携带 `task_id: TASK-007`、`contract_version: 1`、`attempt: 1`、`result_sha`、测试退出码、`REVIEW_REQUIRED`），随后结束回合。
