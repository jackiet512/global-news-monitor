# STATUS

更新时间：2026-11-30
当前阶段：`TASK-007`（新增「BBC中文」官方 RSS 信源）已通过独立验收并按项目授权合并至 `main` 推送 GitHub
进行中任务：无
最近验收：
- **`TASK-007`（contract_version=1）**：`status:accepted`
  - 受验交付 commit：`6a31ba276632ee6cc7371d3b7c1f4b3796215f53`（Attempt 1，零返修通过）
  - 验收报告：`docs/ai/reviews/TASK-007-acceptance.md`
  - 验证结果：新增 `"BBC中文"` 官方 RSS 与 `site:bbc.com/zhongwen` 回退索引、放行 `bbc.com` / `bbc.co.uk` 正文抽取；71 项离线单测全部 `OK`（exit `0`），实时 RSS 烟测成功拉取 42 条中文要闻（含台湾选举新闻）
- **`TASK-006`（contract_version=1）**：`status:accepted`（`0d5b0b1`，已合入 `main`）
- **`TASK-005`（contract_version=1）**：`status:accepted`（`88496e9`，已合入 `main`）
- **`TASK-004`（contract_version=1）**：`status:accepted`（`1232253`，已合入 `main`）
- **`TASK-003`（contract_version=1）**：`status:accepted`（`6f59f73`，已合入 `main`）
- **`TASK-002`（contract_version=1）**：`status:accepted`（`f8a927b`，已合入 `main`）
- **`TASK-001`（contract_version=1）**：`status:accepted`（`a2ba873`，已合入 `main`）
已知问题：
1. 仓库内历史遗留 `collector/sources.json` 仍未接入 `collector/boards.py` 主选稿流程。
2. 工作区根目录存在未跟踪系统文件 `.DS_Store`，已保留现场未入库。
下一步：
1. 观察新触发的 `collect.yml` 线上采集完成入库，并在页面查看 BBC中文（含台湾相关要闻）展示效果。
