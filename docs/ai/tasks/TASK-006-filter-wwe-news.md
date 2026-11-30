# TASK-006 任务合同：屏蔽 WWE / 职业摔角新闻（采集端 + Worker 展示端）

- **task_id**: `TASK-006`
- **contract_version**: `1`
- **owner**: `fanjie`（规划与独立验收：Antigravity；研发执行：Cursor via AO）
- **base_commit**: `3794dc02d023f0dcffe0b08e8cb0fc848c5ecfb3`（`main` 基线；工作分支为 `feat/filter-wwe-news`）
- **dependencies**: 无
- **role_bindings**:
  - `planner`: `antigravity`
  - `developer`: `cursor`（AO harness=`cursor`, model=`composer-2.5`）
  - `acceptor`: `antigravity`
- **limits**: `max_revisions=2; max_developer_runs=3; max_acceptor_runs=3; max_infrastructure_retries=1; timeout_min=60; allow_paid_api=false`

---

## 1. Objective（任务目标）

按负责人要求「WWE 的新闻不需要」，在体育过滤规则中补齐 **WWE / 职业摔角娱乐** 及其相关赛事/节目词，同时在采集端（`collector/sports.py`）与线上展示端（`worker/src/index.js`）同步拦截并隐藏历史及新增 WWE 条目，同时严防误杀含 `raw` 的财经/科技报道（如 `raw materials`、`raw data`）。

---

## 2. Scope In（包含范围）

1. **升级 `collector/sports.py`**：
   - `SPORTS_PATH` 增加 `wwe|aew|wrestling`（匹配 `/wwe/`、`/aew/`、`/wrestling/` 路径段）；
   - `EN_SPORTS` 增加 `wwe|aew|nxt|smackdown|wrestlemania|royal\s+rumble|summerslam|survivor\s+series|monday\s+night\s+raw|wwe\s+raw|pro\s+wrestling|wrestler`；**严禁**添加裸词 `raw`；
   - `ZH_SPORTS` 增加 `WWE|AEW|摔角|职业摔角|美国职业摔角|世界摔角娱乐|摔跤狂热`；
   - 保持既有重大公共安全突发应急豁免逻辑不变。
2. **同步升级 `worker/src/index.js`**：
   - 将 `SPORTS_PATH`、`SPORTS_EN`、`SPORTS_ZH` 与 `collector/sports.py` 保持完全同步，确保 `GET /api/news` 自动过滤 D1 中已入库的 WWE 新闻；
   - 严禁修改前端 `PAGE` 内嵌脚本的转义结构，确保 `test_inline_script_vm_gate` 持续通过。
3. **补充回归测试（`tests/test_sports.py`、`tests/test_worker_pulse.py`）**：
   - `tests/test_sports.py` 新增：
     - WWE 正例拦截：`WWE SmackDown`、`WrestleMania`、`WWE Raw`、`/wwe/` URL、中文 `WWE摔角` / `职业摔角` / `世界摔角娱乐`；
     - 反误杀反例：`Global raw material prices surge`、`AI processes raw data` 必须返回 `False`；
   - `tests/test_worker_pulse.py` 在 `SPORTS_FILTER_SCRIPT` 中新增 1 条 WWE 条目入库，验证 `GET /api/news` 自动将其过滤且保留正常新闻。

---

## 3. Scope Out（排除范围）

- 不修改任何其他采集模块或数据库迁移文件；
- 不新增第三方依赖或付费 API；
- 不执行 `git push`、`gh pr create`、`wrangler deploy`。

---

## 4. Allowed Paths

- `collector/sports.py`
- `worker/src/index.js`
- `tests/test_sports.py`
- `tests/test_worker_pulse.py`

---

## 5. Acceptance Criteria

- **AC1**：`collector/sports.py` 准确识别 WWE/AEW/摔角相关英文词、中文词与 `/wwe/`/`/wrestling/` 路径，且 `Global raw material prices surge`、`AI processes raw data` 返回 `False`。
- **AC2**：`worker/src/index.js` 与 Python 侧规则同步，`GET /api/news` 自动隐藏库中已有 WWE 条目；`node --check` 与 `test_inline_script_vm_gate` 通过。
- **AC3**：`PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` 全部 `OK`（退出码 `0`）。

---

## 6. Deliverables & Test Commands

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

完成后在当前 AO worktree 本地 `git commit`，并通过 `/Users/fanjie/.local/bin/ao report --done` 上报（携带 `task_id: TASK-006`、`contract_version: 1`、`attempt: 1`、`result_sha`、测试退出码、`REVIEW_REQUIRED`），随后结束回合。
