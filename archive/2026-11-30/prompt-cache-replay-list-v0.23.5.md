# prompt-cache/压缩重放清单 —— 阶段 0.3（upstream v0.23.5 bump，K-73）

> 2026-11-30 产出｜承接 merge-plan-v8 阶段 0.3｜基线 cn @ 05e1b8c169｜目标 v0.23.5
> 21 个 hash 全部核验存在且 ∈ v0.23.5；逐条按 **CN 当前管线语义 + 文件重叠面** 决策。

## 0. 结构判定（决定决策类型的前提，2026-11-30 实测）

上游 11-18 起引入整片**新文件**（merge 天然带入，冲突≈0）：
`agent/prompt_cache_lifecycle/`（tier/warmer/edge/in_flight 子包）、
`agent/prompt_cache_clock.py`、`agent/turn_proactive_prune.py`。
演进链：`cache_expiry_compaction.py`（d23dc1a507）→ `prompt_cache_lifecycle.py`
（16099a4dbb）→ `prompt_cache_lifecycle/` 子包（6a73bd9390+）——中间形态在
v0.23.5 已不存在，只认终态。

**CN 漂移实况（逐文件函数级对照）**：

| 文件 | CN 行数 | v0.23.5 | CN 独有符号 | 性质 |
|---|---|---|---|---|
| agent/prompt_caching.py | 377 | 538 | **0** | 上游子集（缺 auto-TTL 8 函数）——merge 是"追上游"，低冲突 |
| agent/turn_context_compaction.py | 512 | 562 | **0** | 上游子集（缺 idle 2 函数）——同上 |
| agent/context_compressor.py | 5725 | 5208 | **8 个**（_part_text/_handoff_only_content/user_originated_turn_view/history_before_user_originated_turn/is_compaction_summary_message/split_user_originated_turn 等） | **CN 管线主载具**（v8 深扫"+256 行"实指此处）——碰它的 commit 必人工重放 |

> 结论修正：v8 计划"prompt_caching.py + turn_context_compaction.py 漂移 +256 行"实锤为
> **context_compressor.py**（CN +517 行 / 8 独有函数）；前两者是子集关系，非 CN 自有面。

## 1. 决策表（21 条）

**M = merge 天然吸收（0 人工，A 档功能随 merge 进入）**
**A = adopt（merge 复核共享面，CN 未漂移处直接跟随）**
**R = reimplement（碰 CN 漂移文件，按 CN 语义重放 + 测试核销）**

| # | commit | subject | 关键文件 | 决策 | 备注 |
|---|---|---|---|---|---|
| 1 | ebbaa5288e | 归档-prune：落盘再删 | context_compressor_prune*+context_engine+turn_preflight | **A** | 归档子系统主建；共享面 CN 未漂移，merge 跟随，归档行为需冒烟 |
| 2 | 535ef5d24e | 未落盘 tool 原样先保留 | prune.py + test | **A** | 同上族 |
| 3 | 3e3043d8f6 | JSON 数组归档走 read_file | tool_result_storage.py + test | M | 新面 |
| 4 | 11c2db7ea1 | 冷缓存默认才 prune；fail-closed 守卫 | **context_compressor.py**+agent_init+config_defaults | **R** | 触碰 CN 漂移主载具 + config 默认值（CN 配置面核对） |
| 5 | 3537d88941 | 冷缓存 clock 从 store 读 | prompt_caching.py + test | M | clock 文件新增，prompt_caching 改动点与 CN 0 独有不冲突 |
| 6 | d23dc1a507 | cache-expiry 压缩每窗口一次 | cache_expiry_compaction+run_watchers+cli_session_mixin | M | 新文件 + 未漂移共享面 |
| 7 | 6f4aa5e1f5 | cache-expiry 压缩绑 profile scope | run_watchers+tui/session_cache_expiry | M | 同上 |
| 8 | 6a73bd9390 | tier 单快照，edge compaction 后升级 | prompt_cache_lifecycle/tier+warmer | M | A 档主线 |
| 9 | 5b1e7de42c | idle gap 从 transcript 实测 | turn_context_compaction.py + test | **A/M** | 上游 append 2 新函数（idle_compaction_admission/idle_reference_timestamp），CN 0 独有 → 低冲突 adopt，**idle 语义 CN 确认** |
| 10 | 4845516813 | 过期 cache 也 prune | **context_compressor.py**+prune+engine+preflight+prompt_caching | **R** | 最大触碰面（含 CN 漂移主载具）；prune 触发面与 CN 管线交互核销 |
| 11 | 112ec9176b | 回复生成期保持请求暖 | prompt_cache_lifecycle/warmer+turn_api_request | M | A 档 |
| 12 | 6be2ab575a | keep-alive 与自身回复排序 | clock+lifecycle+turn_usage | M | A 档；turn_usage 与 CN S12 盖章点（P1 链）共存核对 |
| 13 | e068806a92 | 标记请求首发送即保温 | lifecycle/warmer | M | A 档 |
| 14 | f5a3454590 | 在途请求未标记尾按 input 计价 | lifecycle/in_flight+warmer | M | A 档 |
| 15 | 09599f09a0 | 5m 短会话保温+edge 压缩 | lifecycle 全件+agent_init+prompt_caching | M | A 档；config 默认面确认 |
| 16 | bf24d050e1 | 5m 暖条目不降档 | lifecycle/tier+warmer | M | A 档 |
| 17 | 4a45994971 | tool-result stub 保留细节 | **context_compressor.py**+prune | **R** | 与 CN `_part_text/_handoff_only_content` 语义交叠判断（stub 细节 vs CN 摘要面） |
| 18 | 16099a4dbb | 单一生命周期控制器（warm x3/compact/warm x3） | cache_expiry_compaction+conversation_loop+turn_api_request | M | A 档主线；conversation_loop 共享面 merge 复核 |
| 19 | 100dd2b3ff | 1h cache 到期前压缩空闲会话 | compaction_events+run_watchers+cli_session_mixin | M | A 档 |
| 20 | 8ef538374a | cache_ttl 默认 auto | prompt_caching+agent_init+config_defaults+config_migrations | M | A 档；**CN config 默认面/pyproject 版本迁移核对（CN 配置原则：行为进 config.yaml 不进 .env）** |
| 21 | 4a89bc6c02 | 每会话单一 clock；Nous 5m 上限入数据 | clock+conversation_loop+agent_runtime_helpers | M | A 档 |

## 2. 执行要点
1. **R 类 3 条（4/10/17）**是唯一人工重放面——全压在 `context_compressor.py` 的 CN
   8 函数漂移上：merge 取上游主体，CN 独有函数（user-originated-turn 视图、handoff
   content、part_text 摘要面）必须在冲突解决中原样保留，并分别用既有测试
   （test_compaction_events / test_compression_skill_safety_single_copy /
   test_proactive_prune_* / test_tool_result_stub_text）核销。
2. **5 步清单核对**：prune-archive（1-2）、cache-expiry（6-7）、tier/竞态（8,11-16）、
   生命周期主线（18-21）各跑对应新增测试族（test_prompt_cache_lifecycle/、
   test_proactive_prune_*、test_cache_expiry_*）；CN S12 usage 盖章链与 turn_usage
   变更（12）交汇处回归 run_turn_runner 测试。
3. **A 档启用面**：cache_ttl auto（20）随 merge 天然生效（config_defaults +
   config_migrations），CN 无需预改；5m 保温（15）为纯内部行为，无配置面。
4. 执行时逐条 `git show <hash> --stat` 复核（本表 hash 已核验，个别跨版本行号
   以 merge 时状态为准）。