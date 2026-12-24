# 审批 shape 指纹重放清单（11ff07345b → 上游 v1.1.0 `approval/gate.py`）

> 阶段 0.2 预案（D-05）。merge 后上游 `tools/approval.py` 是 1,625B shim → `approval/` 包
> （43+ 文件；核心 `approval/gate.py` 113,570B）。CN 的 session 授权 shape 指纹（11ff07345b）
> 全部内容在 CN 单文件 `tools/approval.py` 里，合入时按本表逐项重放进 `approval/gate.py`。

## 1. CN 资产清单（`tools/approval.py` @ `930e5008700`）

| 资产 | CN 位置 | 作用 |
|---|---|---|
| `_session_approved_shapes` 状态 | :56-61 | `grant key -> pattern_key -> set[shape]`；与 `_session_approved` 同 key 命名空间（profile-routed child 隔离） |
| `_SHAPE_BULK_MARKERS` | :332-335 | 批量构造标记（find/xargs/-exec/-delete/glob/--include/--exclude/*/?） |
| `_SHAPE_VERBS` | :338-349 | 破坏性动词表（rm/unlink/rmdir/shred/truncate/chmod/chown/mkfs/dd/git） |
| `_SHAPE_NON_OPERANDS` | :352-356 | 语法 token 集合（不算操作数） |
| `_approval_shape(command)` | :359-410 | 返回 `bulk\|single|verbs(+rm flags)|arity bucket`；无信号返回 `""`（回退 pattern-key 语义） |
| `approve_session(..., command=None)` | :413-432 | session 授权时附带记录 shape（`_approval_shape` 非空才记） |
| `clear_session` 双 store 清理 | :468-475 | `for store in (_session_approved, _session_approved_shapes)` 按 session_key / tuple[0] 清理 |
| `_approval_scope(..., command=None)` | :567-601 | session 命中后查 shape：有记录且不匹配 → `None`（重问）；**legacy 无记录 = 匹配**；permanent 永远 pattern 级；`_SCAN_INCOMPLETE_DESCRIPTION` 恒不预批 |
| `is_approved(..., command=None)` | :604-606 | 透传 `command=` |
| `_persist_choice(..., *, command=None)` | :633-645 | `approve_session(session_key, key, command=command)`（CN 在 `choice in ("session","always")` 时都记 shape；上游改为 separate 分支，见 §3） |

## 2. 上游 v1.1.0 `approval/gate.py` 落点（行号为 `v1.1.0` tag）

| 上游符号 | 行 | 重放动作 |
|---|---|---|
| `_session_approved` | :72 | 紧邻新增 `_session_approved_shapes: dict[str \| tuple[str, str], dict[str, set]] = {}`（含 CN 注释：同 grant key 命名空间） |
| `approve_session(session_key, pattern_key)` | :379-382 | 加 `command: str \| None = None`；`_session_approved.setdefault(grant_key, set()).add(pattern_key)` 后按 CN 逻辑记录 shape |
| `_release_permission_mode_dependents` / `clear_session` | :415-445 | `clear_session` 的清理循环改为双 store（`_session_approved` + `_session_approved_shapes`）；其余（`preapproved.disable`、`_forget_expired_rules` 等）保留上游新增 |
| `_approval_scope(session_key, pattern_key)` | :545-561 | 加 `command: str \| None = None` + CN shape 校验块（注意上游 `with _lock:` 内顺序：`permanent` → `session` → shape 检查 → return "session"） |
| `is_approved(session_key, pattern_key)` | :564-566 | 加 `command: str \| None = None` 透传 |
| 常量/`_approval_shape` | — | 新增区块（CN :326-410 逐字搬；放在 `_approval_scope` 上方或模块 helper 区；保留 CN 的 `_SHAPE_VERBS` 字符类写法——注释说明 security-scanner 会读裸动词） |

## 3. 调用点传导清单（缺一处 → shape 粒度静默退化为 pattern 粒度）

| 上游 v1.1.0 调用点 | 行 | 改法 |
|---|---|---|
| `gate.py` `check_dangerous_command` 的 findings scopes | :1865 | `_approval_scope(session_key, key, command=command)`（对应 CN :1487） |
| `gate.py` `_human_decision`/`_ask_human` 里 `is_approved(session_key, pattern_key)`（:1635） | :1635 | `is_approved(session_key, pattern_key, command=???)`；对码确认此分支的 command 变量（CN 对应 :1363 用 `command=display_target`，上游若变量名不同取 `ask["command"]` / 所在函数参数） |
| `gate.py` `execute_code` 门 `is_approved(session_key, pattern_key)` | :1977 | `is_approved(session_key, pattern_key, command=code)`（CN :1661；上游此处 `command` 是后来构造的 script 字符串，**必须传原始 `code` 参数**，不要传 `script`/`command`——CN 注释同） |
| `gate.py` `_persist_choice(session_key, choice, keys)` | :628 | 加 `*, command: str \| None = None`；`choice == "session"` 分支 `approve_session(session_key, key, command=command)`（注：CN 在 always 也记 shape；上游 always 只写 permanent 不写 session，permanent 是 pattern 级本就不该记 shape → 重放取上游分支结构，**仅 session 记 shape**，行为等价） |
| `gate.py` `_persist_choice` 调用点 | :1456 | 传入当前 ask 的 command（该处在 `_ask_human` 结算里，取 `ask["command"]` 或函数参数，对码确认） |
| `approval/prompt.py` `_a._persist_choice(session_key, choice, [remember_key])` | prompt.py:311 | 若该路径由 `approve`/slash 回答触发且有 command 可用，传入；无 command 则保持 None（= legacy 行为，只记 pattern）——对码确认 |

> 其它调用方（`approval/schedule_card.py:97`、`tools/mcp/policy.py:91`、`tools/cronjob_consent.py:565`、
> `tools/cronjob_turn_proposals.py:173`、`agent/system_prompt.py:366`、`tools/mcp_tool_handlers.py:73`）：
> 上游签名有默认参数 `command=None` → 不传即保持 pattern 级（与 CN 现状一致；CN 这些调用点也没传）。
> 唯一例外：`tools/mcp_tool_handlers.py:73` 在 CN 也没传 → 无需改。

## 4. 测试迁移

- `tests/tools/test_approval_session_shape.py`（172 行）与 `tests/tools/test_approval_find_family_samples.py`（72 行）
  的 import 从 `tools.approval` → `approval.gate`（或 `approval` 包的导出面，对码看
  `approval/__init__.py` 导出列表；上游 `approval/gate.py` 被 `approval/__init__.py` re-export）。
- 上游 `tests/approval/` 全套（~176 文件）走 merge 进 CN，回归时一并跑。
- 建议新增行为断言（红→绿证明重放有效）：
  1. session 授权 `rm -rf a b` 后，同 pattern key 下 `find . | xargs rm -rf` 必须重新询问（`_approval_scope(...)=None`）；
  2. `approve_session(key, pattern)`（无 command，legacy）→ 任意 shape 放行；
  3. profile-routed child（`_session_grant_key` 为 tuple）shape 不串 profile；
  4. `clear_session` 同时清 `_session_approved_shapes`。
- 反例守卫：detached fork 拒审（`17ce5d9af2` 行为）与 shape 互不影响；`_SCAN_INCOMPLETE_DESCRIPTION` 恒不预批。

## 5. 验收

- 上述 CN 4 项行为断言 + 上游 `tests/approval/` 全绿；
- `tools/approval.py` 维持上游 1.6KB shim（不恢复 monolith）；
- 阶段 3 全量套件对照基线零新增失败。
