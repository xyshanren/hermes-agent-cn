# 2026-12-28 — K-87 全量测试清零专项 + 独立挂账项梳理与下一步计划

> 背景：v1.1.0 bump 已收口并推送（`cn` = `a252d3805ec`，tag `v1.1.0+cn.1`），WSL 冒烟绿、Linux `scripts/check --full` 25 项 ok、`prompt_surface` 快照已提交。唯一大项欠账 = K-87（全量套件未清零），另有若干独立挂账不属 K-87 范围。

## A. K-87：全量套件清零专项

### 现状（2026-12-28）

- 全量首轮（WSL，8 workers，~2h17m）：8,983 files / 102,160 passed / 2,054 failed / 444 errors（612 files，含 19 collection errors）。
- 修真实合并缺口 + 裁被裁域测试（33+35+5+20 文件）后，失败子集重跑：**436 files / 1,293 failed**。
- 归因四类：
  1. **环境基线**（~120 例）：WSL 以 root 跑、PM test venv 位于 `/root/.hermes/installs` → `home_io_guard` 误报；`/dev/null` 间歇缺失导致 pytest capture / `GIT_CONFIG_GLOBAL=/dev/null` 抖动。
  2. **被裁域上游测试残留**：`cron_providers.chronos` / `web.xai` / `platforms.discord|telegram` / `image_gen` / `docker/stage2` / `bootstrap-installer` workflows——已裁 93 个文件，混合文件内的用例参数未清。
  3. **CN 适配缺口**：`provider_wire_snapshot` 需按上游 ritual 重生成；`web_server_messaging_profiles` 的 whatsapp 路由；`gateway/test_config` 的 discord 用例；`thinking_toggle_parity` 的 cut provider 参数；`test_update_target_identity` 的 home_io 误报。
  4. **真实合并缺口**：本批已修（`sessions_cmd`/`update_cmd`/`ladder_notice` 缺 `t`、`run_busy` 缺 `turn_setup_io`、`messaging` 缺 `get_hermes_home`、`_stop_hint` 重复、`tools.registry` 引已裁 `discord_tool`、`config.py` 旧副本遮蔽等）。

### 处置计划（分阶段、分批提交）

| 阶段 | 内容 | 验收 |
|---|---|---|
| P0 环境基线复位（先做） | WSL 标准测试环境：与 `/root/.hermes/installs` 解耦（独立 `HERMES_HOME`/`HERMES_RUNTIME_DIR` 或专用非 root 用户）；核实 `/dev/null` 与真实全局 git config；复跑失败子集拿到稳定计数 | 环境类失败归零或定位到明确守卫缺陷并修复 |
| P1 被裁域测试残留 | 按域扫混合文件中残余参数/用例，沿用三原则（裁 / 换载体 / 契约重写），只动测试不动生产码 | 被裁域相关失败归零 |
| P2 CN 适配缺口 | 5 项已知：provider snapshot 按 ritual 重生成、whatsapp 路由、discord gateway config 用例、thinking toggle cut provider 参数、update_target_identity | 这 5 项归零 |
| P3 全量绿基线 | 标准环境全量跑（8 workers，~2.3h）exit 0；记录到 `docs/upstream-decisions.md`，关闭 K-87，更新 memory | 全量 exit 0 |

约束：只用 `scripts/run_tests.sh`；不写 `~/.hermes/`；每修复 1–2 条不变量测试；每阶段单独 commit。

## B. 独立挂账项（不属 K-87）

| # | 项 | 状态 / 影响 | 下一步 |
|---|---|---|---|
| 1 | **D-06 A2A 非交互面审批补丁** | `approval/context.py` `_UNATTENDED_APPROVAL_PLATFORMS={webhook,msgraph_webhook,api_server}` 不含 `a2a`，A2A 插件无 `send_exec_approval` ⇒ 非交互面撞审批阻塞到 deadline（`[agent did not reply in time]`）。**已登记单独立项，v1.1.0 bump 阶段未实施** | **需拍板语义**：把 a2a 并入非交互拒审集合，或在 A2A 插件实现审批回传；做前先复现取证 |
| 2 | **K-86 D-08 深裁 deferred** | voice 引擎族 / `hermes_cli/cloud_agents` / Nous credits / 新增遥测深模块：随上游保留、入口/菜单/默认值层面 CN 不启用，未做文件级移除 | 待定：下次 bump 前是否再做一次性文件级裁（会牵动上游 import 面）；否则维持 deferred |
| 3 | **K-85 后续：K-7/K-8 语义** | 上游删 `acp_adapter/server.py`/`commands.py` dead path 后，CN `/diff` `/focus` `/init` 的 ACP 注册面与测试已随删；`hermes_cli/commands.py` 已有 `diff`、`init`、`verbose focus` | **需拍板**：要保留语义则另立项接回 gateway path（`hermes_cli/commands.py`），否则 K-7/K-8 按 won't-do 关闭 |
| 4 | **`agent/peer.py::register_peer_tools` 死代码** | 生产零调用点，5 个 `peer_*` 工具从未注册到任何 toolset；A2A 已恢复（K-72）但消费场景（tray peer）未真联通 | 等 tray peer 真联通或明确不做时决定接线/删除 |
| 5 | **Semantic Firewall deferred** | `agent/semantic_firewall.py` 自 2026-09-19 deferred，未随 bump 恢复 | 等 Spark 5（wecom/feishu approval + deny rules）窗口配对恢复 |
| 6 | WSL desktop 余量微调 | 纯 WSL 部署桌面余量（9%/2GiB）偏保守，可选 | micro-tune，不阻塞 |

## C. 推荐执行顺序

1. **K-87 P0 环境复位**（先决：建立干净基线，后续所有计数才有意义）→ P1 被裁域残留 → P2 CN 适配缺口 → P3 全量绿基线并关 K-87。
2. **D-06 A2A 审批补丁**：唯一有生产行为影响的独立挂账，体量小，建议 P0 之后并行或紧随 K-87 收口执行（先拍板语义）。
3. K-85 的 K-7/K-8 语义、K-86 深裁时机：只需一次用户拍板，无代码阻塞。
4. 其余（peer 接线、semantic firewall、WSL 微调）：维持挂账，等触发条件。

## D. 执行记录 — batch 1（2026-12-28，未提交，工作区改动 + WSL `/root/hermes-agent-cn` 已同步）

已落地的拍板与修复：

- **D-06（已实现）**：`approval/context.py` `_UNATTENDED_APPROVAL_PLATFORMS` 与 `_NOTIFIER_BLIND_APPROVAL_PLATFORMS` 加入 `a2a`；`tests/approval/test_approval_unattended_presence.py` 增 2 参数化契约测试（deny/approve，注册 notify 也不发卡片）。
- **K-7/K-8（已处置）**：删零引用死文件 `acp_adapter/k7_commands.py`、`acp_adapter/init_command.py`；`tests/hermes_cli/test_init_command.py` 增 registry + CLI handler 行为契约。
- **K-87 P0 环境**：
  - `tests/home_io_guard.py` `_pm_generation_dirs` 补 `test-environments`（共享池命名，修 ~97 例 update_* guard 误报）；对应 tripwire 测试参数补第三种。
  - `tests/fixtures/child_env.py` `SUITE_OPT_OUTS` 加 `HERMES_LANGUAGE=en`：CN 默认 zh 下子进程测试断言英文目录保持稳定。
  - 用**独立 fake HOME**（`/root/k87-home`）复跑 436 失败文件：**407 files / 1,180 failed**（环境类 -29 文件/-113 例）；剩余含 6 例 root 权限语义（`AuthorityRefusal: permission_denied`），最终 P3 需换非 root 用户做标准环境基线。
- **合并丢面/真 bug 修复**：
  - `hermes_cli/uninstall.py` 恢复 `_remove_default_data_preserving_profiles` / `_remove_home`（v1.1.0 8cf309 被 merge 吞）+ 6 个新 i18n key ×17 locale。
  - `hermes_cli/middleware.py` `VALID_MIDDLEWARE` 补回 `WEBHOOK_REQUEST_MIDDLEWARE`/`WEBHOOK_DELIVERY_MIDDLEWARE`。
  - `hermes_cli/slash_exec.py` `EXECUTORS` 补回 `context`/`diff`/`focus`。
  - `gateway/slash_commands.py` 恢复 `_telegramized_command_reply`（内联实现，避免 `gateway/run.py` 超健康 ratchet）；`gateway/run.py` 未净增长。
  - `plugins/platforms/qqbot/adapter.py` `tools.transcription_common` → `speech.transcription.settings`。
  - `agent/agent_init.py` `runtime.using_key` 格式化避开 `t(key=...)` 参数冲突。
  - `hermes_cli/sessions_cmd.py` `sessions.pinned_note` 补全 17 locale + 单复数 suffix 传参。
  - `hermes_cli/profile_cmd.py` `profile.alias_removed` kwarg 改 `alias_name=`。
  - `hermes_cli/_parser.py` `--cpu-profile` 帮助翻译改 `_pre_override_text`（不触发 profile fallback 警告）；`profile_list_hint` 键名补 `startup.` 前缀。
  - **25 个缺失 locale key** 全量补齐 17 语言（从 pre-bump/上游 i18n 提交恢复译文；feishu/wecom/weixin/yuanbao/dingtalk）。
  - `hermes_cli/models_catalog_static.py` `PROVIDER_GROUPS` 恢复 `siliconflow` 组；`hermes_cli/commands_zh.py` goal args_hint 补 folded 替代提示。
  - `tests/`：url_safety 旧 patch 路径 4 文件改 `utils.url_safety`；`tools.approval` 旧导入改 `approval.gate`；`test_cli_faulthandler_sigusr2.py` 按放置规则移到 `tests/`；补 `tests/gateway/approval_slash_gate_helpers.py`（替代被裁的 telegram slash-gate helper 测试）。
- **P1 被裁域测试清理**：删除 52 个整文件（chronos/xai/mattermost/whatsapp/discord/telegram/slack/teams/irc/image_gen/fal/docker/stage2/optional-skills/desktop/workflow/bootstrap-installer/desktop-GUI uninstall 等域）；`test_slash_access_dispatch.py` 移除 whatsapp 用例；`test_approval_shared_burst.py` 删除（共享批合并语义已被 upstream sender-scoped batch 取代）。
- **验证**：改动子集定向测试全绿（approval / init / guard / uninstall / feishu / wecom / qqbot / slash / reload / sessions / i18n / siliconflow / parser 等）；WSL `scripts/check --only health,ruff` ok。

### 下一步（batch 2 建议）

1. 重新跑 407 文件失败子集（fake HOME）拿 batch 1 后残余计数。
2. P1 续清：剩余 cut provider/workflow 测试（meta/novita/opencode-go/fireworks/vertex 等被裁 provider 参数、bootstrap-installer workflow 依赖）、`tests.gateway.test_*` 缺失 helper 导入（session_end_delegations / completion_admission / busy_burst_serial_reader / telegram_reply_quote / matrix / automation_notification_category）。
3. P2 CN 适配：`commands_zh` 中文 args_hint 导致的英文断言类（gateway help/session commands/slash 等约 40+ 文件）、`test_github` 本地化文案断言、provider_wire_snapshot 重生成、whatsapp 路由/thinking_toggle 参数。
4. P3：建专用非 root WSL 用户（解 6 例 permission 语义）→ 全量 exit 0 → 记账关 K-87。

