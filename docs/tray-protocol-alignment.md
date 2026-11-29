# hermes-tray × hermes-agent-cn 协议面对齐记录

> 跨项目协议面检查，三周一次、user 发起，跟上游检查节奏（`upstream-decisions.md` 2026-11-14 节）同拍。
> consumer = hermes-tray（`D:\work\workspace\Qoder\hermes-tray`，Tauri 2 桌面客户端，吃 gateway
> `/v1/chat/completions` SSE + `/v1/models`）。每次从 agent-cn 侧独立复核 tray 的事实基线 + 扫协议面变化。
> 只读审计；需修的问题进"建议修复清单"待拍板，不直接动手。

---

## 2026-11-29 — 首次基准

| | |
|---|---|
| agent-cn HEAD | `af4ea2cc94`（v0.23.1+cn.1 `99ba997660` 之后 3 个 crash-loop 修复 commit；本地领先 origin/cn `a2c1cfa59d` 3，落后 0，未推） |
| WSL 真机 | `/root/hermes-agent-cn` HEAD = `af4ea2cc94`（分支 `sync-v023`） |
| tray HEAD | `1637992`（v0.2 线） |
| 复核方式 | 代码静态核对 + `git log -S` 历史核对 + WSL 真机 boot 探测（/health、/v1/models、/v1/capabilities） |

### 一、tray 5 条事实基线逐条复核

#### 1. a2a 整目录已删 + `agent/peer.py` 5 个 peer_* 工具 fail-fast —— **部分确认（细节修正）**

- ✅ `plugins/platforms/a2a/` 在 `9ad817e7a6`（2026-10-21 09:55，"v0.22 bump 后重新落实减法"）整目录 `git rm`：8 文件 / 2,367 行；HEAD 下目录不存在；v0.23.1 bump merge `ca9f1186f8` 的树里也没有（bump 没带回来）。
- ⚠️ `agent/peer.py`（281 行）有 5 个 `peer_*` 函数（discover / call / list / history / run），但"5 个 fail-fast"不准确：
  - 函数体内返回 `"Error: A2A plugin 不在 CN 分支 (Cat 1 减法已裁剪 plugins/platforms/a2a/)."` 的只有 **3 个**（`peer_discover` / `peer_call` / `peer_run`，各 1 处 lazy import A2A）。
  - `peer_list` / `peer_history` **不依赖 A2A**，是纯本地读 `~/.hermes/peers/<name>/chat.jsonl` 的实现，会正常返回（无 peer 时返回 "No peers configured"）。
  - `register_peer_tools()`（peer.py:226）的 fail-fast 在**注册层**：`from plugins.platforms.a2a.tools import a2a_discover` ImportError → warning + return，5 个全不注册。
- ❗ **关键修正：`register_peer_tools` 生产代码零调用点**（全仓只有 `tests/agent/test_peer.py` 引用；`agent.peer` 生产侧无任何 import；`hermes-peer` toolset 不在任何 yaml/json/toml）。即 5 个 peer_* 工具**实际从未注册到任何 toolset**，是 dead code。tray 若以"工具存在但 fail-fast"为前提做 UI/逻辑，实际等价于"工具不存在"。
- 当前 `plugins/platforms/` 终态 7 个：`dingtalk feishu onebot qqbot wecom weixin yuanbao`。

#### 2. `_DEFAULT_TIER_CATALOG` = 26 键（22 tier-0 + 4 tier-1，tier-2 无 provider 键）—— **确认**

- AST 实数（`hermes_cli/data_training_catalog.py:43`）：**26** = tier 0 ×**22**（alibaba baidu bytedance dashscope deepseek doubao ernie glm hunyuan inclusionai kimi minimax moonshot qwen seed siliconflow stepfun tencent volcengine xiaomi zai-org zhipu）+ tier 1 ×**4**（anthropic google openai openrouter）+ tier 2 ×**0**。
- tier-2 为空是设计（第 77-80 行注释）：粒度在 model id（Meta `-contributor` 等），由 `model_data_policy_guard.py` 规则表判定，不列 provider 以免误伤同 provider 付费档。
- 两文件 v0.23.1 bump 后**零改动**：catalog 最后改动 `9ad817e7a6`（10-21）；`model_data_policy_guard.py` 最后改动 `c0fc687685`（上游 ci commit，随 bump 进来）。tray 静态 catalog 与 `v0.23.1+cn.1` 同步 = 与 HEAD 一致，无需动作。

#### 3. gateway crash loop 已修（`60b2e2c890` + `36f99baa39`），WSL 真机应能正常启动 —— **确认（代码 + 真机）**

- `60b2e2c890`（11-29 06:57）：`gateway/run_bootstrap.py` 清掉 `gateway.relay.link` 硬 import + relay-link verb 注册（`a4566c8502` 删 `gateway/relay/` 时漏的）；同批删 `tests/gateway/relay/` 等 2,389 行测试残留。
- `36f99baa39`（11-29 07:09）：`hermes_cli/main.py` `_initialize_aimc_client_or_fail` 把 `asyncio.run(refresh)` + `asyncio.run(aclose)` 合成单循环 `asyncio.run(_refresh_and_close())`（CAND-085 门检 httpx 跨 loop 关闭必炸）。
- 第三连 `af4ea2cc94`（i18n 毒缓存）与本条无直接关系但同属启动链。
- HEAD 核验：`run_bootstrap.py` 0 处 relay 引用；`gateway/relay/` 不存在；门检单循环在位。
- **WSL 真机实测（16:07 boot，等 30s 后）**：`systemctl --user is-active hermes-gateway` = active，`Result=success`，`NRestarts=0`；`ss -ltnp` → `0.0.0.0:8642` listening（pid 299）；`/health` → 200 `{"status":"ok","platform":"hermes-agent","version":"0.23.1"}`；`gateway_state.json` api_server `state=connected, error_code=None`。无 crash loop。检查完已 `wsl.exe --shutdown` 归还显存。
- 残留（不炸启动；处理状态见第四节清单 2-4）：
  - `gateway/run_startup.py:1140` `_start_relay_provision_retry` 软 import → 每次启动 1 条 Traceback+ModuleNotFoundError 进 `errors.log`（真机 16:07:25 实证，被 except 吞成 warning，**是噪音不是 crash**）。✅ 同日已删两方法。
  - `hermes_cli/web_routers/messaging_relay.py:22` `_ask_gateway` 函数内硬 import → 访问 `/api/messaging/relay` 即 500（Team Gateway 页残留）。✅ 同日整路由删。
  - `Platform.RELAY` 枚举成员仍在（`gateway/config.py`），adapter 已删 → 死枚举；`_on_relay_provisioned` 死回调。↩ 枚举按既定政策保留；死回调随上条删除。

#### 4. K-5（/learn /journey 5 个 SSE event）+ K-6（artifact SSE schema + WSL→Windows 路径映射）仍未落地 —— **确认未落地**

- 说明：K-5 / K-6 编号不在本项目 `docs/upstream-decisions.md`（项目级 K 编号从 K-14 起；K-1~K-13 在 notes dir），是 tray `ROADMAP.md` 对 hermes-cn 的跟踪标签（源自 cross-pollination CAND-080）。
- agent-cn HEAD 核对（gateway 面）：
  - `/learn` `/journey` HTTP/SSE 路由：**0**。存在的相关物都不是 K-5：`hermes journey` CLI 命令（上游 Star Map 时间线，aliases `learning`/`memory-graph`）、`/api/learning/{graph,node}` JSON 路由（web dashboard `status.py`，非 SSE）、`/learn` 作为 slash 命令（`run_inbound.py`，进 agent turn）。
  - `artifact` 在 `api_server*.py`：**0 命中**；WSL 路径映射（wslpath / /mnt/ / wsl.localhost）：**0 命中**。
- 结论与 tray ROADMAP 第 107 行"维持 blocked"一致，无变化。

#### 5. 上游检查节奏 = 三周一次、user 发起（`28f11e8014`）—— **确认**

- `28f11e8014`（2026-11-14 09:30）向 `docs/upstream-decisions.md` +6 行："**三周一次，user 发起**：下次检查 **2026-11 月末**（user 亲自发起，不设 cron）"，触发即走六步流程（缺口摸底 → 拍板会 → 阶段 0 cherry-pick → 主体 merge → 保留面测试核销 → 基线对照 verify）。
- 今天 11-29 已到上游检查窗口；本对齐记录与之同拍。

### 二、协议面扫描（`af4ea2cc94`）

变化范围：`ca9f1186f8..HEAD` 对 `api_server*.py` / `agent/peer.py` / `data_training_catalog.py` / `model_data_policy_guard.py` **零 commit** → 协议面 = v0.23.1 上游态 + 10-21 前的 CN 补丁，与 tray 同步点一致。

#### `/v1/chat/completions` SSE 流（`api_server_openai_routes.py:1155-1247`）

事件种类（代码推导，未做真机 LLM 探测以免耗 AIMC 配额）：

| # | 帧 | 触发 | payload |
|---|---|---|---|
| 1 | `data:` `chat.completion.chunk` | 首帧 + 每个 delta | 首帧 `delta.role=assistant`；之后 `delta.content`（文本）或 `delta.reasoning_content`（thinking，#99552） |
| 2 | `event: hermes.tool.progress` | 工具生命周期 | `{tool, toolCallId, status: running\|completed}`；**默认开**（`tool_progress_events` default=True，`/v1/capabilities` 也报 true） |
| 3 | `event: hermes.status` | agent status_callback | `{kind, text}`，kind 实际只有 `lifecycle` / `compacted` |
| 4 | `event: approval.request` | 审批 | 审批请求体 |
| 5 | 终帧 `chat.completion.chunk` | 流结束 | `finish_reason` + `usage`（**仅 3 键** prompt/completion/total_tokens）；非 stop 时附 `hermes: {completed, partial, failed, error, error_code}` + 可能 `error` |
| 6 | `data: [DONE]` | 终止 | — |

- 相对 tray 现解析（text delta + routing_decision）：**新增需容忍的帧** = 2/3/4 三种带 `event:` 行的帧。tray `chat-stream.ts:173` 用可选链 `json.choices?.[0]?.delta?.content`，对这些无 `choices` 的帧会安全跳过，**不会炸**；若想显示工具进度可直接消费 2。
- ❗ **`routing_decision` 不在 `/v1` 面，且不达 agent-cn 任何 HTTP 面**：
  - `git log -S routing_decision -- gateway/` 全历史 **0 命中**；v0.22.2+cn.2（`349000cf20`）核对同样没有。
  - CN S12 在 `agent/turn_usage.py:144` 把 routing_decision 写进 agent 内部 `usage_dict` → `agent._last_turn_usage`（仅 context engine hook 消费，不入库）。但 api_server 两处都重新构造 usage：`/v1` 面走 `_chat_usage_payload`（api_server.py:597，签名 `dict[str,int]` 只取 3 token 键）；原生 `/api/sessions/{id}/chat[/stream]` 走 `_finish_turn_result`（api_server.py:3630，从 `session_*` 计数重建 3 键 + 可选 `runtime`）。**两条路都不带 routing_decision**；`elapsed_ms` gateway 全目录 0 命中。
  - tray `chat-stream.ts:186-195` 从 `usage.routing_decision` / 顶层 `routing_decision` 取值 → 在 agent-cn 任何版本都取空。tray ROADMAP:750 提到的 `event: routing_decision` 是 **AIMC proxy 对其客户端（= hermes-agent）注入**的 provider 侧事件，不透传到 tray。
  - 影响：tray stats modal 恒显示"暂无 routing_decision 数据"。

#### `/v1/models`（`api_server.py:2316`）

- 实现：`[虚拟模型名 (root=self, parent=null)] + [config model_routes 每个 alias (root=route.model, parent=虚拟名)]`；字段 `id / object / created / owned_by / permission / root / parent`；**无 tier**，无 provider，无 context_length。
- 真机实测：带 key 200，仅 1 条 `{"id":"hermes-agent", "root":"hermes-agent","parent":null}`（WSL 未配 model_routes）；无 key → **401**。
- 相对 tray 基线"只广播虚拟模型名 + aliases，无 tier"：**确认，无变化**。
- 可选增强面：`GET /v1/capabilities`（`auth.required`、features 全表、endpoints 清单）适合 tray 启动探测；`GET /api/model/options`（model-picker inventory，含 provider catalog，`include_unconfigured` 默认 true）比 `/v1/models` 更适合拿 tier/provider 元数据。

#### 鉴权默认值 + 端口 —— **无变化**

- `DEFAULT_HOST=127.0.0.1`、`DEFAULT_PORT=8642`（api_server.py:154-155）；优先级 config.yaml `platforms.api_server.{host,port}` > env `API_SERVER_HOST/API_SERVER_PORT` > 默认。WSL 真机配置覆盖为 `0.0.0.0:8642`。
- `API_SERVER_KEY` **必填**：`_api_key_passes_startup_guard` 无 key 拒启（含 loopback），且 `has_usable_secret(min_length=16)` 拒短/占位；Bearer + `hmac.compare_digest`；命名 profile `/p/<profile>/` 无自己 key 则 fail-closed。`_check_auth` 的无 key 放行分支仅测试/手工接线用。

#### `plugins/platforms/` 增删（v0.23.1 之后）

| commit | 动作 |
|---|---|
| `ca9f1186f8` bump merge | 上游带回 buzz / discord / matrix / slack / telegram（+ 既有 6 = 11 目录；a2a 未回） |
| `a4566c8502`（11-12，第三次减法） | 删 buzz / discord / matrix / slack / telegram（31 文件 3,322 行） |
| `159cee8480` | 新增 `onebot`（K-42 vendor） |
| `02ceeeeb05` | yuanbao UA 修复 |

终态 7 个：`dingtalk feishu onebot qqbot wecom weixin yuanbao`。

#### `data_training_catalog.py` / `model_data_policy_guard.py` —— 零改动（见基线 2）

### 三、新发现 + tray 侧动作建议

| # | 发现 | 严重度 | tray 动作 |
|---|---|---|---|
| 1 | `routing_decision` / `elapsed_ms` 在 agent-cn 任何 HTTP 面都取不到（见上） | P1（stats modal 功能性失效） | 三选一：(a) 等 agent-cn 在 `_chat_usage_payload` 透传（建议修复清单 1，tray 零改）；(b) tray 自行从 `hermes.status` / `usage` 推导降级展示；(c) 接受空值。推荐 (a) |
| 2 | `event: hermes.tool.progress` 默认开 | 信息 | 可直接消费做工具进度条；不消费也安全 |
| 3 | 5 个 peer_* 工具实际未注册（dead code） | 信息修正 | 若有依赖 peer 工具的 UI/逻辑，按"不存在"处理 |
| 4 | `/v1/capabilities` 可用 | 信息 | 建议作为启动探测（`auth.required` / features / 版本走 `/health`） |
| 5 | `/health` version 报 `0.23.1` 而非 `0.23.1+cn.1`（HEAD 不在 tag 上时 `_CN_TAG_RE` 不显示 CN 后缀） | 低 | tray 若展示版本，按 base version 显示即可 |
| 6 | K-5 / K-6 维持 blocked | — | 无动作 |

### 四、建议修复清单（待 user 拍板，本轮未动）

> **处理进度（2026-11-29 同日，user 拍板"先做其他几项、peer.py 留给 A2A 裁剪修正新会话"）**：
> #1 #2 #3 #6 已落地于本地 commit `8a6d7f8fc6`（未 push，归 user 批量决定）；#4 改判保留；#5 延期到 A2A 会话。
> 验证：定向 4 测试文件 45 passed/2 skipped；`scripts/check` 8 失败全为既有基线（7 快速 + health main 基线漂移），本次文件 ruff 零告警；WSL ff 到该 commit 真机零 Traceback、`/health` 200、live `POST /v1/chat/completions` 返回 `usage` 五键含 `routing_decision` + `elapsed_ms`。

1. ✅ **`routing_decision` + `elapsed_ms` 透传已实现**（`agent/turn_usage.py::s12_usage_extras()`；`_finish_turn_result` 与 `run_turn_runner` 的 `captured['usage']` 各盖一次章，`_chat_usage_payload` 透传到 OpenAI usage 块）。两条 `/v1` 路径都覆盖：线程执行器路径直接盖章；**session_authority 路径（WSL 真机实际走的）盖章后随 admission result 落 state.db 再读回**（~300B/turn，属预期副作用）。tray 零改即可读 `usage.routing_decision` / `usage.elapsed_ms`。测试：`tests/gateway/test_api_server_s12_usage_extras.py`（3 项：payload 透传 / helper 读 agent 状态 / 真链路 finish chunk）。已记 `cn-divergences.md` 分类 5。
2. ✅ **`hermes_cli/web_routers/messaging_relay.py` 整删**（4 路由全依赖 relay-link verb）+ `web_server.py` 2 行注册 + 重生成 `serve_handler_ledger.json`。前端 `web/src/lib/api.ts` 调用方保留（死页面 500 → 404，整删归 web 侧减法）。
3. ✅ **`gateway/run_startup.py` 删 `_start_relay_provision_retry` + `_on_relay_provisioned` 两方法 + 调用点**（boot Traceback 噪音根除；`asyncio`/`Platform` import 仍被其他代码使用）。
4. ↩ **`Platform.RELAY` 改判保留**：引用面 = 9 个上游 core 文件（authz_mixin / delivery / config_env / run_adapters / run_notifications / run_shutdown / session_ingress_context / slash_commands / run_startup）+ 15 个测试文件；adapter 已删无人注册，枚举零行为影响；删除 = 每次 bump 撞冲突。与 `cn-divergences.md` 分类 1 "降级而非删除：`Platform` enum 保留上游成员名（2400+ 处 core 引用）"既定政策一致。
5. ⏸ **`agent/peer.py` 延期**：user 决定若要支持 A2A 则接线而非删，归新会话"A2A 平台插件裁剪修正"一并处理。
6. ✅ **`GET /api/audio/elevenlabs/voices` 路由撞车已修**（重生成 ledger 时发现，与 relay 无关）：CN `web_server_cn.py`（85 行、仅此 1 路由，上游 pre-refactor 的陈旧副本）与上游 `web_routers/audio.py` 同名注册；按"上游有更好实现就覆盖 CN 实现"删整模块 + `web_server.py` 注册 2 行，上游版（更严格的非 unscoped 不读 env）接管。ledger 重生成后 633 行无重复、测试转绿；顺带修正既有漂移（删掉 8 行代码里已不存在的 telegram/whatsapp onboarding handler）。

---

下次对齐：**2026-12-20**（三周后，user 发起）。
