# merge-plan-v8 — upstream v0.23.5 bump（K-73 / K-74）

> 2026-11-30 拍板｜执行分支建议 `sync/upstream-v0.23.5-2026-11-30`｜回滚锚点 tag `cn-pre-v0.23.5-bump`（bump 前打）
> 基线：cn 当前 HEAD（含 K-72/K-73/K-74 记录）｜上游目标：`v0.23.5`（11-27，stable；main 领先 614 为 canary 不跟）
> 范围：v0.23.1→v0.23.5 11,959 非 merge commits；冲突面 457（catalog 272/desktop 61/tests 53/telegram 18/locales 17/core ~30）；CN 裁面重裁 256 文件
> 配套：docs/upstream-decisions.md「2026-11-30」段（检查记录）与「2026-11-30 拍板」段（决策与阶段 0 清单）

## 2026-12-01 修正（阶段 1 实做中核出，影响 0.1/0.4/0.5 的语义）

**上游 left-core 外移（五平台整目录移出 core + `Platform` 枚举清零）不在 v0.23.5 内**——
五个删除 commit（feishu `cad3ea20c7` / weixin `880c95e7fa` / wecom `1cf261a8cd` /
dingtalk `69330b0988` / qqbot `449a353522`）全部 ∉ v0.23.5，只在 main 的 canary 窗口
（v0.23.5 release cut 之后）。v0.23.5 实测仍带五平台（feishu 15 / weixin 4 / wecom 9 /
dingtalk 5 / qqbot 12 文件）且 `gateway/config.py` 六成员齐全。
→ **0.1 保护面本次 merge 不会被触发**（护栏仍是未来跟 main / v0.24 的防线，价值不减、
触发时机后移）；**K-74「merge 必删」的表述应改为「v0.23.5 不含删除，跟 main 时才会删」**。

同批核实（v0.23.5 实测）:
- **traits 机制（`registered_trait`/`loaded_entry_any_scope`/四字段）在 v0.23.5 不存在** →
  0.5 的移植是面向 main/v0.24 的**前瞻适配**（本次 merge 中 inert，但因上游无同名符号，
  合并后共存无冲突；声明值仍按 CN 实现事实，可直接用于将来跟 main）。
- **`_shared.secrets_match`/`timestamp_fresh` 在 v0.23.5 存在**（bc7ff51ace ∈ v0.23.5）→
  0.4 清单的 webhook replay 窗口**平台侧**仍需手动补（gateway 侧随 merge 进）。
- **`wants_opus_voice` / `platform_binds_port` 插件读法在 v0.23.5 不存在** → opus_voice 与
  插件端口声明机制同样属前瞻面；v0.23.5 的 core 端口表仍含 feishu/wecom_callback。
- **pyproject marker 实况**：上游 `>= '3.14'` marker 在 merge base（= v0.23.1 tag）里已有，
  CN 的 K-28 剥离是其上的本地改动 → 合并结果天然是「上游版本号 + CN 无 marker 形态」，
  本次只需解开 truststore 冲突块；`uv.lock` 取 CN 侧为基底后按合并后 pyproject 清华重锁。


## 阶段 0 — 断裂面先行（全部做在 cn 分支，照 v0.23.1 bump 验证路径）

### 0.1 保护面 + 测试核销（首做，防自动合并静默吞保留面）
- **五平台目录**：`plugins/platforms/{weixin,wecom,feishu,dingtalk,qqbot}`——上游已删（left-core 外移），merge 必删。决策 K-74：保 CN 版。
- **`Platform` 枚举成员**：DINGTALK/FEISHU/WECOM/WECOM_CALLBACK/WEIXIN/QQBOT——上游 `gateway/config.py` 已清零，merge 后补回。
- **护栏测试**（仿 `tests/plugins/test_a2a_cn_guardrail.py`）：五目录存在 + 枚举成员存在 + `register_platform` 传 **traits**（`thread_reply_anchor`/`opus_voice`/`binds_port_fn`/`listen_port`，base.py 已改查 `platform_registry.registered_trait`，不传则回复锚点/自动 TTS/端口绑定/dashboard 拓扑静默失效）。
- **pyproject extras 续命**：wecom/dingtalk extra 上游已删、aiohttp==3.14.5+qrcode==7.4.2（3.14 marker）进 base——CN 需去 marker（清华重锁）+ 保留 extras；注意锁版本行失步坑（UV_DEFAULT_INDEX 清华源）。

### 0.2 persistence 装配预案（结构最大件）
- 上游：`persistence/`（core/conversation/authority/gateway/housekeeping + sqlite 后端 + `persistence_assembly.py` + `sqlite_support.py` 等新顶层），破坏性收口 `be3d6affc8`；根级 hermes_state*.py 66→4（剩 hermes_state.py/common/registry shim，`hermes_state.py` 标注 v0.27.0 移除）。
- CN：66 个根级文件→`persistence/sqlite/_state/` 位移映射表（dbfile/write/holders/keys/guard/repair/readpool/health/errors 一一对应）；CN 存储补丁接口层重放清单：S12 usage 落盘、压缩管线写入、审批粒度、`f7ed1995c7` prompt-cache clock 契约。`gateway/session_admission.py` 上游已删（规则移入 session_rules/）——CN 审批相关规则核对迁移。
- 记：尽早做一次"装配冒烟"（state.db 读写/迁移路径），不要拖到阶段 3。

### 0.3 缓存/压缩重放清单（~30 条，按 CN 管线语义逐条 cherry-pick，保 CN UNVERIFIED 标记与本地兜底）
- 11-18 归档-prune 架构族：`ebbaa5288e → 535ef5d24e → 3e3043d8f6 → 11c2db7ea1 → 3537d88941 → d23dc1a507 → 6f4aa5e1f5`（先落盘归档再 prune 的整体改造，逐条决策）
- 11-26 竞态族：`6a73bd9390`（tier 单快照/edge compaction 后升级）、`5b1e7de42c`（idle gap 从 transcript 实测）、`4845516813`（过期 cache 也 prune）、`112ec9176b`/`6be2ab575a`/`e068806a92`/`f5a3454590`（keep-alive/在途 reply 折叠/续暖/计价）、`09599f09a0`/`bf24d050e1`（5m 短会话保温）、`4a45994971`（prune 后 tool-result stub 保留细节）
- 执行时逐个 `git show <hash> --stat` 核验（本清单来自深扫 agent 输出，个别 hash 可能需修正）。
- 注：上游 11-18 起 prompt-cache 有生命周期控制器（`16099a4dbb`/`100dd2b3ff`/`8ef538374a` + clock `4a89bc6c02` + cache_ttl auto）——A 档功能，随 merge 天然进入，重放清单只保 CN 管线差分。

### 0.4 五平台删除前改进 cherry-pick（K-74 提出，逐条核对）
- `bc7ff51ace` —— `_shared` webhook replay 窗口（`secrets_match`/`timestamp_fresh`，专为 WeCom/Feishu 写）
- feishu 30 commits / weixin 10 / qqbot 10 / wecom 5（含 replay-window）/ dingtalk 2 中的相关 fix：`git log --oneline <v0.23.1>..<删除commit> -- plugins/platforms/{feishu,weixin,qqbot,wecom,dingtalk}` 逐个核对（上游删除前的改善状态 vs CN 当前版）
- 动线：保 CN 版为基础，cherry-pick 上述改进，再 merge。

## 阶段 1 — 主体 merge（分区解决）
1. **catalog / desktop / tests / locales**：平台化（DU 批量化）。catalog 272 交叠：上游多为纯条目维护（1,681/1,682 yaml，`default: ">=X"` 新字段），CN 保留 catalog_cn。locales：union 并表（17 语言契约，zh 嵌表达式坑）。
2. **core ~30 文件逐个**：hermes_cli 12 / gateway 7 / agent 3 / tools 2 / persistence 等。重点文件：`agent/i18n.py`、`agent/redact.py`、`agent/turn_usage.py`、`toolsets.py`、`hermes_cli/local_runtime/{bootstrap,catalog}.py`（上游 local_runtime 演化 vs K-71 CN 版——按吸收原则"上游更好就覆盖"）。
3. **plugin_api.json 新面核对**：fork_session（`32f9c1f6b3`，experimental）、redact_text（`6600bde0d9`）、register_idle_task（`3845dbb76c`）、turn origin（`130133d66d`）、session_source（`f261cd2d41`）、cron scheduling（`e15640e100`）、gateway silence（`c8bb9645e6`）、OAuth redirect pin（`1478d8e174`）——增量能力，CN 平台按需启用，无破坏。
4. **CLI 面**：跟 `hermes fallback check`（`10533b43c8`；CN 已有 fallback_cmd/config 缺 check，按吸收）、`update --force`（`e038cce570`）、`plugins config`（`63102706e8`）；defer `gateway migrate --backends`（`129755bcfb`+`7eb1a618f7`）、dashboard 生态（`e1e1a55c05`）。退役跟随：`qwen auth`、slash `/sessions→/resume`、`/heartbeat→/loop`（CN 无消费者直接跟）。

## 阶段 2 — 重裁（减法第四次）
- 上游窗口内 CN 裁面 churn 256 文件：telegram 196 / discord 43 / slack 35 / whatsapp 22 等（上游仍在维护这些海外平台）——merge 落后整目录重裁。
- catalog 新条目 1,338 个按 CN 条目标准裁；`docker/`/`nix/`/.github 130 文件。
- 注意：**只裁海外平台目录，不裁共享基础设施**（上轮教训）——`gateway/platforms/{_shared,base,event,webhook,webhook_filters,whatsapp_common,helpers}.py` 全保留。

## 阶段 3 — 保留面核销 + 基线 verify
- 保护面测试（0.1 的护栏）必绿；平台插件真机冒烟（weixin/wecom/feishu/dingtalk/qqbot/onebot/yuanbao/a2a 注册与 traits 生效）。
- 全量测试树 collection 归零破缺（对照 v0.23.1 `e6e647fbab` 标准）；基线对照（0 regression + .env 保护）。
- push + tag（版本节奏 user 决定）；WSL 同步走 fetch+merge（hooksPath 跳过，部署机无 just）。

## 已知风险
1. persistence 拆分 + CN 存储补丁 = 最大工作量与回归面（S12/压缩/审批写入路径全过接口层）。
2. 五平台是 CN 主载具——保护面测试必须先行，且 0.4 的补丁 cherry-pick 要逐个核销（上轮教训：自动合并静默吞保留面）。
3. prompt-cache 契约化（`f7ed1995c7`）与 CN 压缩管线差分重放，缓存前缀神圣的守护点最多。
4. pyproject 三方冲突（marker 剥除/清华重锁/平台 extras 保留）。