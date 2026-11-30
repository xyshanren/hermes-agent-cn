# 五平台删除前改进 cherry-pick 清单 —— 阶段 0.4（K-74，upstream v0.23.5 bump）

> 2026-11-30 产出｜承接 merge-plan-v8 阶段 0.4｜基线 cn @ 05e1b8c169｜目标 v0.23.5
> 候选池：v0.23.1..<各平台删除commit>^ 触碰 `plugins/platforms/<p>/` 的 54 条（feishu 30 / weixin 9 / wecom 4 / dingtalk 1 / qqbot 9），逐条读平台侧 diff + `rev cn` 现状判定。

## 0. 方法论与执行顺序（重要）

- **gateway 侧改动一律不手动补**：bc7ff51ace 的 `_shared.secrets_match/timestamp_fresh`、
  outbound 移动（f8acc26834）、SSRF helper（f69a049eae）、DeliveryOutcome 等全部 ∈
  v0.23.5 历史，merge 天然带入 gateway/core 面。
- **只补平台目录侧**：上游删除的副本里对 `plugins/platforms/<p>/` 的改动，需手动
  cherry-pick 进 CN 保留版。
- **执行顺序 = 先 merge 主体，再逐条补**（多数 ADOPT 依赖 merge 带入的 core 符号，
  见 §3 依赖清单）；`import` REVIEW 三项是 merge 后**运行时必崩**项，合并时最先核销。

## 1. ADOPT 汇总（merge 后逐条手动补进 CN 平台目录，每条附依赖符号）

### feishu（13 组）
| # | 要点 | merge 后依赖符号 |
|---|---|---|
| F1 | comment 配对写改用 `mkdir_under_hermes_home`（4fc866bae7） | hermes_constants.mkdir_under_hermes_home（CN 已有） |
| F2 | comment agent Lark client 改 contextvar `tools/feishu_lark.current_client`（67b3025978） | tools/feishu_lark.current_client |
| F3 | 附件 caption 以 / 开头不内联正文 + 先剥 @bot 自提及（9e8f1b4f79+3159a0091d） | helpers.caption_is_command（或 CN 自实现） |
| F4 | chat type 用 raw_mode + `_synthetic_chat_type` 统一 group 判定（6bb6ea065f+b95df1cb5d） | —（平台侧） |
| F5 | card 兜底授权：缓存 chat type + user_id/union_id/open_id 逐形式尝试（b3d632df07） | — |
| F6 | **reaction/card click 过 admission 门禁（3373215e94+6c7df1ef9f+cfdff9a59d+431e95fef6，安全最高优先）** + 空 allowlist 诊断 | _admit_synthetic/_admit_reaction（merge 后 core 门禁面） |
| F7 | webhook 配额移到认证（token/签名）之后（e22583c7c3） | — |
| F8 | 签名/token 比较改 `secrets_match` + 300s 重放窗口（bc7ff51ace 平台侧 17 行） | _shared.secrets_match / _shared.timestamp_fresh |
| F9 | INFO+ 日志脱敏 HX017（53a5c32f18，adapter/choice_cards/comment 多处） | — |
| F10 | 计数器改 `prompt_id_counter()`（c0223e2191，防重启后旧卡答新请求） | helpers.prompt_id_counter |
| F11 | `approval_refusal(..., choice=)` / clarify `clarify_refusal` / picker-update opener 门禁（17dd06937e+d1aed60ec1+bf77c21427→REVIEW） | approval_actor.*refusal |
| F12 | 媒体下载 `read_httpx_body_with_limit` 限流防 OOM（b80bb675a8） | base.read_httpx_body_with_limit |
| F13 | outbound 注释同步（f8acc26834 注释） | —（顺手） |

### weixin（6 组）
| # | 要点 | 依赖 |
|---|---|---|
| W1 | `_account_dir` 改 `mkdir_under_hermes_home`（8f239226bc） | 同上 |
| W2 | **SSRF 逐跳复查 + 首跳 vetted**（8cd91d670d+9c4734cef8+05a7823198，import `gateway.platforms.helpers`） | helpers.ssrf_checked_aiohttp_get（tools.url_safety 已移走） |
| W3 | `_download_bytes` 改 `read_httpx_body_with_limit`（b80bb675a8） | base.read_httpx_body_with_limit |
| W4 | 拒绝/超限图片 URL 降级为文本发送（95d2983d6f） | — |
| W5 | inbound CDN 媒体也走逐跳校验（9c4734cef8） | 并入 W2 |
| W6 | 注释同步（f8acc26834） | — |

### wecom（3 组）
| # | 要点 | 依赖 |
|---|---|---|
| C1 | `wecom_crypto.decrypt` 改 `secrets_match` + 300s 重放窗口（bc7ff51ace） | _shared.secrets_match/timestamp_fresh |
| C2 | `_standalone_send` 调 `_live_adapter(platform, chat_id, thread_id)` + 捕获 `PermissionError`（20eb64bdbf+c6236f282f 终态） | gateway live_adapter 新签名（merge 带入） |
| C3 | send import 改 `gateway.outbound.senders`（f8acc26834 活 import，**必改防崩**） | gateway.outbound.senders |

### dingtalk（1 组）
| # | 要点 | 依赖 |
|---|---|---|
| D1 | `_standalone_send` import 改 `gateway.outbound.send._error`（f8acc26834 活 import，**必改防崩**） | gateway.outbound.send |

### qqbot（6 组）
| # | 要点 | 依赖 |
|---|---|---|
| Q1 | standalone 投递 retryable/DeliveryOutcome 全链路（b00948a767+e1d3cc86a2，取 e1d3cc86a2 终态） | _shared.DeliveryOutcome |
| Q2 | 图片文本回退置 `link_fallback=True`（faeb5b2bdd） | SendResult.link_fallback |
| Q3 | 附件/C2C INFO 日志脱敏（02ef1204f8+53a5c32f18） | — |
| Q4 | STT 失败 WARNING 脱敏 url_len（efe69bcc0b+bfccf86504） | — |
| Q5 | 审批按钮传 `actor_id=operator_openid`（17dd06937e） | approval 卡签名 |
| Q6 | send.py import 改 `gateway.outbound.senders`（f8acc26834 活 import，**必改防崩**） | gateway.outbound.senders |

## 2. REVIEW（需人工核）
| 项 | 原因 |
|---|---|
| f8acc26834 × 3 活 import | wecom/adapter.py:725、dingtalk/adapter.py:772、qqbot/send.py:13——merge 后 tools/send_message_* 已删，**import 即崩**，合并时最先改 |
| feishu bf77c21427 | picker/update 卡 opener 门禁：CN 已有 `_validate_card_action` allowlist 级授权（部分重叠），opener 绑定是否按上游逐字落需核 |
| feishu b3746e35dd | HTTP webhook 模式 refusal toast 透传：依赖 F11 refusal 系列先落地，核 `_on_card_action_trigger` 返回结构 |

## 3. 移植依赖核销清单（merge 后确认就位再逐条补）
`_shared.{secrets_match,timestamp_fresh,DeliveryOutcome}`、`helpers.{ssrf_checked_aiohttp_get,prompt_id_counter,caption_is_command}`、`base.read_httpx_body_with_limit`、`approval_actor.{approval_refusal(choice=),update_prompt_refusal,picker_refusal,clarify_refusal}`、`gateway.outbound.{send,senders}`、`tools.feishu_lark.current_client`、`hermes_constants.mkdir_under_hermes_home`（CN 已有）。

## 4. 测试核销
每平台补丁落地后跑：`tests/plugins/platforms/` 对应该平台测试族 + 既有护栏（五平台 register/traits）+ 新补丁行为的手工冒烟（feishu 门禁：评论反应/卡片点击授权；weixin：CDN 媒体下载；wecom/qqbot standalone 投递）。import 三项在 merge 后立即 `python -c "import plugins.platforms.wecom, plugins.platforms.dingtalk, plugins.platforms.qqbot"` 冒烟。

## 5. SKIP 归因（不需动）
纯布局重构且 CN 布局不适用（feishu bf353ddde6/797be253e1/e97efa9c35/50604d0133/2ca994d7aa、weixin f69a049eae、c7aad5c800 merge）；净零双commit（feishu 68c9cd437f+8cb040b214、99b14b3cbb）；lint-only（weixin 7defffc296）。