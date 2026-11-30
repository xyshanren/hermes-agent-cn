# persistence 装配预案 —— 阶段 0.2（upstream v0.23.5 bump，K-73/K-74 落地）

> 2026-11-30 产出｜承接 archive/2026-11-30/merge-plan-v8-upstream-v0.23.5.md 阶段 0.2
> 基线：CN cn @ 05e1b8c169（origin/cn 同步点）｜上游目标：v0.23.5（bdd68e2233）
> 方法：破坏性收口 be3d6affc8 逐文件 diff + 符号级继承核查（v0.23.1 起 56 个根级模块 × 顶层/方法符号全量 grep）

## 1. 上游结构现状（v0.23.5 快照）

```
根级（4 个 shim）：hermes_state.py（DeprecationWarning 转发，v0.27.0 移除）、
  hermes_state_common.py、hermes_state_loop_guard.py、hermes_state_registry.py
新顶层：persistence_assembly.py / process_identity.py / sqlite_support.py /
  storage_errors.py / session_rules/（18 文件）/ persistence/（包）
persistence/sqlite/：
  _state/（13：__init__+common+11 逐字节 rename 模块）
  _backend.py / _holder.py / _registry.py / _schema.py / _schema_ddl.py /
  _dashboard_procs.py / services.py
  conversation/（46，核心为 _store/ 目录——根级模块的函数化吸收点）
  authority/（19）  gateway/（15）  housekeeping/（5）  workers/（8）
persistence/{core,conversation,authority,gateway,housekeeping,workers}/= 契约/接口层
```

**位移图**：be3d6affc8 只删根级旧文件（255 个，含 tests/hermes_state/*）；`_store/` 等
"conversation family" 在破口 commit **之前**已新写就位。故 merge 时根级文件全部是
"对侧删除"，**没有 rename 可捡**——CN 补丁一律按符号映射重放到已重写的目标文件同名函数。

## 2. 位移映射表（CN 根级 56 模块 → v0.23.5 去向，符号级验证）

### 2a. 逐字节 rename → `persistence/sqlite/_state/`（11 个，CN 补丁可直接搬）
dbfile / errors / guard / health / holders / keys / lockguard / lockowners /
readpool / repair / write（rename 相似度 89–100%）

### 2b. 单文件吸收 → `persistence/sqlite/conversation/_store/`（同名短名，函数化重写）
api_content、compaction_display、compression、coverage、detached_results、identity、
legacy_refusal、media、messages（+messages_sql）、mutation_transcript（rewind_in_transaction）、
prompt_refresh、prune_rewrite、rewind、session_list、sessions（+model_config 2 符号）、
sessions_model_config、stored_reads、telegram、timeline、titles、todo（不在 _state，在 _store）、
transcript_repair、usage（+契约 persistence/conversation/usage.py）、delegate_children
（→sessions.py）、fts（→_schema.py + _schema_ddl.py）、schema（→_schema.py + _schema_ddl.py）、
registry（→persistence/sqlite/_registry.py）

> 注意 hermes_state_todo.py 的去向是 `_store/todo.py`，不是 _state/；titles/stored_reads
> 等各带 1–2 个符号落入 _schema.py / conversation/sessions.py 契约。

### 2c. 分散吸收（2–9 文件，merge 时需逐个核语义）
| CN 模块 | 去向 |
|---|---|
| gateway | housekeeping/profile_identity.py（rekey 族）+ gateway/routing.py + authority/coordination.py（handoff 族）+ housekeeping/maintenance.py + _store/gateway.py；约 15 个方法改名重构（save_gateway_routing_entry→session_persistence.save_routing_entry 系等）——人工核对 |
| local | authority/_local.py（commit_local_session 等）+ _store/local.py（11）+ gateway/_local_lineage.py（5）+ session_rules/local_create.py（client_request 三连） |
| local_lineage | _store/local_lineage.py + authority/_local.py（adopt 族） |
| local_migration | authority/_local_migration.py + _store/local_migration.py + session_rules/legacy_local.py（9 标签函数）+ gateway/session_persistence.py |
| maintenance | housekeeping/maintenance.py + admin/_maintenance.py + session_retention.py（auto_archive/prune 族，from_delete_branch）+ _store/write_guards.py |
| mutation_binding | authority/_binding_history.py + session_rules/legacy_local.py |
| mutation_retirement | _store/retirement.py（12）+ authority/_runtime_retirement.py（6）+ gateway/_routes.py（4）+ housekeeping/_retirement.py |
| portability | housekeeping/_portability.py（16）+ _store/portability.py（10）+ 契约 |
| profile_repair | admin/profile_repair.py（18）+ 契约 core/admin.py + core/keys.py |
| search | _store/search.py（35）+ _schema.py（8）+ admin/_maintenance.py（3） |
| terminal | _store/terminal.py + authority/_runtime.py（terminal_admission 族）+ session_rules/results.py（compact_result） |
| worker_lifecycle | workers/_lifecycle.py（13）+ _store/worker_lifecycle.py（insert_session_row_in_transaction） |
| worker_compression | workers/_compression.py（26/29）；**CompressionSnapshot 类无同名继承者**（疑重构为 WorkerLineageView/workers/compression_reads.py Protocol 族）——merge 人工确认 |
| mutations / mutation_branch / mutation_compress / mutation_reset | authority/_mutation.py / _mutation_publish.py（apply/rewind/delete/import、compress/reset_in_transaction） |
| mutation_chat_pick / mutation_prepared | authority/_runtime_picks.py（+契约 runtime.py chat_pick_key） |
| mutation_guards | authority/_runtime_guards.py + core/errors.py（busy_refusal 上收共享谓词） |
| runtime | **大拆分 9 文件**：authority/_runtime.py（16）+ _admission_store.py（16，admission 池新契约）+ workers/_receipt.py + _executions.py + authority/_runtime_ends.py + _mutation.py + 契约 authority/runtime.py、authority/admissions.py、workers/vocabulary.py |
| runtime_workers | workers/_runtime_workers.py（11/11） |

### 2d. persistence 树外落点（4 个，merge 后 import 面变化最大的角落）
| CN 模块 | 去向 |
|---|---|
| ids | **session_rules/session_ids.py**（new_session_id/is_known_session_id + 常量，docstring 保留） |
| pidns | **process_identity.py**（根级新模块，LocalPidNamespace 等全命中） |
| user_copy | **storage_user_copy.py**（根级新模块，StorageFailure 族） |
| wal | **sqlite_support.py**（apply_wal_with_fallback 等 33/35；is_sqlite_wal_reset_vulnerable 与 hermes_cli/sqlite_runtime.py 共享） |

### 2e. hermes_state_common.py —— 拆分 5 路（非 rename）
`_state/common.py`（锁/flock/身份，20 符号）+ `_store/sql_common.py`（SQL 片段工具 15）+
`_schema_ddl.py`（6）+ `sqlite_support.py`（routed_sessions_setting）+ `session_retention.py`
（emit_session_deleted）。**共 56 个模块零 DROPPED。**

## 3. CN 存储补丁接口层重放清单（merge 后逐项核销）

> 重放语义：不走 merge 冲突解决（根级文件对侧删除、目标函数已重写），而是把 CN 补丁的
> **行为**按符号映射接到新接口上，逐个语义核对。

| # | CN 补丁 | 现状接线（cn @ 05e1b8c169） | 重放点（v0.23.5） |
|---|---|---|---|
| P1 | S12 usage 落盘（routing_decision/elapsed_ms + usage 五键） | `agent/turn_usage.py:351 s12_usage_extras` → `gateway/run_turn_runner.py:1076`、`gateway/platforms/api_server.py:3660` 盖章 → 写库走 `hermes_state_runtime.py:874`（import `_MODEL_USAGE_FIELDS/_TOKEN_COUNTERS`）→ `hermes_state_usage.SessionUsageMixin`（该模块持 _MODEL_USAGE_UPSERT_SQL / _TOKEN_UPDATE_*） | `persistence/sqlite/conversation/_store/usage.py`（+契约 `persistence/conversation/usage.py`）；盖章点 run_turn_runner/api_server 不动，只换写库调用 |
| P2 | 压缩管线（CN 自有，含 UNVERIFIED 标记保留/本地兜底） | `agent/runtime_session_store.py:383 SessionCompressionMixin`（hermes_state_compression）+ `gateway/session_worker.py:42 worker_claim_origin`（hermes_state_worker_compression）+ gateway/session_mutation_compress（prepare/finish/fire_post_compaction_hook） | 压缩→`_store/compression.py`（35/50 符号）+ `persistence/sqlite/workers/_compression.py`（worker_claim_origin 等 26/29）；gateway/session_mutation* 族**原样保留**只改 import；**CompressionSnapshot 类去向人工确认** |
| P3 | 审批粒度（CN 特色 09-26 事故修复，11ff07345b 已在 cn） | 规则载点=`tools/approval.py`（命令形态指纹收窄）；存储依赖链 `gateway/session_admission.py`（fingerprint 转发 shim）→ `hermes_state_keys.admission_fingerprint` | keys.py 93% rename 保留函数 → **shim 决策**：保 gateway/session_admission.py 转发 shim（0 改上游，推荐）+ 上游 `session_rules/` 是 onboarding 规则不是审批（不冲突）；或 tools/approval.py 直接 import `persistence.sqlite._state.keys.admission_fingerprint` |
| P4 | prompt-cache clock 契约（`f7ed1995c7`） | **不在 cn 历史**（随 merge 自然进入；与 0.3 清单协作） | merge 后在 agent/prompt_caching.py（CN 漂移 +256 行）核准 clock 读取面 |

**杂项**:hermes_state.py facade 转发 shim 让 `import hermes_state` 的旧消费方继续工作
（DeprecationWarning），仅直接 import 主题根级模块的代码需按上表改路径；tests/hermes_state/*
随上游 rename 到 tests/persistence_sqlite/{conversation_store,coordination,core}/——CN
在旧测试目录里的本地新增用例一并搬移。

## 4. 装配冒烟方案（尽早做，不拖到阶段 3）

merge 到主体后立即（首批冲突一清就做，不等阶段 3）：
1. **schema 装配**：临时 HERMES_HOME 下 `persistence_assembly` 建库 → 跑
   `tests/persistence_sqlite/` 迁移后的测试树（state_db_opens_tracked /
   malformed_repair / repair_non_destructive / network_fs_journal_default 等现成用例）。
2. **读写回路**：state.db 走新 store API 完成一次会话写 → 读 → 压缩 → 归档 → prune
   的迷你链路（对应 P2 重放点）；usage 五键写读（P1）。
3. **迁移路径**：旧库原位升级（auto_vacuum holder gate / WAL fallback /
   journal_mode resolve），对照 `sqlite_support.py` / `_schema_ddl.py` 的版本迁移函数。
4. **导入边界**：`tests/persistence_sqlite/core/test_storage_import_boundary.py` 防
   persistence/ 外 import 守卫；CN 平台补丁重放后跑 `tests/plugins/` 平台族确认无
   根级 hermes_state 残留 import（`grep -rn "hermes_state_" --include=*.py . | grep -v tests` 应只余 shim 名）。

## 5. 风险与人工确认点
1. runtime 大拆分（9 文件、admission 池/worker receipt 为新契约）——P1 写库链与 P2
   的 SessionCompressionMixin 都压在这条线上，重放面最大。
2. gateway / maintenance / terminal 等"分散吸收+改名重构"模块（约 15+ 个方法无同名
   继承者）——按符号 map 后仍要逐个看语义是否被新实现覆盖。
3. CompressionSnapshot 类无同名继承者——merge 时确认是重构还是功能丢失。
4. 3 个 `?` 项已标注的（worker_compression / gateway 改名族 / local._policy_target
   双实契约）在阶段 3 测试核销时一并验证。