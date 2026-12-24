# 阶段 0.3 / 0.4 预案（v1.1.0 bump）

> 配套 `merge-plan-v9-upstream-v1.1.0.md`。0.1 护栏已落（`6f5a8122618`），0.2 审批 shape 重放清单已落
> （`e0db5e7491b`）。本文件记录 0.3（缓存/压缩面）与 0.4（其它结构件）的 merge 预案。

## 0.3 缓存 / 压缩 / prompt 面重放清单

**实测口径**（`git diff --name-status v0.23.5 HEAD` × `git rev-list --no-merges v0.23.5..v1.1.0`）：

| 文件 | CN 自 v0.23.5 改过？ | 上游窗口 commits | 处置 |
|---|---|---:|---|
| `agent/context_compressor.py` | 否（与 v0.23.5 逐字一致） | 77 | **取上游**（v8 勘误已确认 CN 0 改动） |
| `agent/prompt_caching.py` | 否 | 2 | 取上游 |
| `agent/turn_context.py` | 是（CN 汉化/运行时诊断） | 65 | 冲突逐文件：上游骨架 + CN 文本键保留 |
| `agent/turn_iteration_prep.py` | 是（CN 汉化） | 12 | 同上；注意 `1ff437dda8f`（prepare_iteration 成 route-bound prompt identity 单一 owner） |
| `agent/turn_usage.py` | 是（**S12 扩展 `s12_usage_extras`**） | 17（v1.0.8→v1.1.0 占 12） | 重点：保留 S12 盖章点，跟上游 usage 记账（`d9a8d56cc39`/`ff7af055e6d`/`4c1c321b438`/`da9f53843c4` 等） |
| `agent/prompt_builder.py` | 是（CN 汉化/技能面） | 43 | 冲突逐文件；上游主体是 skills 索引/吊销/缓存族（`e3725fcb752` 吊销等） |
| `agent/session_rules/turns.py` | 否 | 0 | 无变化 |

**执行方法**：按 v8 同法——merge 后对每个 CN 改过的冲突文件 `git diff v0.23.5 HEAD -- <file>` 取 CN 增量，
逐 hunk 对回上游 v1.1.0 版（多数是 `runtime.*`/`cli.*` i18n 键与注释，非算法）；`turn_usage.py` 的
`s12_usage_extras` 需跑 S12 行为测试（`tests/agent/test_routing_decision.py` + turn_usage 相关测试）。

**提示**：本窗口压缩面的大改动在 `context_compressor.py`（77 commits，含预备摘要提前生成
`f0c5acbde98`/`8cdd3081314`/`04b8261b540`、aborted compaction 语义、tool outcome readers 拆分等）——
CN 该文件无自有改动，冲突解取上游即正确，**但 CN 压缩调度层（turn_context/turn_iteration_prep 的调用点
与 UNVERIFIED 标记）需逐点核销**（v8 的 0.3 勘误结论：CN 自有面在调度/触发层）。

## 0.4 其它结构件预案

### (a) `toolsets.py` → `tools/toolsets.py`（D-14 / D-13）
- 上游 `toolsets.py` 变成 generated shim（`scripts/move/generate_shims.py`），实现移到 `tools/toolsets.py`
  （64KB）。CN 的 `toolsets.py` 本地增量（`git diff v0.23.5 HEAD -- toolsets.py`，+3/−12）：
  - 新增 `_YUANBAO_TOOLS`（5 个 yb_* 工具）+ `"yuanbao"` toolset（K-40 保留 bundled yuanbao）
  - 删海外平台 bundle：`hermes-telegram` / `hermes-discord` / `hermes-whatsapp` / `hermes-slack` /
    `hermes-signal` / `hermes-bluebubbles`，以及 `"discord"` / `"discord_admin"` toolset（CN 减法）
- **merge 处置**：根 `toolsets.py` 取上游 shim；把上述 CN 增量搬进 `tools/toolsets.py`（上游 v1.1.0 的
  `tools/toolsets.py` 仍带 discord 等 toolset 与海外平台 bundle → 需回裁）；注意上游 v1.1.0 新增
  `x_search` toolset 等（裁/留按 D-08 外部服务口径，x_search 依赖 xAI → 裁）。
- 校验：`hermes tools` / `_HERMES_CORE_TOOLS` / platform bundle 测试 + `tests/test_toolsets*`（对码找）。

### (b) `hermes_cli/local_runtime/` 与 quickstart（K-71 面）
- CN 增量：`bootstrap.py` +39、`catalog.py` +7、新 `catalog_cn.json`（357 行）、`main.py` +324
  （quickstart 2.0：local_runtime 唯一本地兜底 + ModelScope 默认源）。
- 上游窗口 18 commits：全部是本地推理安全/体验修（sideload_assets 保护、companion 文件删除安全、
  GPU 内存预算、`Inkling 2 Mini` / `Qwen4 35B-A3B` catalog、`llama.cpp b12969` 等）→ **按吸收原则
  取上游实现 + CN 仅保留 ModelScope 通道与国产 catalog 条目（`catalog_cn.json`）**。
- **历史回归点**：v0.23.1 bump 曾丢掉 `build_quickstart_parser` 子命令注册 → merge 后必查
  `hermes quickstart` / `hermes local-models` 子命令注册与 `tests/` 对应行为（阶段 3 冒烟）。

### (c) `hermes_cli/update_cmd*.py` × 上游 update 新面
- CN 增量很大（`update_cmd.py` +253、`update_cmd_maint.py` +193、`update_cmd_stash.py` +165、
  `update_cmd_drain_report.py` +10）→ 四个文件全是高冲突面。
- 上游 v1.1.0 新增 `hermes_cli/update_state_compat.py`（只读 saved-state 兼容预检，HACORE-893，
  `52640ec0e9f`）+ `--check-state-compat` 子命令 + `_refuse_before_commit_point` 门控 + fork sync /
  ZIP 路径接入；另有 update 修复族（14+ commits，如 behind-branch CAS、detached HEAD preserve 等）。
- 处置：冲突按"上游骨架 + CN 更新脚本语义保留"逐 hunk；核对 CN 的 `scripts/deploy` 一键更新脚本
  与 `hermes-update.sh` 依赖的子命令输出格式不被新 preflight 打断；新增 `--check-state-compat` 需补
  docs-drift/文档（若有配置键）。

### (d) ACP 进程内服务器删除（K-85 / D-15 选项 a）
- 上游 `0c43b135941` 删 `acp_adapter/commands.py`、`acp_adapter/server.py`（其余在包内改写：
  `entry.py` 直接 `GatewayACPAgent()`，`history.py` 新增）。
- CN 增量：`acp_adapter/commands.py` M（K-7/K-8 `_COMMANDS` 注册）、新 `k7_commands.py`、
  新 `init_command.py`、`acp_adapter/session.py` M。
- 处置：
  - `commands.py`：modify/delete 冲突 → **随上游删**（dead path，K-85）；`server.py` 上游删（CN 未改）→ 删；
  - `acp_adapter/session.py`：保留上游 + 核 CN 增量（若非 K-7/K-8 依赖则保留/迁出）；
  - `k7_commands.py` / `init_command.py`：**不再被生产路径引用**（仅测试引用）→ 若 D-15 判"随上游删"，
    随 `tests/test_k7_context_diff_focus.py` / `tests/test_k8_init_agents_md.py` 一起裁掉或迁移；
    若后续另立项把 K-7/K-8 接回 gateway path，再将 `k7_commands.py`/`init_command.py` 作为纯逻辑库保留。
    **处置决定记入阶段 2 执行记录**（建议：先保留 `k7_commands.py`/`init_command.py` 纯函数文件不动，
    只删 `commands.py`/`server.py` 与两条测试，待立项时复用——代价是 `hermes_cli/k7?` 无主动引用不冲突）。
- 另检查 CN `acp_adapter/` 其它文件（`__main__.py`、`gateway_server.py`）是否有对 `server`/`commands` 的 import
  （CN `gateway_commands.py` 注释提到 `commands.py`，但代码无 import——对码确认）。

### (e) plugin SDK / `hermes_sdk` 与插件面
- 上游新增根 `hermes_sdk/`（24 文件，进 setuptools packages）与 `hermes_cli/plugin_sdk/`（26 文件）；
  `pyproject` include 加 `hermes_sdk`/`hermes_sdk.*`，package-data 加 `hermes_sdk = ["py.typed"]`。
- CN 侧要核：`hermes_cli/data/plugin_api.json`、`scripts/gen_plugin_api_docs.py`、`scripts/validate_plugin_catalog.py`、
  `tests/` 里 plugin API 契约测试（merge 取上游后需重新生成 plugin_api 文档？看上游是否随 merge 自带更新）。
- boundary lint（`scripts/boundary_lint.py`）是否对 `hermes_sdk` 有 baseline 需要更新 → 阶段 3 scripts/check 看。

### (f) `serve_handler_ledger.json` 与 web_routers
- 上游窗口 `hermes_cli/web_routers/` 391 次触达 + 新 `web_routers/peer_files.py` 等 → merge 后
  `tests/hermes_cli/serve_handler_ledger.json` 重生成（`bash scripts/run-in-hermes-env python3 scripts/gen_serve_handler_ledger.py`）。

### (g) `hermes_state` shim 窗口顺延
- 上游 `d2ad2d51dd5`：移除窗口 v0.27.0 → **v1.3.0**（释放编号跳号导致 guard 在 1.0.8 就红）。
- CN 根级 shim（`hermes_state.py` 等 3 个）继续保留；记入 `docs/cn-divergences.md` when-to-delete = v1.3.0。

## 阶段 0 剩余动作（开工 merge 前）

- [x] 0.1 护栏扩面 + 跑绿（13/13）
- [x] 0.2 审批 shape 重放清单
- [x] 0.3 / 0.4 预案（本文件）
- [ ] 用户确认后：`git merge v1.1.0`（在 `sync/upstream-v1.1.0-2026-12-24`）→ 按阶段 1 分区解冲突
