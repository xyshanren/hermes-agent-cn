# merge-plan-v9 — upstream v1.0.8 bump（暂定 K-84 起编号）

> 2026-12-21 阶段 0 草案（**待用户拍板**，拍板前不动 merge）
> 基线：`cn` = `635dc0210d`（v0.23.5+cn.5，2026-12-03）｜上游目标（推荐）：**`v1.0.8`**（2026-12-20 release）
> 范围：`v0.23.5..v1.0.8` **14,919 非 merge commits**（含 v0.23.6 2,533）；`upstream/main` 仅再领先 v1.0.8 286 commits（canary）
> 配套：`archive/2026-12-21/upstream-scan-2026-12-21.md`（全量扫描/冲突预测/五个重点核实）
> 回滚锚点：bump 前打 tag `cn-pre-v1.0.8-bump`（→ 635dc0210d）；执行分支建议 `sync/upstream-v1.0.8-2026-12-21`

## 0. 先读（和上次 bump 一样）

- `docs/cn-fork-strategy.md`（同步三原则 + 减法四元原则）
- `docs/upstream-decisions.md` 2026-11-30 ~ 2026-12-03 段（K-73~K-83，v0.23.5 bump 全过程与教训）
- `docs/cn-divergences.md`（CN 保留面 / 减法面清单）
- 记忆：`hermes-cn-test-env-quirks`、`hermes-cn-upstream-check-2026-11`、`hermes-cn-a2a-restore-k72`、`hermes-cn-wsl-deployment`

## 决策清单（请用户逐项拍板；标 ★ 为必拍）

| ID | 决策项 | 推荐 | 备选 / 影响 |
|---|---|---|---|
| **D-01 ★** | **bump 目标**：`v1.0.8` tag（12-20，稳定，含 v0.23.6 全部关键修复，14,919 commits）还是 `upstream/main`（再 +286 canary commits：MCP secret rotation、voice 修复、connector 等）？ | **v1.0.8**（沿用"跟 stable tag、不跟 canary"惯例；v1.0.8 已含五项注意点全部修复，main 剩余 286 条多为桌面/语音边角且多为未发版改动） | main：多 ~286 commits 但含 canary 风险；另注意上游已切换 v1.0.x 发版线，"最新 tag"是 v1.0.8 不是 v0.23.6 |
| **D-02 ★** | **版本/发版口径**：`pyproject.toml` version `0.23.1` → `1.0.8`；发版 tag 用 `v1.0.8+cn.1`；`__release_date__` → `2026.12.21`；`version_info._CN_TAG_RE` 兼容 1.0.x | 按此对齐（tag 语义不变：upstream core + `+cn.N`） | 若不想动 pyproject version 也可沿用旧值，但 `uv.lock` 版本行失步会挂测试 runner（见 quirks） |
| D-03 | **五平台 left-core（K-74 延续）**：保 CN 版目录 + `Platform` 枚举 6 成员 + `wecom`/`dingtalk`/`feishu` extras；`hermes_cli/left_core_migration` 取上游包化版但**中和五平台/onebot/yuanbao 的迁移行**（防存量 home 被自动装 catalog 插件）；保留 `hermes_cli/dingtalk_auth.py` 与 CN 平台测试（上游删） | 按 K-74 延续 + 中和 left_core 行 + 护栏测试扩面（dingtalk_auth/迁移行/CN 平台测试） | 不中和 → WSL 部署的 5 平台会被迁移逻辑装 catalog 版/告警，甚至双注册 |
| D-04 | **上游 catalog 里的五平台条目**（feishu/weixin/wecom/dingtalk/qqbot/onebot/yuanbao .yaml） | **不引入**（CN 是 bundled 平台；catalog 走 CN 698 条基线裁剪） | 引入会与 bundled 插件重复 |
| **D-05 ★** | **审批面（最高优先）**：按吸收原则取上游 `approval/` 包结构（43 文件，`approval/gate.py` 112KB），把 CN 11ff07345b 的 **session shape 指纹**（`_approval_shape` / `_session_approved_shapes` / `_approval_scope(command=…)`）**重放进 `approval/gate.py`**；CN 测试 `test_approval_session_shape` / `test_approval_find_family_samples` 改导入路径 | **融合进上游 approval/gate.py**（不保留 monolith） | 保留 monolith 会背上 88KB 旧结构且与 `approval/` 包并存（吸收原则明确反对） |
| **D-06 ★** | **A2A 非交互面审批补丁**（新立项）：上游 `17ce5d9af2` 只覆盖 detached fork（plugin fork/side_question/background_review），**A2A 平台 turn 不在 `detached_fork_origin` 绑定面、也不在 `_UNATTENDED_APPROVAL_PLATFORMS={webhook,msgraph_webhook,api_server}`** ⇒ 合入后仍会阻塞到 deadline 超时（`[agent did not reply in time]`）。是否按用户提议做 CN 补丁：**A2A 非交互面立即拒绝需审批工具 + 明确文案**（"需人工审批，当前为 A2A 非交互面已拒绝，请在主聊天/本地界面授权或使用无需审批的方式"）？ | **立项（单独立项评估，不混在 bump 里做）**；bump 阶段 3 先复现确认仍会超时 | 也可在 bump 内做最小实现（把 a2a 加入 unattended 集并配 `approvals.unattended_mode` 语义），但需要文案/配置决策 |
| D-07 | **A2A 上游演进**：34 条上游 a2a commit（Agent Card 签名 A2A v1.0 §8.4 `card_signature.py`、context 归属 `2fecab7f7fd` 族、重定向丢 bearer、URL 安全加固）vs CN K-72 恢复版 + K-83 小改（display_tier minimal、SUPPORTS_MESSAGE_EDITING=False、2 处 health 注释） | **取上游覆盖 CN**（上游持续维护、安全修复多），CN 4 处小改合并时保留；`test_a2a_cn_guardrail.py` 护栏保留 | 保留 CN 旧版会丢签名校验/归属防越权 |
| D-08 | **外部服务类新功能取舍**（减法重落实口径）：voice 引擎家族（GPT-Live/Gemini Live/ElevenLabs Realtime/Grok Voice，~230 commits）、cloud（Hermes Cloud 机器/迁移）、Nous credits/billing、遥测新增面 | voice/cloud/Nous 计费**裁**（CN 无对应服务可用；语音基础 infra 保留 CN 现有链路）；遥测新增面**裁**（保留共享骨架+手动开关）；billing 隐私改进（共享聊天隐藏余额）可随进 | 若不裁，带入大量国外 provider/credits 死代码与配置键 |
| D-09 | **slash 折叠/退役**：跟上游 `00c6b7bbf2`+`f2b19fd37c`（CLI `/focus`→`/verbose focus` 等）；**保留 CN ACP `/focus`**（K-7/K-8 conversation focus filter，另一张表） | 按此 | 不跟 → CN 的命令表与上游 help/测试漂移 |
| D-10 | **新功能 adopt 范围**（可选批复）：`approvals.tools`/preapproved-only 在 v1.0.8 **之后**（canary）——若选 D-01=v1.0.8 则本批不含，下次再收；v1.0.8 内的 machines、projects、cron jitter、async_rewake、memory 分发、`recall_scope`、computer-use quickjs 等随 merge 进（默认 adopt） | 默认随 merge 进，func-CN 面后续单独评审 | 若要 defer 某个需在阶段 2 加裁，成本高（不建议） |
| D-11 | **依赖/运行时**：跟进上游 core 依赖 bump（`defusedxml` 新增、`aiohttp/qrcode` 进 core 与 K-83 一致、`quickjs-ng`、`pywinpty>=3.1.2`、`browser-harness 0.1.16` 等）；**保留 CN `requires-python=">=3.12,<3.15"`**（上游 `>=3.11`）；`uv lock` 带清华源重锁，提交 `uv.lock`；CN extras（wecom/dingtalk/feishu）续命 | 按此 | 若跟上游 3.11 会破坏 CN K-28/PM 栈语义 |
| D-12 | **遥测裁剪点重裁**：`hermes_cli/main.py`（upstream :1443-1448）与 `hermes_cli/setup.py`（upstream :774-776）的 consent 问询调用 merge 后重新裁掉；`display.language: "zh"` 默认保留 | 按此（承接 10-21 政策） | — |
| D-13 | **CN 资产重放清单核对**（见 scan 第 5 节 1–10）：五平台/枚举/extras/dingtalk_auth/审批 shape/汉化 17 语言/遥测/local_runtime/quickstart/SmartRouter/S12/version_info/_CN_TAG_RE/docs-drift/serve ledger | 阶段 0 起逐项守卫；merge 后用测试核销 | 上次 YUANBAO×2 真回归教训：自动合并会静默吞保留面 |
| D-14 | **阶段 1 冲突处理策略**（沿用 v8）：被裁目录批量保裁；tests 组逐类；locales 17 语言 union；core 98 冲突里 52 个 CN 改过文件逐文件按"上游骨架 + CN 汉化/特性保留"；被上游重打包的 `tools/approval.py` 走 D-05 重放；`hermes_cli/left_core_migration.py` 走 D-03 中和；`serve_handler_ledger.json` merge 后重生成 | 按此 | — |

> 编号：本次 bump 相关决策建议接 `K-84` 起（上一条 K-83，见 `docs/upstream-decisions.md` 末尾）。

---

## 阶段 0 — 断裂面先行（拍板后在 `sync/upstream-v1.0.8-2026-12-21` 上执行）

### 0.1 保护面护栏扩面（首做）
- 现有 `tests/plugins/test_platform_cn_guardrail.py`（目录 / register / 枚举 6 成员 / extras）保持；
  **新增断言**：
  1. `hermes_cli/dingtalk_auth.py` 存在（CN dingtalk adapter import 点，上游 left-core 连带删）
  2. CN 平台测试文件存在（`tests/gateway/test_feishu*.py` 等 / `test_dingtalk_auth.py`）
  3. `hermes_cli/left_core_migration`（包化后）`LEFT_CORE` 行**不含**五平台+onebot+yuanbao
  4. 五平台 `display_tier` / `SUPPORTS_MESSAGE_EDITING` 仍声明（K-83 守卫）
  5. CN 审批 shape 测试仍在（`tests/tools/test_approval_session_shape.py` 等）
  6. `version_info` 能解析 `v1.0.8+cn.1`
- 跑护栏：`bash scripts/run_in_hermes_env bash scripts/run_tests.sh -q tests/plugins/test_platform_cn_guardrail.py tests/plugins/test_a2a_cn_guardrail.py`（按 quirks 包装）

### 0.2 审批 shape 重放清单（最大单体工作）
- 目标文件：上游 `approval/gate.py`（`_session_grant_key` :526 / `_approval_scope` :540 / `_session_approved` :72 /
  `_human_decision` :1314 / `_ask_human` :1356）
- 从 CN `tools/approval.py`（88,382B）提取：`_approval_shape`（:359）、`_APPROVAL_SHAPE_*` 常量（:328-359）、
  `_session_approved_shapes`（:56-61）、`:417-432` 记录逻辑、`:472` 清理、`:553 _session_grant_key`、
  `:567 _approval_scope`（含 shape 校验 + legacy 兼容）、`:605/:611` 包装、以及 `:1487` scopes 用法
- 合并后 `tools/approval.py` 是 1,625B shim → 所有 `from tools.approval import …` 调用方由上游重定向到
  `approval.*`，检查 CN 侧调用方（grep 全仓）是否还从 `tools.approval` 取 CN 私有符号
- 测试：CN `tests/tools/test_approval_session_shape.py` / `test_approval_find_family_samples.py` 改 import 路径；
  上游 `tests/approval/` 全套纳入回归
- 产出清单文档（`archive/2026-12-21/approval-shape-replay.md`）便于阶段 1 逐条核销

### 0.3 缓存/压缩重放清单（与 v8 同法）
- 窗口内压缩面：预备摘要提前生成族（`f0c5acbde98`/`8cdd3081314`/`04b8261b540`/`4d9bf6d82aa` 等）、
  context-engine 快照（`e31093212d6`）——CN 管线（`context_compressor.py`/`session_rules`）逐条 `git show` 核
- prompt-cache 契约面：本窗口改动（若有）与 CN `f7ed1995c7` clock 契约对码

### 0.4 其它结构件预案
- `tools/toolsets.py` 取代根 `toolsets.py`（根 shim 1,622B）：CN 的 `toolsets.py` 本地改动（K-72/K-46? +3/−12）
  需迁到 `tools/toolsets.py` 或确认 shim 兼容
- `hermes_cli/local_runtime/{catalog,bootstrap}.py`（K-71）：上游 3/2 commits，按吸收原则逐条核
- `pm/AGENTS.md` / `pm/downloader.py` / `scripts/run_tests.sh` / `pyproject.toml` 三方冲突预处理
- `docs/cn-divergences.md` 减法面复核表（阶段 2 前置）
- `hermes_cli/bundle_migration/`（新包）与 CN 更新脚本（`hermes_cli/update_cmd*.py` + `scripts/deploy`）对码

## 阶段 1 — 主体 merge（分区解决）

1. **catalog / desktop / 被裁目录 / tests 组**：批量保裁（DU/UD）
   - 注意 `tests/ci/` `scripts/ci/` 里 CN 自有文件（`docs_drift_baseline.json`、`tests/ci/test_docs_drift.py`）保留
2. **locales 17 语言 union**：以上游 `en.yaml` 新键为准，17 语言镜像（注意占位符三连坑：`{x!r}`→`{x}`、`{noun}`、zh 不嵌表达式）；`commands.retired` 等新键补 zh/zh-hant 翻译；其余语言英文占位
3. **core 52 + 98 冲突逐文件**：
   - 汉化重的 `hermes_cli/*`、`gateway/*`、`agent/*` 按"上游骨架 + CN 汉化键保留"
   - `tools/approval.py` 按 0.2 重放（D-05）
   - `hermes_cli/left_core_migration.py` 按 D-03 中和（上游包版 + CN 行剔除）
   - `plugins/platforms/a2a/*` 取上游 + CN 小改（D-07）
   - `plugins/platforms/{feishu,qqbot,wecom}` 3 个冲突取 CN（保 CN 版）
   - `engine/pyproject`：上游依赖 bump + CN marker 剥离形态（K-28）+ `>=3.12` + extras
   - `uv.lock`：CN 侧基底 + `UV_DEFAULT_INDEX=https://pypi.tuna.tsinghua.edu.cn/simple uv lock` 重锁提交
4. **重生成**：`serve_handler_ledger.json`（web_routers 变化多）；`prompt_surface`（若改 core prompt/tools[]）
5. **deferred commit**：merge commit 保持单一、清晰记录冲突解决要点

## 阶段 2 — 减法重落实（第五次）

按 scan §4 复活面逐目录裁：
- `apps/desktop/`（+2,095）整片裁、`apps/bootstrap-installer/`（+3）
- `tests/ci/`（+48）`scripts/ci/`（+32，保留 `docs_drift_baseline.json`）`tests/fixtures/`（+11）`tests/docker/`（+2）
- `gateway/relay/`（+4）、被裁平台插件新增文件（discord 5 / slack 3 / matrix 2 / telegram 1）、`plugins/image_gen/`（+1）
- `optional-skills` 新增 10 个逐个核（CN 保留组 vs 裁面）
- 上游新 provider 12+：仅 `tencent-tokenhub` 评估引入（国产），其余裁（按 v1.0.8 实际列表核对）
- 遥测/voice/cloud/Nous credits 按 D-08 裁或留
- 上游 catalog 新增条目按 CN 口径回 698 基线（先看上游下架/改名）
- 五平台 catalog 条目不得引入（D-04）
- scripts/ci workflow 回裁（`.github/workflows` 冲突 5 个）
- 裁面测试清理（collection 破缺核销）

## 阶段 3 — 保留面核销 + 基线 verify

1. **护栏测试全绿**（0.1 六项）；**审批 shape 行为测试**（含 detached fork 新语义 + CN shape + A2A 现状复现）
2. **全量测试**：`bash scripts/run_in_hermes_env bash scripts/run_tests.sh`（绝不裸 pytest）
   - 与 merge 前基线对照（stash 对照法）；既有失败基线见 `hermes-cn-test-env-quirks`
   - collection 归零破缺（单进程全树 collection，约 30-60 分钟）
3. **`scripts/check` 22 项全绿**（ruff/health/agents-md/blob-size/docs-drift 等；注意 ruff 常受上游新码风格影响 → `ruff --fix` 机械项）
4. **prompt_surface 快照**：若改 core prompt/tools[] → `scripts/ci/prompt_surface.py render` 随提交
5. **A2A 审批复现**：确认仍超时（D-06 证据）；确认 detached fork fail-closed 新行为生效
6. **WSL 真机冒烟**（推送后）：`~/hermes-update.sh`，gateway active 等 ≥20s 再验 health 200 / 五平台注册 / A2A 测试
7. **.env 保护 4-step audit**

## 收口

- `docs/upstream-decisions.md`：补 2026-12-21 检查记录 + 拍板段 + 执行记录（K-84~K-9x）
- `docs/cn-divergences.md`：更新（v1.0.8 bump 后重落实、left-core 五平台、审批结构迁移、A2A 签名、slash 折叠、遥测、版本线 v1.0.x）
- commit + tag `v1.0.8+cn.1`（更新 `__release_date__` = `2026.12.21`；`pyproject` version = `1.0.8`；`uv.lock` 同步）
- **push 由用户决定，本阶段先 commit 不 push**

## 已知风险（排序）

1. **审批面**：CN 88KB monolith → 上游 `approval/` 包（43 文件、gate.py 112KB），shape 指纹重放错误会静默放宽/收紧授权粒度 → 必须行为测试证明（红→绿）
2. **五平台静默删除**：`dingtalk_auth.py` + CN 平台测试被上游 left-core 连带删（CN 未改 ⇒ 无冲突）；`left_core_migration` 自动迁移会把 WSL 现有部署引向 catalog 插件 → 护栏 + 中和先行
3. **遥测裁剪点被自动合并恢复**（main.py/setup.py consent 两处）
4. **上游 slash 退役**误伤 CN 自有命令或 CN ACP `/focus`（已确认是两套表，需测试锁死）
5. **v1.0.x 版本线变化**：CN tag 解析（`_CN_TAG_RE`）与 `pyproject version`/`uv.lock` 失步坑
6. **范围体量**：14,919 commits（比上次 11,959 大 25%），catalog/locales/core 冲突面预计与 v8 同量级（3,185 总冲突中绝大多数是裁面批量处理）
7. 上游 `tools/` 大迁徙后的 import 面（CN 自研工具/测试从 `tools.xxx` 取符号的路径）
