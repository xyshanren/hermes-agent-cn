# 十二月上游扫描（2026-12-21，2026-12-24 更新）— v0.23.5 → upstream/main

> 阶段 0 前置分析原始结论，配套 `merge-plan-v9-upstream-v1.1.0.md`。
> 基线：`cn` = `635dc0210d`（v0.23.5+cn.5，2026-12-03，工作树干净）
> 上游：`git fetch upstream --tags` 于 **2026-12-24** 再次同步；`upstream/main` = `062877be89e`（2026-12-23）
> **2026-12-24 更新要点**：上游 12-23 发布新 release **`v1.1.0`**（`da0bc9ced4a`），推荐目标从 `v1.0.8` 上调至 `v1.1.0`；
> `v0.23.5..v1.1.0` = **17,011 非 merge commits**（比 v1.0.8 多 2,092）；`v1.1.0..upstream/main` 仅 58 commits（canary）。
> 详见文末「§8 2026-12-24 更新（v1.0.8 → v1.1.0）」；下文未标更新的数字仍是 12-21 口径（主结构结论对 v1.1.0 仍成立）。

## 0. 口径修正（三条，先看）

1. **实际 gap 不是 617 commits，而是 15,671 commits**（`v0.23.5..upstream/main`，非 merge 15,205）。
   12-21 摸底记忆里的「617 commits」是误记（可能量的是某个很近的 tag 区间），本次实际范围比
   v0.23.5 bump（11,959 non-merge）**还大 ~27%**。
2. **上游在 12 月切换了版本发布线：v0.23.6 之后转入 `v1.0.x` 快速发版**——
   `v1.0.0`（12-08）→ `v1.0.1` … **`v1.0.8`（2026-12-20）**；`v1.0.8` 为当前最新 release tag，
   `upstream/main` 仅领先 `v1.0.8` **286 non-merge commits（first-parent 72）**。
   「最新 release tag = v0.23.6」已过期；`pyproject.toml` 的 `version` 也自 12-17
   (`71f7d9469ec`) 起由 `0.0.0` 改为显式 `1.0.6`。
3. **摸底里点名的五个注意点全部 ∈ v0.23.6 ⊆ v1.0.8**：
   `17ce5d9af2`/`aad77673e5`/`36d4e09c77`（detached fork 审批）、A2A Agent Card 签名五连、
   `f40db7378e`（Feishu 移出共享测试套件）、slash 折叠/退役 `00c6b7bbf2`/`f2b19fd37c`、
   五平台 left-core 外移五连 `cad3ea20c7`/`880c95e7fa`/`1cf261a8cd`/`69330b0988`/`449a353522`。

| 区间 | 非 merge commits |
|---|---:|
| `v0.23.5..v0.23.6` | 2,533 |
| `v0.23.6..v1.0.0` | 4,596 |
| `v1.0.0..v1.0.8` | 7,790 |
| **`v0.23.5..v1.0.8`（推荐目标）** | **14,919** |
| `v1.0.8..upstream/main`（canary 尾巴） | 286 |

## 1. 量化总览（v0.23.5..v1.0.8）

- 文件变更状态：**6,474 A / 8,184 M / 1,842 D**（16k+ 文件，diffstat 约 +1.6M/−0.57M 行）
- 作者：Teknium 5,672 / Maciej Lisiewski 2,228 / BearHuddleston 1,400 / kshitijk4poor 902 /
  unsupportedpastels 800 / ghgoodreau 528 …
- 提交类型：fix 8,219 · chore 1,686 · test 1,461 · feat 1,054 · untyped 986 · refactor 559 ·
  docs 476 · catalog 326 · perf 213 · ci 129
- 提交 scope Top：desktop 3,085 · gateway 1,233 · plugin-catalog 824 · catalog 709 · agent 374 ·
  deps 309 · voice 230 · cli 201 · plugins 194 · mcp 187 · cron 182 · pm 164 · webapp 163 ·
  update 151 · auth 106 · skills 98 · config 94 · **approval 93** · persistence 93 ·
  **left-core 56** · redact 53 · sessions 54 · **a2a 34** · windows 37 · providers 33
- 文件触达面积 Top：apps/desktop 22,422 · tests/hermes_cli 3,315 · plugin-catalog 3,077 ·
  tests/gateway 2,615 · apps/docs 2,541 · tests/tools 2,232 · tests/agent 1,679 · locales 1,433 ·
  website 1,337 · scripts 997 · persistence/sqlite 620 · tests/tui_gateway 513 ·
  plugins/platforms 492 · hermes_cli/web_routers 391 · cron 336 · terminal_backends 303 ·
  gateway/platforms 296 · speech 276 · tools/mcp 401 · approval 176（新包） · tools/computer_use 170

## 2. 主题聚类（按处置面）

### 2.1 结构性断裂面（merge 必然撞上，需按序处理）

**A. 五平台 left-core 外移（v0.23.6 内，真触发 K-74 保护面）**
- `cad3ea20c7`(feishu) / `880c95e7fa`(weixin) / `1cf261a8cd`(wecom) / `69330b0988`(dingtalk) /
  `449a353522`(qqbot)：五平台整目录移出 core 到 catalog 插件（Hermes Labs / official），
  `Platform` 枚举删除 DINGTALK/FEISHU/WECOM/WECOM_CALLBACK/WEIXIN/QQBOT 六成员，改走
  `_missing_` 动态 plugin 成员 + `_retired_platform_keys()` 提示。
- 配套 `left_core_migration` 拆包（`b4f52550a45`，`hermes_cli/left_core_migration/` 10 文件；
  CN 现有单文件 1,579 行 ⇒ D/M 分叉）：`hermes update`/agent/gateway 启动自动给存量 home
  装 catalog 插件（weixin/dingtalk/wecom/feishu/qqbot/onebot… 都在 LEFT_CORE 行里）。
- 上游 catalog 随之新增 `feishu.yaml` / `weixin.yaml` / `wecom.yaml` / `dingtalk.yaml` /
  `qqbot.yaml` / `onebot-platform.yaml` / `yuanbao.yaml` 等（CN catalog 只留 698 条，
  现有仅 `dashboard-auth-feishu.yaml`）——**不得引入**（CN 平台是 bundled 的，装 catalog
  重复插件会打架）。
- 五平台目录在 v0.23.5..删除 commit 之间**几乎无上游改动**：feishu/weixin/wecom/dingtalk 各 0 条，
  qqbot 仅 `faeb5b2bdd7`（gateway 侧 link-fallback 修复，随 merge 进）→ **无需 cherry-pick 上游改进**
  （与 K-74 当时的预估不同，本窗口上游没再动五平台）。
- ⚠️ **静默删除风险（必须补保护面）**：`hermes_cli/dingtalk_auth.py`（CN dingtalk adapter
  `plugins/platforms/dingtalk/adapter.py:791` 仍 import）上游作为 left-core 连带删除，CN 未改它
  ⇒ merge 会静默删掉；同理 `tests/gateway/test_{feishu,wecom,qqbot,weixin,dingtalk}*.py`、
  `tests/gateway/feishu_helpers.py`、`tests/hermes_cli/test_dingtalk_auth.py` 等 CN 平台测试
  上游全删（CN 未改 ⇒ 静默删）。护栏测试需扩到这两类。

**B. 审批面大重构（v0.23.6 内 `074383f2189` + 之后 ~117 条 approval 相关 commit）**
- `074383f2189`（12-01，∈ v0.23.6）：**`tools/approval.py` 82,674B → `approval/` 包 43 文件**
  （`approval/gate.py` 112,022B 为核心，另有 `prompt.py`/`smart.py`/`floors.py`/`yolo.py`/
  `tool_policy.py`/`preapproved.py`/`detection/*` 36 文件等）；`tools/approval.py` 缩为 1,625B shim。
- 审批面新语义（v0.23.6 及之后）：
  - `17ce5d9af2` + `aad77673e5`：`detached_fork_origin()` 非空 → `_human_decision` 首行 fail-closed
    拒绝（"BLOCKED: this needs the user's approval (…), but a background task cannot ask the user…"）。
  - `gateway/approval_actor.py` + approvers 机制、共享聊天审批（`bea5bf63e16`/`67ed59291f4`/
    `d4962d13847` 等，v1.0.8 后）、`approvals.tools` 按工具 allow/ask/deny（`ce2d2b54f93`/
    `5a39e847e56`，**v1.0.8 之后**）、preapproved-only 聊天模式（`7978c09796d`，v1.0.8 后）、
    过期审批提示可存规则（`0b5663e343e`）、`approvals.unattended_mode` 语义、
    deny 规则读不到 fail-closed（`a7c0baec2c1`）等。
  - 审批相关又有大量 CN 不关心的外部上下文（relay owner admins、email recipient 扫描、
    docker mount、remote ssh power 规则等）——随 merge 进即可。
- CN 侧：`tools/approval.py` 是 CN 修改过的 monolith（HEAD 88,382B，含 session 授权 shape 指纹
  `_approval_shape`/`_session_approved_shapes`/`_approval_scope(command=…)` 等 11ff07345b 资产）
  → **必须按"上游 approval/ 包 + CN shape 指纹重放进 `approval/gate.py`"解**（吸收原则：
  上游结构更好就覆盖）。`gateway/approval_actor.py` 在 CN 无本地改动（git diff v0.23.5..HEAD 为空）。

**C. `tools/` 大迁徙（v0.23.6 内 + 后续）**
- `toolsets.py` → `tools/toolsets.py`（`2c25d8f5e68`，根 `toolsets.py` 留 1,622B shim）
- `tools/environments/` → `terminal_backends/`（53 文件，`b85ac0f5790`）
- `tools/{browser_*}` → `browser/`（18 文件，`55866ee0fb1`）
- `tools/{speech/tts/stt}` → `speech/`（49 文件，`42866787a10`）
- `tools/bots` → `bots/`（22 文件，`2115d744211`）
- `tools/mcp_*` → `tools/mcp/`（17 文件，`775a797e2a9`；随后 `61765a9684b` 去 20 全局为
  `MCPRuntimeStore`）
- `tools/builtin/files/`（16 文件，`0a6a3498475`）；`agent/shell_hooks` → 包（`ba8c880f8d0`）；
  `credential_pool` 拆包（`b2e75613a65`）；`hermes_cli/goals` → 包；`backup` 拆包；
  `tools/approval_*` → `approval/`
- `utils/` 吸收：`url_safety`（`f4ec51785ed`）、ANSI stripping/path checks（`2e248ea10d8`）等

**D. 持久化 / CLI / 打包周边**
- `persistence/` 93 commits：`StoreAdmin`、`SessionMaintenance.session_change_window`、
  协调读（turn-lease / delegation owner）、unreadable-state 拒绝接管等（纯增量接口）
- `hermes_cli/bundle_migration/`（15 文件，`source_migration` 改名拆分 + bundle-safe 源安装检查
  `97bded859d3`/`eb64e4168fc`）——CN 更新/安装脚本面要核销
- 新增核心依赖/版本：`defusedxml==0.7.1`（core，🆕）、`aiohttp==3.14.5` + `qrcode==7.4.2`
  （上游也进 core，与 CN K-83 方向一致）、`quickjs-ng==0.18.0.2`（computer_use 默认 JS 计划，
  cp/平台 marker）、`pywinpty>=3.1.2`、`browser-harness==0.1.16`、`concurrent-log-handler==0.9.31`、
  `certifi`/`pydantic`/`packaging`/`snowballstemmer`/`tzdata`/`Markdown` 等常规 bump；
  extras：`matrix-e2ee` 新拆、**删 `wecom`/`dingtalk`/`google-meet` extra**（CN 需续命前两者）、
  其余 bump。上游 `requires-python = ">=3.11,<3.15"`（CN 现 `>=3.12,<3.15`）。

### 2.2 新功能 / 行为变化（取舍见 merge-plan D 清单）

| 簇 | 代表 commit | 性质 |
|---|---|---|
| 审批策略 | `approvals.tools` 按工具 allow/ask/deny + strictest-wins（`ce2d2b54f93`/`5a39e847e56`）、preapproved-only（`7978c09796d`）、共享聊天审批语义（`bea5bf63e16`/`67ed59291f4`/`d4962d13847`） | 新能力（CN 有益） |
| machines | 命名 SSH 机器作 agent 设备 + `hermes machines` CLI（`8c3de149ed0`） | 新能力（外设/SSH，可跟） |
| projects | 跨多个 agent 共享 projects.db（`f3effc8d8ca`） | 新能力 |
| voice 引擎家族 | GPT-Live（ChatGPT/Nous credits）、Gemini Live、ElevenLabs Realtime、Grok Voice；live STT/状态播报等（`c7e3ed7b7cf` 等 ~230 commits） | 外部服务为主 → 按减法评估 |
| cloud | Hermes Cloud 机器/迁移/Webapp（`cb5c091704e` 等） | 外部 SaaS → 裁 |
| computer-use | quickjs JS 计划、run_steps、notebook、用户设备 device="user"（`7887037d80b` 等） | 本地能力（quickjs 依赖已进 core） |
| webapp acceptor | opt-in isolated Linux Webapp acceptor（`ed21a7eebc2`） | 部署面 |
| 压缩 | 预备摘要提前生成/跨聊天存活/硬顶（`f0c5acbde98` 等） | CN 管线需重放核销 |
| cron | 每 job jitter / 确定性错峰（`9b78fa6e289`/`0775f49d222`）、webhook 事件队列 | 可选新特性 |
| hooks | `async_rewake` shell hooks（exit 2 唤醒空闲会话，`5fabc9dd736`） | 新特性 |
| memory | memory 变更按版本单次分发（`f318437eddc`） | 新特性 |
| session_search | opt-in `recall_scope`（`ea9c2ef4d3f`） | 新特性 |
| providers | 新 profile：`tencent-tokenhub`（国产）、`commandcode`、`deepinfra`、`fireworks`、`lmstudio`、`meta-ai`、`nebius-token-factory`、`ollama-cloud`、`opencode-zen`、`router`、`upstage`、`vertex` 等 12+ | 仅 `tencent-tokenhub` 属 CN 供应商候选，其余裁面 |
| 遥测 | 变更设置 census、每日 latch、group chat 计数等大量 telemetry / shared-metrics（`30490e578ea` 等） | CN 遥测裁剪政策 → 裁/留见 D |
| billing/credits | 共享聊天隐藏 `/billing` `/topup`（`d4962d13847`）、`/usage` 私有视图（`d6c34fee142`）、Nous credits 语音 | 隐私行为可跟；Nous 计费面按 CN 政策裁 |
| 版本/发布 | 上游转 v1.0.x、`chore(version)` 显式 `1.0.x`、release.py `waived` 发布豁免 | 影响 CN tag/版本策略 |
| slash 折叠 | `00c6b7bbf2` 折叠 + `f2b19fd37c` 退役：`/focus`→`/verbose focus`、`/battery`/`/indicator`→`/statusbar …`、`/egress`→`/status`、`/codex-runtime`→`/model --runtime`、`/hatch`/`/generate-pet`→`/pet hatch`、`/subgoal`→`/goal …`、`/commands`→`/help`、`/topup`/`/subscription`/`/upgrade`→`/billing …`；`RETIRED_COMMANDS` 统一提示 | 与 CN commands.py/slash registry 交叉 |
| 短信/消息平台周边 | 大量 gateway 安全加固：webhook replay/SSRF/redirect bearer 丢弃（`61b57a7ee04`）、inbound auth hardening、approval requester binding 族等 | 共享安全改进，随 merge 进 |

### 2.3 退役 / 删除（上游侧）

- 五平台 left-core 外移（见 2.1 A）、`google_meet`/`teams_pipeline` 移 catalog（`fdba7e748c5`）
- `optional-skills` 多组（finance/social-media 等 CN 已裁）与 `google-workspace` 转 optional（`94d7120b676`）
- `tools/discord_tool.py`、`tools/xai_*` 等 CN 已裁文件上游也删/改
- 共享测试里的 Feishu 样本全部移除（`f40db7378e`）

### 2.4 测试 / 文档 / 本地化面

- `locales/en.yaml`：+200/−184 行（新增 `commands.retired`、gateway/approval 文案等；
  17 语言镜像契约由 CN 维护 → 17 个 locale 文件全冲突，需 union，注意 CN 占位符三连坑）
- `scripts/ci/docs_drift_baseline.json` 冲突（CN 自有 docs-drift 检查器 + baseline）
- `tests/hermes_cli/serve_handler_ledger.json` 需 merge 后重生成（web_routers 大量变更）
- `AGENTS.md` / `tools/AGENTS.md` / `pm/AGENTS.md` / `scripts/run_tests.sh` 冲突（保留 CN 段）

## 3. 冲突面预测（`git merge-tree --write-tree HEAD v1.0.8`）

- **总冲突路径 3,185**（v0.23.6 为 620；upstream/main 为 3,210）
- 大头（全是"CN 裁掉的目录里上游有改动/新增"，批量保裁处理）：

| 区域 | 冲突文件数 | 处置 |
|---|---:|---|
| apps/desktop | 2,393 | 批量保裁（DU） |
| plugin-catalog | 289 | 批量保裁（CN 698 条口径） |
| tests/gateway | 197 | 逐类：被裁平台测试保裁；共享基建/CN 保留面取上游+补 CN |
| plugins/platforms（被裁 21 个） | 61 | 批量保裁 |
| tests/hermes_cli | 22 | 逐个 |
| tests/plugins / tests/ci | 20 / 20 | 逐个/批量保裁 |
| locales（17） | 17 | union 并表（17 语言键 parity） |
| tests/tools | 11 | 逐个 |
| gateway/relay | 11 | 批量保裁 |
| nix / docker / tests/docker | 10 / 10 / 8 | 批量保裁 |
| plugins/image_gen / plugins/model-providers | 8 / 7 | 批量保裁 |
| apps/bootstrap-installer | 7 | 批量保裁 |
| tests/agent | 6 | 逐个 |
| .github/workflows | 5 | 保 CN（canary-e2e 等已在 CN 裁） |
| optional-skills / hermes_cli/subcommands / tests/e2e / tests/cron / scripts / pm / gateway/platforms | 各 1–4 | 逐个 |

- **核心冲突（剔除裁面目录/测试/website/catalog）≈ 98 文件**，其中 **CN 本地改过 ∧ 冲突 = 52 文件**（重点逐文件解）：

```
.github/workflows/tests.yml  AGENTS.md  pyproject.toml  uv.lock  scripts/run_tests.sh
model_tools.py  toolsets.py  tools/AGENTS.md  pm/AGENTS.md  pm/downloader.py
agent/agent_init.py  agent/anthropic_credentials.py  agent/auxiliary_client.py
agent/chat_completion_helpers.py  agent/tool_executor.py  agent/turn_recovery_autorecover.py
gateway/authz_mixin.py  gateway/config.py  gateway/config_env.py  gateway/outbound/send.py
gateway/pairing.py  gateway/run_adapters.py  gateway/run_bootstrap.py  gateway/run_busy.py
gateway/run_runtime_init.py  gateway/run_shutdown.py  gateway/run_turn.py  gateway/session.py
gateway/slash_commands.py
hermes_cli/config.py  hermes_cli/config_defaults.py  hermes_cli/gateway.py
hermes_cli/gateway_chat_view.py  hermes_cli/gateway_setup_service.py
hermes_cli/gateway_setup_wizard.py  hermes_cli/hooks.py  hermes_cli/local_runtime/catalog.py
hermes_cli/main.py  hermes_cli/platforms.py  hermes_cli/profile_cmd.py  hermes_cli/sessions_cmd.py
hermes_cli/setup.py  hermes_cli/setup_platforms.py  hermes_cli/slash_exec.py
hermes_cli/subcommands/{cron,gateway,migrate}.py  hermes_cli/uninstall.py
hermes_cli/update_cmd{,_maint,_stash}.py  hermes_cli/version_info.py
hermes_cli/web_routers/messaging.py  hermes_cli/web_server_messaging.py
tests/agent/test_i18n.py  tests/gateway/...（共享侧约 20 个）  tests/hermes_cli/serve_handler_ledger.json
plugins/platforms/{a2a/protocol.py,feishu/adapter.py,qqbot/register.py,wecom/adapter.py}
+ tools/approval.py（CN 88KB monolith ↔ 上游 1.6KB shim）
+ tools/{file_state.py,mcp_tool_costs.py,mcp_tool_handlers.py,discord_tool.py}
```
（完整 98 条清单：执行时用 `git merge-tree --write-tree --name-only HEAD v1.0.8` 复现，过滤规则见本段。）

- 非 CN 修改但结构上必须处理的：`tools/approval.py` → `approval/`（CN monolith 重放）、
  `hermes_cli/left_core_migration.py` → 包（CN 需中和五平台行 + 保留 CN 语义）、
  `hermes_cli/observability/shared_metrics.py` 移动位置（CN 遥测裁剪调用点需重查）、
  `tests/hermes_cli/serve_handler_ledger.json` 重生成。

## 4. 复活面（merge 会把 CN 已裁目录里的上游**新增文件**带回来）

按 v0.23.5..v1.0.8 `A`（新增）文件统计（merge 后阶段 2 需再裁一遍）：

| 目录 | 上游新增文件数 | 备注 |
|---|---:|---|
| apps/desktop | 2,095 | 整片裁（CN 不走 Electron） |
| tests/ci | 48 | CN 已裁 tests/ci（留 CN 自有 docs-drift 等文件注意保留） |
| scripts/ci | 32 | CN 已裁 scripts/ci，但保留 `docs_drift_baseline.json` |
| tests/fixtures | 11 | 裁 |
| optional-skills | 10 | 逐个核（CN 保留组 vs 裁面组） |
| plugins/platforms/discord / slack / matrix / telegram | 5 / 3 / 2 / 1 | 裁 |
| gateway/relay | 4 | 裁 |
| apps/bootstrap-installer | 3 | 裁 |
| tests/docker / plugins/image_gen | 2 / 1 | 裁 |

## 5. CN 保留面（`v0.23.5..HEAD` 本地改动，merge 后必须核销）

- 状态：**265 A / 447 M / 8,466 D**（D 为主是 CN 既有减法面）
- 必保资产（防静默吞）：
  1. **五平台 CN 版**：`plugins/platforms/{feishu,weixin,wecom,dingtalk,qqbot}/`（CN 版 = v0.23.5 原样 + K-83 display_tier/SUPPORTS_MESSAGE_EDITING 等小改）+ 枚举 6 成员 + 3 个 extras + `hermes_cli/dingtalk_auth.py` + CN 平台测试（tests/gateway/test_feishu*/wecom*/qqbot*/weixin*/dingtalk*.py 等）
  2. **CN 自研平台**：`onebot` / `yuanbao`（+ 枚举 YUANBAO）+ `a2a`（K-72 恢复 + 护栏 `tests/plugins/test_a2a_cn_guardrail.py`）
  3. **审批 shape 指纹**（11ff07345b）：`tools/approval.py` 中的 `_approval_shape` / `_session_approved_shapes` / `_approval_scope(command=...)` + 测试 `tests/tools/test_approval_session_shape.py` / `test_approval_find_family_samples.py`
  4. **汉化批次**：locales 17 语言（zh/zh-hant 各 +1,105 行）、`hermes_cli` 硬编码英文清零、`i18n` keys/placeholders 契约测试
  5. **遥测裁剪**：`hermes_cli/main.py:1699` 与 `hermes_cli/setup.py:763` 两处 consent 问询裁点（上游仍在 main.py:1443 / setup.py:774 保留，merge 需重新裁）+ `display.language: "zh"` 默认
  6. **CN local_runtime**：`local_runtime/catalog.py` ModelScope 两字段 + bootstrap（K-71）；`hermes quickstart` / `local-models` 子命令注册
  7. **SmartRouter / jev / cost_aware_fallback / S12 usage 扩展**（`agent/turn_usage.py`）+ `tools/lightweight_router_tool.py` 等 CN 工具
  8. **Jev core lane**（model_routing.decision）、`docs/*` CN 文档、`scripts/deploy/hermes-update.sh`、docs-drift 检查器与 baseline、serve_handler_ledger 重生成
  9. **CN 版本感知**：`hermes_cli/version_info.py` 的 `_CN_TAG_RE`（需兼容 `v1.0.8+cn.1`）、`__release_date__`
  10. **减法面**：`.github/workflows/{canary-e2e,catalog-core-imports,catalog-dead-repos,docker,sandbox-image}.yml` 等仍应保持裁/停（部分与上游冲突）

## 6. 五个重点事项核实结果（对应任务说明 ①–⑤）

### ① 审批面（最高优先）— 已对码
- **`17ce5d9af2`/`aad77673e5`/`36d4e09c77` 均在 v0.23.6 内**（随 v1.0.8 合入即得）。实现落点现已迁到
  `approval/gate.py:1314 _human_decision`：`if fork := detached_fork_origin(): return _denied(_FORK_DENIED…)`。
- `detached_fork_origin` 绑定面（upstream/main grep 全量）：
  - `agent/plugin_session_fork.py:503`（plugin fork job）
  - `agent/side_question_request.py:342`（side question）
  - `agent/turn_facade.py:181`（`_turn_origin`——仅 background_review 等置位）
  - `agent/background_review.py:1111`
  - 另有 `gateway/platforms/event.py` 的 `set_turn_origin`（仅 cron/kanban/session_automation 等
    `TURN_ORIGINS`）。
- **A2A 平台 turn 不在上述任何绑定面**；且上游无人值守集合为
  `approval/context.py:237 _UNATTENDED_APPROVAL_PLATFORMS = frozenset({"webhook","msgraph_webhook","api_server"})`
  ——**a2a 不在其中**；A2A 插件也无 `send_exec_approval` 实现（grep 仅 DESIGN.md 提 trusted peer）。
- **结论**：合入后 A2A 非交互面撞需审批工具仍会走 `_human_decision` 阻塞等待 → adapter 回信
  deadline 先到 → `[agent did not reply in time]`。**用户提议的 CN 补丁（A2A 非交互面立即拒绝 +
  明确文案）仍然需要，且应单独立项**（建议实现方式：把 `a2a` 加入类 unattended 判定或让
  `_human_decision` 在无交互应答面的平台 fail-closed 返回明确中文/双语文案；具体方案在 D-05 拍板）。
- **CN → 上游结构映射**：CN `tools/approval.py`（88KB，11ff07345b shape 指纹 + K-74 融合的
  `_session_grant_key`）↔ 上游 `approval/gate.py`（112KB，`_session_grant_key` 在 :526、
  `_approval_scope(session_key, pattern_key)` 在 :540、`_session_approved` 在 :72）。
  → 阶段 0.3 重放清单：shape 库 + `_approval_shape` + scope 带 `command=` 参数 + 4 个 CN 测试改 import 路径。
- `gateway/approval_actor.py`：CN 无本地改动（v0.23.5 至今 diff 为空）→ 直接取上游。
- 另外上游在 v1.0.8 之后（canary）还有 `approvals.tools`/preapproved-only/共享聊天审批等 → 若选 v1.0.8 则这些**不在**本次（D-01 权衡点之一）。

### ② A2A 双向演进 — 已对码
- 上游 a2a 在窗口内 34 条 scope commit + 6 文件 +529/−97：
  `20b7a62844`/`de7ff40ee5`/`25cecbd11f`/`d5d4c72162`/`8059c50587`（ Agent Card 签名校验 A2A v1.0 §8.4，
  新 `card_signature.py` 193 行）、`2fecab7f7fd`+15 条（context owner/contextId 归属防越权）、
  `61b57a7ee04`（跨域重定向丢 bearer）、URL 安全加固（`fa8558cfa3b` 等）。
- CN 侧 a2a 增量（v0.23.5..HEAD）仅 4 个文件小改：`display_tier="minimal"`（K-83）、
  `SUPPORTS_MESSAGE_EDITING=False`（K-83）、`protocol.py` 2 处 health allow 注释、README 2 段。
- **处置建议**：按吸收原则**取上游版覆盖 CN**（上游持续维护、安全修复多），CN 的 4 处小改
  合并时保留（或留在 plugin.yaml/相应位置），`tests/plugins/test_a2a_cn_guardrail.py` 护栏保留。
  冲突仅 `plugins/platforms/a2a/protocol.py`（+ 若含 adapter/__init__ 以实际 merge 为准）。

### ③ Feishu 移出共享 core 套件 `f40db7378e`
- 该 commit 只是**测试样本替换**（把 Feishu 从共享 core 测试套件里去掉、Feishu 唯一样本的换样本），
  **不删 CN 的 feishu 平台实现**（实现删除在 `cad3ea20c7`，且都是"移出 core 到 catalog"）。
- 上游在 v0.23.5..删除 commit 间对 feishu 目录 0 改动 → CN 保 CN 版即可，无上游改进可 cherry-pick。
- 合并时注意：共享 core 测试里 Feishu 样本被上游换掉是正常；CN 自己的 `tests/gateway/test_feishu*.py`
  等被上游删除 → 需从 `v0.23.5`/HEAD 恢复（见 2.1 A 静默删除清单）。

### ④ slash 命令折叠 — 已对码
- `00c6b7bbf2`（折叠）+ `f2b19fd37c`（退役）在 v0.23.6 内。退役表 `RETIRED_COMMANDS`
  （`hermes_cli/commands.py:384` at v1.0.8）：`focus`→`verbose focus`、`battery`/`indicator`→`statusbar …`、
  `egress`→`status`、`codex-runtime`→`model --runtime`、`hatch`/`generate-pet`→`pet hatch`、
  `subgoal`→`goal …`、`commands`→`help`、`topup`/`subscription`/`upgrade`→`billing …`（含 `_`/`-` 两种拼法）。
  另有 TUI `/details` `/detail` `/density` 退役提示。
- **与 CN 的交叉点**：CN `hermes_cli/commands.py` 含上游同名 `/focus`（CLI focus view）→ 跟上游退役
  （`/verbose focus`）即可；**CN K-7/K-8 的 ACP 侧 `/focus`（conversation focus filter，
  `acp_adapter/commands.py:79`）是另一套语义/另一张表，不受影响，保留**。
- CN 自有 slash（`/clipboard`、`/gui`、cron 相关等）与上游折叠无重名；`gateway/slash_commands.py`
  冲突按"上游折叠骨架 + CN 命令保留"解，并核对 `RETIRED_COMMANDS` 不会误伤 CN 命令名。
- 注意 `user_allowed_commands` 的权限键兼容（上游：旧名 `subgoal`/`codex-runtime`/`egress`/
  `commands`/`topup` 映射到新子命令键）——CN 无自有权限列表时随上游。

### ⑤ billing / credits 提示面 × 遥测裁剪
- 窗口内 billing/credits 相关：`/billing` `/topup` 在共享聊天隐藏余额（`d4962d13847`）、
  `/usage` opt-in 私有视图（`d6c34fee142`）、Nous credits 语音（GPT-Live on Nous credits，多条）、
  `billing_view`/`billing_links`/`billing_usage` 随 slash 折叠改文案。
- 遥测面（与 CN 裁剪政策直接交叉）：
  - CN 裁剪点仍在：`hermes_cli/main.py`（upstream v1.0.8 :1443-1448 `offer_consent_before_chat`）
    与 `hermes_cli/setup.py`（upstream :774-776 `offer_consent_if_undecided`）——**merge 后需再次裁掉**
  - 上游窗口内大量新 telemetry（off-default census `30490e578ea`、daily latch 修复、
    group chat 计数 `a764082867c`、`shared_metrics.py` 从 `hermes_cli/observability/` 挪位/改接口等）
  - **建议**：遥测新增面按政策**裁**（保留 `shared_metrics` 模块骨架 + `hermes setup telemetry`
    手动开关，与 10-21 裁剪口径一致）；`/billing` 隐私向好行为可随上游进（无害），Nous credits/语音
    这类外部服务面随 voice 决策走（D-08）。

## 7. 关联

- 决策与执行计划：`archive/2026-12-21/merge-plan-v9-upstream-v1.1.0.md`
- 上次 bump 参考：`archive/2026-11-30/merge-plan-v8-upstream-v0.23.5.md`
- 账簿：`docs/upstream-decisions.md`、`docs/cn-divergences.md`

---

## 8. 2026-12-24 更新（v1.0.8 → v1.1.0）

上游在 12-21 之后又出了 2,092 个非 merge commits，并于 **2026-12-23 发布 `v1.1.0`**（`da0bc9ced4a`）；
`upstream/main`（`062877be89e`）仅领先 v1.1.0 58 commits。**推荐目标上调为 `v1.1.0`**。

### 8.1 更新后的量化

- `v0.23.5..v1.1.0`：**17,011 非 merge commits**；文件状态 **7,171 A / 9,920 M / 2,040 D**
- `v1.0.8..v1.1.0`：2,092 非 merge；**722 A / 5,111 M / 223 D**；`v1.0.8..upstream/main` 只多 34（`756 A / 5,178 M / 224 D`）
- 冲突面（`merge-tree HEAD vs v1.1.0`）：**总 3,667**；**核心冲突 102**（v1.0.8 时 98）；
  **CN 改过 ∩ 冲突 87**（v1.0.8 时 52）
- 复活面（v0.23.5..v1.1.0，CN 已裁目录里上游新增）：apps/desktop **2,269**、tests/ci 50、
  scripts/ci 35、tests/fixtures 11、optional-skills 10、discord 5、matrix 4、gateway/relay 4、
  slack 3、bootstrap-installer 3、tests/docker 2、telegram 1、image_gen 1
- `locales/en.yaml` v1.0.8..v1.1.0 再 +89/−5 行（approval/skills/plugin SDK 新文案）

### 8.2 v1.0.8→v1.1.0 新增的重点面（按处置）

| 类别 | 内容 | 处置 |
|---|---|---|
| **审批（扩面）** | 50 commits 触及 `approval/`（`gate.py` 28 条）；新模块 `approval/tool_policy.py`（`approvals.tools` 按工具 allow/ask/deny + strictest-wins）、`approval/preapproved.py`（preapproved-only 聊天模式）、`approval/expired_rules.py`（过期审批提示可存规则）、`approval/schedule_card.py`、`approval/boundary.py`、`approval/allowlist_file.py`；共享聊天审批语义（`bea5bf63e16`/`67ed59291f4`/`d4962d13847`）；`approvals.shared_chat_always` 新配置键 | D-05 shape 指纹重放目标仍是 `approval/gate.py`；以上随 merge 进（CN 有益/无害）；注意 `approvals` 配置新键 + docs-drift |
| **plugin SDK（新包）** | 根级 `hermes_sdk/`（24 文件新包）+ `hermes_cli/plugin_sdk/`（26 文件）+ 大量 `feat(sdk)`（插件可读 sessions/cron/turn facts、终端/沙箱生命周期、平台声明/投递契约、profile-scoped secrets/media、TestHost offline） | 随 merge 进；**阶段 0/1 检查 CN `hermes_cli/data/plugin_api.json`、`scripts/gen_plugin_api_docs.py`、boundary lint 与新 SDK 的对齐**；CN 插件不强制迁移 |
| **skills 源退役** | 上游**拒绝 skills.sh 与 ClawHub 的搜索/安装/更新**（`e8a7bb0800d`/`2ab4eebbda5`/`e3725fcb752` 吊销清单 `feat(skills): refuse revoked skills at install, update and load`）；新增 `hermes_cli/skill_catalog/` | 随上游进（上游判定两个 registry 不审核 skill）；CN 未改 skills hub 文件 → 自动合并；确认 CN 是否依赖这两个源（预期否） |
| **ACP 进程内服务器删除** | `0c43b135941`（v1.1.0 内，65 文件 −7,689 行）：删 `acp_adapter/server.py`、`acp_adapter/commands.py`、`edit_approval.py` 中死代码，`entry.py` 直接构造 `GatewayACPAgent`；新增 `acp_adapter/history.py`。上游自述"`HermesACPAgent()` 无 session_manager 时本来就返回 `GatewayACPAgent`，进程内路径只有测试可达" | **新增决策 D-15**：CN 的 K-7/K-8 ACP slash（`acp_adapter/commands.py` `_COMMANDS` 里的 `/diff` `/focus` `/init` + `k7_commands.py` + `init_command.py`）正好挂在这条**已不可达**的 dead path 上（CN `server.py:__new__` 同样返回 `GatewayACPAgent`）→ 建议随上游删 dead path，若仍要 K-7/K-8 语义则另立单项把它们接回 gateway path（`gateway_commands.py`/`hermes_cli/commands.py`） |
| **新冲突（CN 改过 ∧ 新增冲突）** | `acp_adapter/commands.py`、`acp_adapter/session.py`、`agent/turn_tool_validation.py`、`agent/turn_usage.py`（S12 usage 扩展面！）+ 一批 tests（`test_session.py`/`test_provider_catalog.py`/`test_api_key_providers.py`/`test_web_server_messaging_profiles.py` 等）+ 3 个 CN catalog 条目 | 阶段 1 逐文件（`turn_usage.py` 重点：S12 扩展 + 上游 usage 记账大改 12 commits） |
| **其它新能力** | `video_gen` FAL 家族（Muse Video 2 / Kling / Seedance 等，外部服务）、`feat(models): Claude Opus 5.6/Sonnet 5.6`、live OAuth provider health 通知、`update` 只读 saved-state 兼容预检（HACORE-893）+ `persistence.state_compat_facts`、cron proactive 建议 + 模型任务按 capability tier 审批（`a6f629b9769`）、gateway control-socket drain verbs、`peer` 文件传递（web_routers/peer*）、`delegation` prompt-cache cohort stagger、skills 吊销清单 | 外部服务类按 D-08 裁（video_gen/Claude 模型不裁代码但由 provider 面口径决定）；其余默认 adopt |
| **兼容窗口** | `hermes_state` shim 移除窗口改到 **v1.3.0**（`d2ad2d51dd5`：原 v0.27.0 因 v0.23.6→v1.0.0 跳号失效） | 记录：CN 的根级 shim 退役计划顺延到 v1.3.0 |
| **依赖** | pyproject 仅 +`hermes_sdk` 打包 include（本地包，不是 PyPI 依赖）+ `quickjs-ng` no-build-package 配置；版本字段 v1.1.0 tag 处仍写 `1.0.6`（上游只在部分 release commit 更新） | 跟上游；CN pyproject version 按 D-02 设 `1.1.0` |
| **有变化的 CN 敏感文件 churn（v1.0.8..v1.1.0）** | `approval/gate.py` 28、`gateway/slash_commands.py` 15、`hermes_cli/config_defaults.py` 13、`agent/turn_usage.py` 12、`hermes_cli/main.py` 6、`tools/toolsets.py` 4、`gateway/approval_actor.py` 3、`hermes_cli/setup.py` 1 | 阶段 0/1 对码 |

### 8.3 五个重点事项复核（v1.1.0 口径）

- ① 审批：结论不变（A2A 仍不在 `detached_fork_origin`/`_UNATTENDED_APPROVAL_PLATFORMS` 覆盖内；仍会阻塞超时 → CN 补丁仍需要）。上游 `approval/` 新增 6 模块（见 8.2），且 **`approvals.tools`/preapproved-only/共享聊天审批现已 ∈ v1.1.0**（不再是 v1.0.8 之后的 canary）。
- ② A2A：无新增 a2a 关键改动（v1.0.8..v1.1.0 无 a2a scope commit；main +58 亦无）→ 维持 D-07 结论。
- ③ Feishu：不变（left-core 五连 ∈ v0.23.6；无新变化）。
- ④ slash 折叠：除 v0.23.6 外，v1.0.8..v1.1.0 无新折叠；但 **ACP dead path 删除（D-15）** 影响 CN K-7/K-8。
- ⑤ billing/遥测：v1.1.0 无新增遥测裁剪变化；consent 两处仍在（main.py:1440 / setup.py:776）→ 仍按 D-12 重裁。
