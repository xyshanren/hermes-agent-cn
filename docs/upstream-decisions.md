# Upstream Decision Log

滚动记录 upstream hermes-agent 每次 release / commit 我们的采纳决策。

## 决策类型（4 选 1）

- `adopt` —— 接受 upstream 行为
- `reimplement` —— 借鉴思路重写（CN 端独立实现）
- `reject` —— 明确不采纳（理由记录）
- `defer` —— 暂不决定（revisit date 必填）

---

## 历史快照

### 2026-06-11 — v0.16 整 release sync（2125 commits）

> scout 全量扫描分类原始数据：`~/projects/hermes-agent-cn-notes/UPSTREAM_CLASSIFICATION_REPORT.md`

> 维护者：Mavis（Mavis 自身 / Orchestrator + Architect）
> 最近更新：2026-06-11
> 工具链：hermes `-z` (deepseek-v4-flash) 派 scout 全量扫描 + 关键词分类
> 输入：`/root/upstream_commits.txt`（2125 commits，从 `git log upstream/main ^origin/cn --format='%s'` 提取）
> 输出原始：`/root/upstream_classification.csv`（2126 行 UTF-8）+ `/root/upstream_classification_summary.md`
> 配套文档：`MiniMax/projects/hermes-agent-cn-notes/PROJECT_NOTES.md` + `ROADMAP.md`

---

## 一、Scout 任务执行回执

```
启动时间：2026-06-11 15:56
完成时间：2026-06-11 16:06（实际处理时间 ~10 min，比预期 1-2h 快）
工具：hermes -z (deepseek-v4-flash, --yolo --ignore-rules)
模式：全量扫描 + 关键词分类
PID：851（已正常退出）
CSV：/root/upstream_classification.csv（214KB，2126 行）
Summary：/root/upstream_classification_summary.md（10KB，170 行）
```

---

## 二、分类结果速览

| 分类 | 数量 | 占比 | 子类 | 数量 |
|---|---|---|---|---|
| **SKIP**（跳过） | **556** | **26.2%** | C1 已删平台/工具 | 87 |
| | | | C2 应删（v0.16 新功能） | 467 |
| | | | C3 T3 不活跃代码 | 2 |
| **MERGE**（合并） | **1396** | **65.7%** | C4 bugfix（CN 保留代码） | 822 |
| | | | C5 新功能/优化 | 574 |
| **REVIEW**（需人工） | **174** | **8.2%** | C6 跨 SKIP+MERGE 混合 | 5 |
| | | | C7 主题模糊 | 150 |
| | | | C8 i18n/翻译 | 19 |
| **总计** | **2126** | **100%** | | |

⚠️ **与原始数据偏差**：scout 输出 2126 行（我们之前数的是 2125）。多出来 1 行可能是 scout 把 Merge commit 重复计入或边界处理导致。**不影响决策**。

---

## 三、SKIP 主题词 Top 10（v0.16 路线冲突全在这）

| 主题词 | Skip 次数 | 类别 | 含义 |
|---|---|---|---|
| **desktop** | 331 | C2 | Electron 桌面应用（CN 已有 hermes-tray） |
| **telegram** | 40 | C1 | CN 已删（.deleted-files.txt） |
| **dashboard-auth** | 36 | C2 | web admin 鉴权（CN 路线不要） |
| **codex** | 33 | C2 | OpenAI Codex 适配（CN 不用） |
| **portal** | 22 | C2 | Nous Portal（CN 不依赖） |
| **discord** | 19 | C1 | CN 已删 |
| **anthropic** | 15 | C2 | Anthropic 直连（CN 走 OpenRouter/SmartRouter 间接） |
| **openrouter** | 13 | C2 | CN 已有自研 SmartRouter |
| **matrix** | 9 | C1 | CN 已删 |
| **gemini** | 8 | C2 | CN 走国产 API |

**关键观察**：
- **desktop 占 SKIP 的 60%（331/556）**——v0.16 整条 Electron 路线对 CN 没用
- **dashboard-auth 36 + portal 22**——CN 主张 CLI + quickstart，admin 后台路线不跟
- **codex 33 + anthropic 15 + openrouter 13**——CN 国产 API 路线不靠这些
- **C1（已删平台/工具）= 87**，跟你 `.deleted-files.txt` 列的清单完全吻合

---

## 四、MERGE 主题词 Top 10（CN 真要合的）

| 主题词 | Merge 次数 | 含义 |
|---|---|---|
| **minimax** | 11 | MiniMax 模型（v0.16 新增 M3） |
| **feishu** | 10 | 飞书 gateway（CN 核心保留） |
| **weixin** | 5 | 微信 gateway（CN 核心保留） |
| **wecom** | 5 | 企业微信 gateway（CN 核心保留） |
| **yuanbao** | 4 | 元宝 gateway（CN 核心保留） |
| **kimi** | 4 | Kimi/Moonshot（CN 国产 API） |
| **deepseek** | 3 | DeepSeek（CN 国产 API） |
| **qwen** | 2 | 通义千问（CN 国产 API） |
| **dingtalk** | 2 | 钉钉 gateway（CN 核心保留） |
| **ollama** | 1 | 本地模型（CN 保留） |

**关键观察**：
- **feishu/weixin/wecom/yuanbao/dingtalk 共 26 个**——5 个 CN 国内平台 8 周有真更新
- **minimax 11 个**——v0.16 新增 M3 + native providers 路由
- **kimi/deepseek/qwen 共 9 个**——国产 API 上游也在动
- ⚠️ **ollama 只 1 个**——上游对本地模型改动很少，CN 走自研 SmartRouter 路径

---

## 五、REVIEW 重点（需人工判断）

### 5.1 C8 i18n / 翻译类（19 commits）— **优先级最高**

scout 列了 19 个 C8 commit，**最关键的是 4a1907b（@JimLiu #38241，full Simplified Chinese 翻译）**——会跟 CN 自己的 i18n 撞。

| 决策维度 | 选项 |
|---|---|
| **i18n 框架层改动** | 评估是否升级到上游的 typed i18n layer（更可扩展） |
| **中文翻译文件** | 跳过（CN 已有自己的中文 message） |
| **其他 locale（ja/zh-Hant/ko）** | 跳过（CN 只关心简中） |
| **Windows locale 解码（schtasks）** | **值得看 diff**——可能是真 bugfix |

**建议**：先看 4a1907b 的 diff，对比 CN 现有 `agent/i18n.py`，再决定**升级** vs **维持现状**。

### 5.2 C6 跨 SKIP+MERGE 混合（5 commits）— **必须逐个处理**

```
fd87c61  [openrouter, qwen]     feat(models): add qwen3.7-plus to nous+openrouter
0b46c41  [anthropic, minimax]   fix(vision): convert video_url blocks for MiniMax
63e8248  [desktop, minimax]     fix(desktop): order xAI Grok after MiniMax in OAuth
a8526a4  [openrouter, minimax]  chore(models): bump minimax to minimax-m3
cddb728  [whatsapp, weixin]     fix(gateway): config.yaml path for WhatsApp/Weixin delays
```

**关键点**：
- `cddb728` 涉及 **whatsapp（CN 删）+ weixin（CN 保）**——必须 cherry-pick only weixin 部分
- `0b46c41` 涉及 **anthropic（CN 不要）+ minimax（CN 想要）**——只挑 minimax 部分
- 其他 3 个基本是**模型目录更新**——`openrouter`（CN 不用）+ `qwen/minimax`（CN 想要）——只挑模型名部分

### 5.3 C7 主题模糊（150 commits）— **批量扫一遍**

scout 列了 30 个 Top C7，关键词特征：
- **dashboard 相关**（8 个）—— CN 不做 web admin，可全跳
- **photon 相关**（7 个）—— 上游某模块，CN 不明，需查
- **website/docs**（5 个）—— CN 路线不要
- **cron / slash / windows 安装**（少量）—— 可能是真 bugfix，需看

**建议**：开 1 个"扫 C7"的 mini-session，逐个 `git show <sha>` 看 diff，标记成 SKIP/MERGE。

---

## 六、合并执行计划（v1）

### 阶段 1：必合（无争议）

| 操作 | commits | 风险 | 工作量 |
|---|---|---|---|
| Cherry-pick 所有 C4 bugfix | 822 | 低（命中 CN 保留代码） | **3-5 天** |
| Cherry-pick 安全相关 | 若干 | 极低（CVE 类必合） | 1 天 |

### 阶段 2：筛选合

| 操作 | commits | 风险 | 工作量 |
|---|---|---|---|
| C5 perf/refactor | ~200 | 低 | 2 天 |
| C5 feat 筛选 | 574 | 中（可能引入 CN 不需要依赖） | 3-5 天 |
| C6 混合 cherry-pick | 5 | 中（需精确挑 hunks） | 1-2 天 |

### 阶段 3：人工判断

| 操作 | commits | 风险 | 工作量 |
|---|---|---|---|
| C7 模糊扫一遍 | 150 | 中 | 2-3 天 |
| C8 i18n 决策 | 19 | **高**（决定 i18n 路线） | 1-2 天 |
| C3 决定（永久删 T3 vs 维持） | 2 | 中 | 1 天 |

**总计预计**：**2-3 周密集工作**（分 6-8 个小批次跑）

---

## 七、关键发现

### 7.1 路线冲突 77% 来自 desktop/portal

```
SKIP 556 总数中：
  desktop:        331 (59.6%)
  dashboard-auth:  36 (6.5%)
  portal:          22 (4.0%)
  electron:         6 (1.1%)
  = 395/556 (71.0%) 来自 "Electron + admin 化 + Nous Portal" 整条路线
```

**含义**：**v0.16 整条"desktop 化 + 商业 SaaS 化"路线**对 CN 没用。CN 跟 v0.16 的路线分歧是**根本性的**（个人/小团队 vs 全栈 SaaS），不只是局部技术分歧。

### 7.2 C4 822 bugfix 是金矿

C4 占总 commit **38.7%**，全是命中 CN 保留代码的 bugfix。**这才是真正要合的债**——8 周的真 bug 修复，95%+ 零冲突。

### 7.3 5 个国内平台是真更新

feishu/weixin/wecom/yuanbao/dingtalk 8 周有 26 个有效更新——说明上游也在动国内渠道（虽然 CN fork 后有自己的实现，但**上游改进可借鉴**）。

### 7.4 minimax 11 个 commit 需重点

v0.16 把 MiniMax 提到了 native provider 级别，CN SmartRouter 需要对齐——这些是 MERGE 必看。

---

## 八、风险与决策点

### 8.1 i18n 路线决策（你需要拍板）

| 选项 | 含义 | 影响 |
|---|---|---|
| **A. 升级上游 typed i18n** | 替换 CN 现有 `agent/i18n.py` | 工作量 1-2 周；所有 `t(...)` 调用点改 |
| **B. 维持 CN 现状** | 跳过 19 个 C8 commit | 0 工作量；但失去上游改进 |
| **C. 选某些 commit 合** | 只挑 schtasks 解码 + 框架层改进 | 折中 |

**建议**：**先看 4a1907b 的 diff**（@JimLiu typed i18n PR），评估升级成本再决定。

### 8.2 T3 不活跃代码 2 个 commit 怎么算

scout 标记 C3=2。**问题**：T3 本身就在 CN 仓库里（保留但不维护），上游修了 T3 的 bug——**这 bug 在 CN 仍然存在**。

| 选项 | 含义 |
|---|---|
| 跳过（不修 T3 bug） | 保持 T3 标记一致 |
| 修（cherry-pick C3 修复） | 跟 T3 路线冲突——既然"不维护"就别修 |

**建议**：**跳过 C3**，跟 T3 路线保持一致。

### 8.3 cherry-pick 工作流选型

| 方案 | 优 | 劣 |
|---|---|---|
| **手动 `git cherry-pick` 一个一个** | 精确控制 | 822 个 commit 太累 |
| **`git rebase -i upstream/main` 交互式** | 快 | 引入 2125 commits 到 cn 历史的混乱 |
| **`git merge upstream/main` + 解决冲突** | 主流做法 | 冲突量可能巨大 |
| **写脚本批量 cherry-pick + 自动检测冲突** | 折中 | 需要写脚本 |

**建议**：先做小批量（10-20 commits）cherry-pick 试水温，看冲突率再决定。

---

## 九、给 ROADMAP 的更新

原 ROADMAP.md 第 1 时间窗口（2026-06 本月）的目标"scout 报告 → 拣选 MERGE"已经完成。**下一步**：

- [ ] 你拍板 i18n 路线（§8.1）
- [ ] 我写 cherry-pick 工作脚本（自动化 §8.3 路径 4）
- [ ] 试 10-20 commits 批 cherry-pick
- [ ] 跑测试套件（pytest + cargo test）
- [ ] 解决首批冲突

预计 6 月剩余时间可完成 §6 阶段 1+2（约 12-15 天），阶段 3 推到 7 月上旬。

---

## 十、附录

### 10.1 原始数据

- **CSV**：`/root/upstream_classification.csv`（214KB，2126 行，UTF-8）
- **Summary**：`/root/upstream_classification_summary.md`（10KB，170 行）
- **输入**：`/root/upstream_commits.txt`（2125 行 commit subject）

### 10.2 scout prompt 与工具链

- **Prompt**：`/root/scout_prompt.md`（约 6.9KB，含 C1-C8 规则 + 关键词清单）
- **执行**：`/root/hermes-venv/bin/hermes -z "..." -m deepseek-v4-flash --provider deepseek --yolo --ignore-rules`
- **备用工具**：`atomcode`（REPL 模式不适合单次任务，下次优先场景是"多步工具调用"）

### 10.3 下次升级路径

如果未来还要做类似的全量扫描任务：

1. 优先 `atomcode`（本月内 atomcode trial 仍有效）
2. hermes `-z` 作为 fallback
3. CSV 用 UTF-8，scout 跑完落 `/root/` 不污染仓库
4. 30min cron 监控 + 进程死了报警

---

## 2026-08-12 重新审视 (时效性警告)

> **2026-06-11** scout 数据已经 **2 个月过期**, 期间 upstream main 推了 v0.17 / v0.18 / v0.19 / v0.20 多个 release. **2026-08-09 Sprint 13a v0.20.0 sync** 已经 fast-forward merge upstream main 1785 commits (commit `90faf101c`), 本文件数据**仅作 v0.16 release sync 历史快照**, 不反映当前 upstream 状态.
>
> **5 C6 commits 当前状态 (2026-08-12 audit)**:
>
> | Commit | Subject | 当初建议 | 当前实际 (v0.20.0+cn.5) |
> |---|---|---|---|
> | `fd87c61` | feat(models): add qwen3.7-plus to nous+openrouter | cherry-pick qwen 部分 | **deferred** — 整体 merge 已含 commit, 但 openrouter 路径可能 dead (CN 已自研 SmartRouter), 需 v0.20.0+cn.5 实跑 verify |
> | `0b46c41` | fix(vision): convert video_url blocks for MiniMax | cherry-pick minimax 部分 | **applied via merge** — minimax 路径已 1:1 配对, anthropic 路径 CN 已删 dead-end |
> | `63e8248` | fix(desktop): order xAI Grok after MiniMax in OAuth | cherry-pick minimax 部分 | **rejected** — desktop 整条路径 CN 已删 (v0.17.0 减法, `apps/desktop/` 全砍), commit 随整体 merge 引入但 dead code |
> | `a8526a4` | chore(models): bump minimax to minimax-m3 | cherry-pick minimax 部分 | **applied via merge** — minimax 命名 1:1 配对 |
> | `cddb728` | fix(gateway): config.yaml path for WhatsApp/Weixin delays | cherry-pick weixin 部分 | **applied via merge** — weixin 路径 CN 保留, whatsapp 路径 CN 已删, 整体 merge 后 weixin 部分自然生效 |
>
> **整体策略调整**:
> - 2026-06-11 时的"5 C6 必须逐个 cherry-pick"判断已经被 **整体 fast-forward merge** 替代 (Sprint 13a, commit `90faf101c`)
> - 整体 merge 后, 5 C6 里的"CN 想要"部分自然合并, "CN 删"部分虽然引入但成 dead code (Python import 但 0 引用, grep 0 命中验证)
> - 后续 sprint (16+) 重新 scout 时, 5 C6 应该作为"已应用"或"已 reject" 标记, 不再 defer
>
> **未来 scout 计划**:
> - 2026-08 末 (v0.20.0+cn.5 → v0.21.0) — 重新跑 scout, 跟 v0.16 数据对比
> - 触发条件: upstream new commits > 1000 OR upstream new tag (2026-10-01 cron `hermes-cn-quarterly-borrow-audit` 自动 fire)
> - 模板: 复用本文件 §1-§10 结构, 增量更新"历史快照"section

---

## 2026-09-25 Jev 类决策模型评估 (NeoHorse-Jev-4B) — defer

**背景**: "System One" 决策模型范式 (TypeSafe Jev 引爆, 一周内出现开源复现) 与本分支原设想的"智能路由模型 (需微调)"不谋而合. 评估 4 选 1 结论:

| 对象 | 决策 | 一句话理由 |
|---|---|---|
| TypeSafe Jev API | **reject** | 路由状态=用户消息原文出第三方 API (数据驻留未公开, CN 生死线) + 远程 820ms/轮不可接受 |
| NeoHorse-Jev-4B (官方 GGUF, Apache-2.0) | **defer → 规划完成** | 主候选; 决策训练开箱即用, 微调降级为可选优化; 回放数据说话后才动手 |
| 基元律动 0.95M 路由器 | **watch** | MS 无权重, 官方核实中; 不影响架构 |
| Laya (ConvAI, Apache-2.0, 421M encoder) | **watch** | 开源 Jev 复刻, 但开箱高基数分类弱 (Banking77 0.425 vs Jev 0.870)、定制域需微调, 不够格换 consumer #1; 价值在: 长 state 消费者 (encoder 原生 8k 级 vs NeoHorse 384-token 上限) / CPU 冗余 (不占 4060 显存) / 用回放集微调做置信度校准对照 (打 live conf median 0.295) |
| SemIf / open-jev | 参照 | 证明范式一周可复现, 不抢跑 |

**架构边界 (已拍板)**: 独立 System-1 决策服务 + 多消费者, SmartRouter 只是 consumer #1; 决策逻辑在 hermes 侧, hermes 拿选定模型调 AIMC; AIMC 保持透明 (多客户端 zcode/dsh/RAG/db-center, 语义改写 = breaking change). 红线: per-turn 工具 schema 过滤不做 (cache 神圣性), 主模型绕行 deferred.

**部署**: 决策服务落**本机 WSL**（与 hermes 同机 localhost 直连; CUDA 经 Windows 驱动旁路直通, toolkit 装 WSL 内; 隔离内网 Linux 机方案搁置为备选）。随包 GGUF runtime, pin llama.cpp `9425611`@2026-09-23, Q4_K_M。Windows 原生/Ollama 跑不了 (构建 Linux-only + prefill-only 概率接口不在 Ollama API 面; 需要本地冗余走 WSL 同一套 Linux 构建, 不做原生 Windows 移植); hermes fail-open 回规则层. **✅ 2026-09-25 WSL 全链路验证通过**: 构建/冒烟/服务化全绿, 热态延迟 mean 91ms / p95 116ms, Choice 决策正确 (HTTP 端到端 113ms), 详见规划文档 §5c.

**详细规划**: `docs/plans/2026-09-25-jev-decision-layer-plan.md` (Step 0 回放集 → Step 1 Linux 环境部署+概率验证 → Step 2 影子模式 → Step 3 生效+规则降级 guardrail; 每步带门检).

**2026-09-28 追加** (mu 双引擎报告交叉核对): 报告主张的"接入 Jev/Laya 决策层"与我方已实施路径同向 (本地模型而非远程 API), **无架构增量**; 其信息量在两点: ① 确认 **consumer #2 (上下文过滤) 的价值次序**——mu 五个决策点中"工具输出筛选"是其核心创新, 与我方路线图排序一致; ② 提示**新消费者候选: 审批闸门** (mu ⑤ Jev 审批), 已列入规划文档 §7 候选 #4。TypeSafe Jev API 的 reject 结论不受影响 (报告未考虑数据驻留)。Laya → **watch** (理由见上表), 触发条件见下。

**Revisit 条件**: NeoHorse 大版本变更 / 0.95M 权重开源 / 影子期数据异常 / consumer #2 立项时做 "NeoHorse 分块 vs Laya 长 state" 离线 A/B / Laya 出经第三方验证的中文决策 checkpoint; 方向退出条件见规划文档 §10.

---

### 2026-10-20 — v0.21 + v0.22 双 minor base bump 前置分析（18,198 commits）

> 完整扫描：`archive/2026-10-20/scan-2026-09-19-to-10-19.md`（4 路子代理深扫，hash 全验证）｜候选池：`CANDIDATES.md` K-19~K-37
> 窗口 2026-09-19→10-20，18,198 upstream commits（CN 保留路径 8,597）；上游 v0.21.0→**v0.22.2**，CN 仍 v0.20.0。

**总体判定**：**分三阶段推进的 base bump**——阶段一 P0 cherry-pick（零结构冲突，~1.5d）→ 阶段二 bump 主体（结构工程，~5-7d）→ 阶段三 one-gateway runtime / local_runtime 拍板。

**阶段一 P0（adopt 为主）**：

| 簇 | 判定 | 理由 |
|---|---|---|
| K-19 Prompt cache 红线修复（9c18b383de / e56c8d6ddb / ec78ae2211 / 3bf97898ac） | **adopt** | CN 红线"prompt caching 神圣"直接受益；ec78ae2211 是唯一"加法而不动 system prompt 结构"的改动 |
| K-20 Approval 闸门 + allowlist 同步 | **adopt + reimplement** | allowlist 写回竞态是安全回归；模式表增量纯行；A2 即时回收语义需在 CN 位置重实现 |
| K-21 依赖 CVE（PyJWT critical / urllib3 / mcp / httpx2） | **adopt** | critical CVE 必升；但 mcp 2.x 需连带 httpx2 且与 K-29 同批 |
| K-22 state.db / memory 韧性（接续 K-15） | **adopt** | WSL state.db 133MB WAL 痛点 + 静默失败红线 |
| K-23 CN provider 定向修复 | **adopt** | 阿里 guardrail / DeepSeek / MiniMax 直接收益 |
| K-24 渠道韧性 4 件（weixin/feishu/dingtalk/qqbot） | **adopt** | CN 6 平台上游原生维护中 |
| K-25 运行时解释器自保护 floor（541e4dc0ba） | **reimplement** | 与 CN HARDLINE 同构，写在 CN 自己的 approval 位置 |
| K-26 Tirith 退役后 core 检测回流（凭据外传 + 不可见 Unicode） | **reimplement** | 上游删 tirith 但把最有价值的两类搬进 core；与 CN semantic firewall 职责邻接，作 firewall 恢复的参照基线 |

**阶段二 P1（bump 主体，结构工程）**：K-27 平台 core→plugin 搬迁（🔴 最高风险，weixin/qqbot/yuanbao 逐文件手工 re-port 2-3d，**不可 cherry-pick**）｜K-28 Python 3.14 marker 剥离 + 3.14-only 语法回补（不做则 py3.11 缺 46 个依赖 + gateway import 失败）｜K-29 mcp 2.x + httpx2｜K-30 cli.py 18,664→1,796 拆解（**defer，先拍板**）｜K-31 默认值回写（max_turns 500→None / turn_lease 1800→5s / bot_loop_guard / cron_drain_timeout 全部回写 CN 安全值）｜K-32 deferred-to-bump 白拿 20 commits｜K-33 依赖删除跟随。

**阶段三 P2（拍板）**：K-34 one-gateway runtime（eb75627faf，1968 文件，本窗口所有 approval 语义改动的前提）｜K-35 上游 local_runtime 子系统 vs CN local-models（同 64K floor 不同判据）｜K-36 gateway 核心分解｜K-37 cron 重写。

**reject**：海外 19 平台（上游仍维护 793 commits）｜apps/desktop（13,961 commits）｜onboarding（22 feat）｜plugin-catalog（545）｜海外 provider/模型/connectors｜Telegram DM topic transfer｜session.export TUI /save｜stable release 通道（CN 走 pip -e）｜claude-subscription-directsdk｜docker sandbox ownership（CN 已裁 docker 栈）。

**CN 特色（本轮独立实现，不提上游）**：**session 授权粒度**——2026-09-26 事故真因是 session 级 pattern 批准按描述字符串 key 授权（一次"删两个 lib 目录"的 rm -rf 批准静默放行 326 目录的 find|xargs rm，详见 `docs/approval-classifier-gaps.md`）。上游本窗口给了两个相关但 grain 不同的新物：A2 配置级（allowlist 即时回收）、A4 回合级（`viewer_turn` contextvar 豁免），均**不覆盖** CN 事故的 pattern-key 粒度。CN 方向：session 批准 key 改**命令形态指纹** + 命中规模/批量语义变化时强制重弹。**reimplement（CN 原创）**。

**Revisit 条件**：K-30/K-35 需 user 拍板（cli.py 拆解路线、CN local-models vs 上游 local_runtime）｜阶段二 bump 完成后重算 2027-01-01 季度窗口｜上游 0.95M 权重开源 / NeoHorse 大版本变更（见 Jev 段）｜bump 完成后需复核 CN config 漂移（模型更名致静默 404，K-14 同族）。

---

### 2026-10-20 拍板：K-30 cli.py 拆解 + K-35 local_runtime 融合 + WSL 部署

**K-30 cli.py 拆解路线**：**跟上游拆成 ~1,796 行**。CN 的 cli.py 当前 18,664 行单体，本地改动（glyph layout、/refine、/heartbeat、voice 等）落在被上游搬走的那 18k 行里——bump 时按上游新结构（`cli_commands_mixin`/`cli_tui_mixin`/`main_desktop.py` + argv 层搬 `agent/legacy_cli.py`）重新组织，CN 本地功能逐条重放进对应 mixin。工作量含在 K-28 bump 主体里。

**K-35 local_runtime 融合设计（adopt 服务层 + 保留 CN 资产层 + ModelScope 通道 + Ollama opt-in）**：

上游 `hermes_cli/local_runtime/`（20 模块 5,081 行）= **托管 llama.cpp 运行时**：自管二进制 + 监督 llama-server 常驻 + 按层估 KV（estimator 知道 SWA/SSM recurrent 张量）+ 硬件预算（discrete 卡信任 nvidia-smi 扣 9%/2GiB 桌面余量、UMA 从可用物理内存减 20%）+ 上下文阶梯（FLOOR=64K→96K→144K→216K，依据 161 个真实会话统计）+ **下载前定价**（catalog.json 每条目带 estimator 输入，下载 GB 前就能算装不装得下、多快）+ **全自动推荐**（`recommended_entry()` 识别产品默认 → 否则常驻且预测 ≥20 tok/s 的 quality 最优 → 装不下返回 PhysicsRefusal、慢的不推荐但可浏览 opt-in）+ 作为 `llamacpp-alias` provider 接入 agent。**能跑离线 agent loop**（模型下载一次后 llama-server 在 127.0.0.1 常驻，含 vision 格式管理）。

CN `model_manager.py` = **资产层**（`hermes local-models` CLI 下载/登记 STT/TTS/小 LLM 的 GGUF，从 ModelScope/HF；`load_embedded_model` 嵌入式加载小模型），不负责常驻服务——CN 主本地 LLM 服务现役靠 Ollama（`HERMES_OLLAMA_HOST` 桥）+ neohorse decision service（只管 Jev 路由）。两者**互补不冗余**：上游缺国产模型目录 + 国内可达下载通道，CN 缺预算/定价/推荐/服务。

**融合方案**：
1. **目录融合**——CN 国产模型条目（Qwen3/MiniCPM5/GLM-4 系列）按上游 catalog schema 补齐 estimator 输入字段（从 GGUF 元数据抄，CN 有同款 stdlib 读取器可自动提取），并入 catalog.json → 国产模型自动进 `recommended_entry` 推荐池，硬件自适应推荐对它们同样生效。
2. **下载通道融合**——上游 `install_files()`/`hf_browse.py` 走 HF 直连（国内不可达）；CN 把下载层抽接口：**默认 ModelScope**（已有 `_download_via_snapshot` + MODELSCOPE_TOKEN 现成），HF 作 fallback。实现按 SSRF 约束（仅 http/https、host 校验拒 localhost/环回/私有/保留）。
3. **CLI 收敛**——CN `hermes local-models` 退役为薄壳调 local_runtime `ensure_model_ready`/supervisor，避免两套并行 CLI。CN 保留增量：ModelScope 通道、国产目录条目、quickstart 接线。
4. **Ollama 桥降级 opt-in**——主路径切 local_runtime 托管 llama-server；`HERMES_OLLAMA_HOST` 留给已有 Ollama 或想走 CPU 的用户，不删。
5. **64K floor 判据迁移**——从"读 Ollama num_ctx"切到"上游 GGUF + 硬件预算 estimator"（升级，更准）；CN 的 `3de7140bcd` hump 重放进新 `agent_init_ollama.py`/`context_policy.py`。

**WSL 部署结论**：上游 local_runtime **原生支持 WSL + Windows GPU passthrough**——`hardware.py` 显式找 `/usr/lib/wsl/lib/nvidia-smi`（WSL CUDA 驱动固定路径），CUDA backend 走 `libggml-cuda.so` 用宿主 Windows GPU；`recovery.py` 专门处理 WSL 时钟漂移对进程恢复的干扰。Windows 直跑也原生支持（ctypes 加载 ggml dll + System32 nvidia-smi + 进程树隔离 + windows_hide_flags）。**CN 现有 WSL 部署可平滑切到 local_runtime**：Jev 决策服务不动，主 agent loop 本地模型服务从 Ollama 桥切到 local_runtime 托管 llama-server（同 WSL + Windows GPU，对用户透明升级）。

**WSL 微调 TODO（可选）**：上游 discrete 卡的桌面余量扣减（9%/2GiB）对纯 WSL 部署过度保守（WSL 进程不挂 Windows 桌面），CN 检测到 WSL 环境时可降此余量（如降到 1GiB 地板）。micro-tune，不影响主干。

**Revisit**：bump 完成后复核 CN catalog 国产条目 estimator 字段是否齐全 + ModelScope 下载通道 SSRF 校验 + WSL 桌面余量微调实测收益。

---

### 2026-10-20 拍板：v0.22 base bump 后重新落实 CN 减法

**背景**：v0.22 bump（upstream 18,198 commits 合并，commit `a43a3da90e`）把 v0.15/v0.17 两轮裁掉的海外平台/供应商/技能/工具链整片带回。根因是**结构搬迁**——上游把平台实现从 `gateway/platforms/*.py` 搬到了 `plugins/platforms/<name>/` 插件目录（另加了 `plugins/model-providers/<name>/`），merge 解析取了上游侧，CN 之前的"整目录 `git rm`"逐条失效。判定依据：`git ls-tree -r --name-only <bump-pre CN tree>` 显示被裁目录在 bump 后 CN 树里重新出现。

**决策（4 选 1 = reject，附少量 reimplement）**：

| 上游新增面 | 决策 | 理由 |
|---|---|---|
| 22 个海外 platform plugin | **reject** | CN 用户群不含这些平台；core 面（api_server / webhook / cron / cli）保留 |
| 29 个海外 model-provider plugin | **reject** | 国内不可达 / 不符合国产生态；保留 13 个国产 + 通用 |
| `docker/` `nix/` `optional-mcps/` `gateway/relay/` `apps/bootstrap-installer/` | **reject** | CN 走 CLI/TUI + hermes-tray，不引 Docker Hub / Nix / connector relay |
| `optional-skills/` 海外组 + 9 个子技能 | **reject** | 依赖被封服务（X / Reddit / Stripe / Polymarket / crypto / HF / DDG） |
| `plugins/image_gen/` `plugins/google_meet/` `plugins/teams_pipeline/` | **reject** | 依赖海外服务 |
| `plugins/computer_use/`（v0.22 新增，含内置 `cua` driver） | **keep（偏离 ledger，已核对）** | v0.17 裁的是 `skills/computer-use/`；plugin/driver 是本地 GUI 自动化，裁掉打断 `hermes computer-use` CLI 与 core `tools/computer_use` |
| `plugins/video_gen/` | **keep（ledger 未列）** | 可自托管 |
| decline 契约（`EGRESS_DECLINE_CODE` / `declined_send`） | **reimplement** | 从 relay 抽到 `gateway/egress_decline.py`：local session 的 clarify 拒绝仍产生结构化 decline，丢了它"被拒目标被当普通失败重发" |
| `Platform` enum 的海外成员名 | **keep（不删）** | 2400+ 处 core 引用；删掉是大重构且无功能收益。"可不可用"改由 `hermes_cli/platforms.py::CN_DISABLED_PLATFORMS` 单点判定 |
| `docs/` 整目录 | **reimplement** | bump 把 CN 自己的 `docs/`（含 cn-divergences / upstream-decisions）整片带走了；本轮从 v0.21 树恢复 |

**when-to-delete**：若上游把 CN 六个平台 / 13 个 provider 回迁进 core（不再是 plugin），`CN_DISABLED_PLATFORMS` 与本表整体作废，可直接删。

**Revisit**：季度窗口（2027-01-01）复核 `plugins/model-providers/` 是否又长出新的海外 provider；`gateway/relay/` 若上游开源化 connector 协议并有国内可用部署，再评估。

---

### 2026-11-12 — v0.23.1 缺口深扫（8,286 non-merge commits，v0.23.0 Hearth minor）

> 完整扫描：`archive/2026-11-12/scan-2026-10-19-to-11-12.md`（4 路子代理深扫）｜候选池：`CANDIDATES.md` K-38~K-70
> 窗口 `9cb34e9e28..3b42157858`（2026-10-19→11-09），上游 v0.22.3→v0.23.1（含 **v0.23.0 Hearth** minor + 5 patch）；CN base ≈v0.22.2+384。上游日 commit 加速到 ~1000。

**总体判定**：**bump 必要性高**。2026-10-20 拍板的 defer 项已全部上游落地——K-34 one-gateway 完整落地并修完一轮 breakage、K-30 cli 拆解终态定型（cli.py 1,792 行 + 18 mixin，CN 欠 8 个新文件）、K-35 local_runtime 底盘继续演化（llama.cpp b11671 + DFlash）。**K-37 cron 重写疑似被取代**（38 条全为既有调度器修补，降级"逐条吸收"）。

**bump 前置拍板**（K-38~K-44，详见 CANDIDATES）：① browser 工具面断裂（上游删旧 browser_* 全家只剩 browser_exec，倾向跟随+CN 自持 session 层）；② CJK FTS5 reject 上游删除（上游"从未发布 .so"理由对 CN 不成立）；③ yuanbao 上游撤退→CN 自维护 + 12 条 left-core 修复手工重放；④ mcp serve/claw/import-agent 三命令去留；⑤ OneBot vendor 拍板；⑥ vault keychain defer；⑦ K-34 强制带入 + 三大热文件同步白名单。

**P0 adopt 精华**（K-45~K-60）：CVE 依赖批（Pillow 13 critical 等 6 项）、**CJK 终端渲染修复族**（中文用户直接痛点）、delegation subagent cache 热身门（红线增量）、compression prepare_ahead+UNVERIFIED（缓存安全）、cron cancel+timezone、approval 硬化系列（K-20/K-25 延续）、redact 拆分+40 条精度（K-26 延续）、CN 6 平台更新金矿（feishu 21/qqbot 9）、代理秘钥掩码长线 35 条、bot 互嗨防护、hermes-update.sh 加固三件、pm 加固选抄、edge-tts 403 修复。

**新发现**：① CN 维护者的 gateway 后台任务重构（6cfdb53323）已进上游——CN↔上游双桥打通，CN 重构可直接提上游；② 上游 optional-skills 删 22 个与 CN 海外组裁剪完全同向（减法互证）；③ **CN 成为 yuanbao 最后维护方**，国产平台上游维护格局从"帮 CN 养"转为分化（feishu/qqbot 活跃、yuanbao/dingtalk 停滞）；④ 上游 velocity 加速到 ~1000 commits/日，季度窗口复核节奏可能需要缩短。

**Revisit**：bump 拍板会（K-38~K-44 七项 + K-61~K-70 排期）｜v0.24.0 出来后本窗口 v0.23.0→v0.23.1 段（618 PR）的 curated notes 补核对｜上游 catalog 2MiB→16MiB cap 修复（v0.23.1）不影响 CN（类别级 reject catalog）。

---

### 2026-11-14 — 上游检查节奏约定（user 拍板）

**三周一次，user 发起**：下次检查 **2026-11 月末**（user 亲自发起，不设 cron）。触发即照本次已验证的六步流程走：缺口摸底（4 路深扫）→ 拍板会 → 阶段 0 断裂面先行 cherry-pick → 主体 merge 分区解决（DU 批量化）→ **保留面测试核销** → 基线对照 verify。预计届时上游已出 v0.24.0（minor 节奏 ~3 周），连 v0.23.0→v0.23.1 段（618 PR）的 curated notes 一起核。

---

### 2026-11-12 拍板：bump 前置 K-38~K-44 全部落锤

| ID | 拍板 | what / why | when-to-delete |
|---|---|---|---|
| K-38 | **跟随上游 browser_exec-only** | 上游删旧 browser_* 全家只剩 `browser_exec` + `browser_session` 层（browser-harness CDP 引擎）。CN 复用上游 session 层（底盘文件 cdp/supervisor/vault/lightpanda 上游全保留，此前"CN 自持 session 层"估 1-2d 高估）；CN 实际工作量 = 14 个 skill 文档旧工具名替换 + model_tools 工具表收敛 + agent(18)/gateway(2) 引用清理，~0.5-1d。删细粒度工具层对 prompt cache 也是减负 | 若 CN 放弃 browser 能力或上游 browser_exec 路线撤废 |
| K-39 | **reject 上游删除 CJK FTS5** | CN 自编译 bigram 分词器 .so 是 1-2 字中文词会话搜索的根基（FTS5 默认 unicode61 不切中文）；上游"从未随包发布 .so"理由对 CN 不成立。bump 时人工保 `native/fts5_cjk/` + `hermes_state_fts.py` CJK 集成 + 2 个测试，不采纳上游 2 个 retirement 测试 | 若 CN 放弃自编译 .so 或上游重新官方分发 CJK tokenizer |
| K-40 | **CN 自维护 yuanbao** | 上游 e1f7b59ec2 整目录删去外部插件，CN 成最后维护方；12 条 left-core 修复（4755c925b1 族）手工重放进 CN bundled 保留面，进 cn-divergences 声明 | 若上游回迁 bundled yuanbao 或 CN 裁掉 yuanbao |
| K-41 | **按建议组合** | `hermes mcp serve` 本地保留（reject 搬迁，CN 无外部插件分发装不到 mcp-serve）；`hermes claw` 跟删（skills hub 已移除，减法一致）；`hermes import-agent` 本地保留 diverge。**执行修正（2026-11-12 阶段 0）**：claw 跟删范围=仅命令层（claw.py/subcommands/main 注册/test_claw），**ClawHub source（tools/skills_hub_clawhub.py）上游 v0.23.1 仍在维护且是 `hermes skills` 的 registry adapter——保留**；setup_migration 的 OpenClaw 迁移向导随上游重构在 merge 时处理 | 若 CN 建立外部插件分发或对应功能裁掉 |
| K-42 | **vendor OneBot** | 社区 OneBot 11 插件（NapCat/Lagrange/LLOneBot）vendor 进 `plugins/platforms/onebot/`，覆盖 QQ 个人号/群主自部署（CN 官方 qqbot 插件不覆盖的场景），含汉化 ~1-1.5d；保留 loopback-bind+token 强制 | 若上游官方吸收 OneBot 入 bundled 或 CN 裁 QQ 场景 |
| K-43 | **defer vault keychain** | .env 本地部署已够；"keychain 算不算 secrets 正当居所"需重述 .env 边界，不随 bump 顺手做 | bump 后按需另立项 |
| K-44 | **全量 bump 到 v0.23.1** | one-gateway（K-34）v0.22 bump 已带入，v0.23.1 bump = 同步其一年收敛修复，无"不带"选项；不 bump 只 cherry-pick 则 gateway 面 375 vs 276 文件漂移持续涨价。`session_authority.py`/`session_controls.py`/`gateway/run.py` 列入强制同步白名单 | bump 完成后本条即历史 |

**下一步**：起草 bump 执行计划（merge-plan，照 `~/projects/hermes-agent-cn-notes/merge-plan-v*/` 惯例）——阶段划分：前置（K-38 browser 收敛 + K-39 冲突点标记）→ 主体 merge（含 K-44 白名单 + contracts 22 文件 + 平台/技能搬迁）→ CN 重放（K-40 12 条 + 汉化债务 K-70 + SIGUSR2/glyph 等 CN 本地补丁回放）→ verify（0 regression + .env 保护 + tag）。

---

### 2026-11-13 — v0.23.1 bump 执行记录（阶段 0/1/2 完成，merge-plan-v7 落地）

> 执行分支 `sync/upstream-v0.23-2026-11-12`｜回滚锚点 tag `cn-pre-v0.23-bump`｜计划 `merge-plan-v7-upstream-v0.23.1.md`（notes）

**阶段 0（2026-11-12，全部先行做在 cn）**：
- 0.1 K-38 browser 收敛：**cherry-pick 上游四连**（855f03e3f7 session 层 → a99fa3d249 → 3870e5a597 → 68500d9ff9 删除）+ 8 文件悬空引用手术 + 5 文件整取 + 12 skill 文档，合回 cn（129c36e11f）。前置收敛使主体 merge 的 browser 冲突几乎归零——**验证了"上游同款 commit 先行 cherry-pick"是消化断裂面的最佳路径**。
- 0.3 K-41 claw 命令层退役（90fb5caf5b）。**范围修正**：ClawHub source 是 `hermes skills` 的 registry adapter 且上游仍维护——保留；桶 C"claw 跟删"原判过宽。
- 0.2 ours 保留清单 10 条入 merge-plan §0.2；0.4 WSL state.db 备份（162MB）。

**阶段 1 主体 merge（ca9f1186f8，2026-11-12/13）**：
- 冲突实况：1,287 文件 = **DU 1,207**（desktop/海外平台/relay 等 reject 面被上游又改，全部保持删除）+ **UU 67**（真冲突）+ AA/UD/UA 13。DU 批量化是本次 merge 能压到 ~1 天的关键。
- 关键融合：approval 上游 findings 流为骨架 + **CN session 形状指纹并入 `_approval_scope`**（形状不匹配 → scope=None → 重弹，09-26 修复语义在新流程下保持）；auxiliary_client 上游 ladder 重构 + CN S12 `_rd_*` 埋点重放；agent_init 上游 `_USAGE_STATE` 表 + CN S12 字段并入；locales 17 语言 union（4,463 键 parity，**上游 71 新键自带 zh 翻译，键级债务≈零**，zh-hant 仅 2 键英文占位）。
- pyproject：上游依赖升级（CVE 批）全收 + **剥 3.14-only marker**（K-28）+ exclude-newer 注释关闭（CN 国内镜像惯例）+ kittentts 恢复裁剪（merge 把它带回来，K 系裁剪记录在案）；**uv.lock 清华源重锁**（UV_DEFAULT_INDEX）。
- **意外坑**：① 被取消的子代理实际完成了 hermes_cli 全部冲突解决（抽查合格）——"cancelled before returning"≠没干活；② merge 的自动合并把 yuanbao 插件整目录（9 文件 4,606 行）清掉了（上游删除流对"CN 未改"文件直接生效，**不产生冲突**）——从回滚锚点恢复。**教训：DU 批量 git rm 和自动合并都会吞 CN 资产，merge 后必须对拍板保留面逐一核销。**

**阶段 2（2026-11-13）**：
- 减法第三次重落实（a4566c8502）：删海外 platform 插件 5 个 + relay/nix/bootstrap-installer/optional-mcps/desktop + catalog 回基线（706）；恢复 optional-skills/{migration,yuanbao}。
- K-40 重放修正：**"12 条 left-core 修复"逐条核对后 11 条只改迁移向导（CN 无迁移场景，不适用），1 条改 telegram adapter（已裁）**——CN bundled yuanbao 直接受益的只有 68e4c2b31a 的 adapter 段（UA 惰性化），已重放。桶 B 报告在此项上高估。
- **requires-python 收紧 3.11→3.12**（偏离记录）：上游新依赖树（numpy 2.5.4）不支持 3.11，3.11-3.14 全区间解析 unsatisfiable；上游自身靠 `environments=["3.14+"]` 掩盖此问题（锁只覆盖 3.14）。CN 运行目标 3.13/3.14（PM 栈）不受影响；3.11 本就是安装桥。when-to-delete：若 CN 重新需要 3.11 环境则需回退依赖版本。
- 版本号 → 0.23.1；CN 回放清单核对通过（SIGUSR2/K-31 安全默认值/.python-version 3.13/CN docs/shell_bypass 等 additive 全部幸存）。

**阶段 3 verify（2026-11-13 完成）**：
- **scripts/check**：8 项失败全部与 `cn-pre-v0.23-bump` 基线逐一核对——footguns 21→20、ruff 47→47、shebangs/no-tmp/agents-md/blob-size 既有，**bump 零新增 lint 债**。
- **health ratchet**：cn-pre 8,028 blocking → merge 后 **7,843（净改善 185）**——上游本轮大量还债，CN 白拿。
- **测试归因（基线对照法）**：全量 50,419 用例先跑，129 个 tools/cron 失败文件逐一在 cn-pre 基线重跑——96 既有失败 + 33 个"基线绿/merge 挂"候选，逐个定因后**全部为上游测试的 Windows 平台缺陷**（`patch.dict clear=True` 后 Windows expanduser 无 USERPROFILE；上游 CI 只跑 Linux 不暴露）或既有。**真逻辑回归 2 处已修**：`Platform.YUANBAO` 枚举成员 + `_YUANBAO_TOOLS` 定义（e1f7b59ec2 删除流对"CN 未改"文件直接生效不产生冲突——**自动合并会静默吞掉 CN 保留面，保留面必须测试核销**）。修复后 gateway 簇 8,251 passed 验证。
- **测试树清理**：约 140 个上游新增、以被裁平台为载具的测试移除（telegram/discord/slack 载具链 + relay/msgraph/image_gen/docker/conformance）；`tests/e2e/conftest.py` 恢复并把海外 adapter import 段条件化。collection 挂置收敛到 95 个 = POSIX-only（pwd/fcntl/termios，上游 Linux CI 语义）+ keyring/reddit 缺依赖（K-43 defer/海外组）——既有/环境性。
- **已知挂账**：① `_Thread` 测试隔离噪声（11 处 stub 缺 is_alive，全量顺序跑时泄漏污染 runtime_ownership——上游 stub 缺陷，单跑不复现）；② hermes_cli 簇未单独重跑（全量已覆盖）；③ 汉化债务（zh-hant 2 键 + 上游新 CLI 文案，K-70 批次）。
- **WSL 部署冒烟全绿**：hermes 启动 ✓ / sessions list ✓ / gateway（systemd linger）✓ / **中文 FTS 实测命中**（"测试"175 条、多词 73 条——K-39 reject 上游删除的决策被真机验证）。WSL 树已在 sync-v023 分支，正式同步待 push 后走 hermes-update.sh。

**收口**：cn ff 至 `78708a99d0`，tag **`v0.23.1+cn.1`**。push 照惯例由 user 批量决定。

---

### 2026-11-14 拍板：quickstart 2.0 简化——local_runtime 唯一本地兜底 + ModelScope 默认下载源（K-71）

**背景**：
- v0.23.1 bump 后 `hermes quickstart` 子命令在 `hermes_cli/main.py` 的接线被上游 main.py 覆盖丢失（与 `a08bfd8463` 上次修复同一回归模式），命令当前实际不可用；`docs/cn-divergences.md:81` 仍声称"2026-09-19 恢复接线"，与代码不符。
- 上游 local_runtime 已提供完整闭环：硬件探测 → estimator 下载前定价 → `recommended_entry`（常驻且预测 ≥20 tok/s，否则 PhysicsRefusal）→ PM 装引擎 → 下载 → supervisor 常驻。`catalog_cn.json` 12 条国产模型已并入推荐池，`recommended_entry` 对其生效。
- 现状三套本地模型体系并存：quickstart 自有探测（Ollama / LM Studio / 外部 llama.cpp / embedded ModelScope 0.5B 兜底）、local_runtime 托管、`model_manager.py` 资产层。
- user 拍板简化：有 local_runtime 就不必在链路上保留 Ollama 和 embedded 小模型；不做多源发现；只支持一个自定义模型保存路径（含 WSL / Windows 路径）；ModelScope 收敛进 local_runtime 作国内下载默认源。

**决策（4 选 1 = reimplement，CN 端编排重构）**：

| 面 | 决策 | what / why | when-to-delete |
|---|---|---|---|
| 本地模型兜底 | **local_runtime 唯一** | quickstart 本地档只留 local_runtime 托管；`_detect_ollama()` / `_detect_local_server()` / `_prompt_install_local_model()` 从编排路径移除。理由：上游闭环更准（硬件预算 + 下载前定价 + 推荐），CN 第二套安装栈是技术债 | 若上游撤废 local_runtime |
| 其他本地服务 | **自定义模型面** | 需接 Ollama / LM Studio / vLLM 等 → 走现有 Phase E `_prompt_add_custom_backend()` 手工加 OpenAI 兼容后端；quickstart 不做原生探测 | 若用户群强烈要求自动探测（复评） |
| 模型发现 | **单路径扫描** | 不探测多源；只扫一个"模型保存路径"，`bootstrap.staged_models()` 纯目录 `glob("*.gguf")`（分片须全部在盘才收录，`assets/` 天然排除）。路径可指定 `/mnt/d/...`、`D:\...`、`\\wsl$\...` | 若需多磁盘 / 多路径（改为列表） |
| models_dir | **新增配置键** | `bootstrap.models_dir()` 当前硬编码 `get_default_hermes_root()/"models"`，config 面（`config_defaults.py` local_runtime 段）无对应键。新增 `local_runtime.models_dir`（空 = 默认），quickstart 交互询问；supervisor `--models-dir` 随之 | 若上游提供等价配置键（改用上游） |
| ModelScope | **默认下载源** | CN 默认 `modelscope`、HF fallback（`local_runtime.download_source`）。下载层抽接口：`_download_plan()` 产出源无关 plan（repo/path/revision/size），SDK `snapshot_download`（`model_manager.py:267` 生产已验证）为主路径，CLI `modelscope download --model ... --local_dir ...` 为等价运维路径。`catalog*.json` 条目加可选 `modelscope_repo`（缺省回落 `repo`）。注意当前 `_hf_url()` 硬编码 HF 域名、catalog `repo` 全是 HF id | 若上游 local_runtime 原生支持多源 |
| quickstart 接线 | **立即修复（P0）** | `main.py` 注册 `build_quickstart_parser` + `build_local_models_parser`（两者当前均未在 main.py 注册）；同步修正 `docs/cn-divergences.md:81` | 永久（命令存在即需接线） |

**编排链路（简化后）**：

- 扫描源：云端 API key × 9 → AIMC → local_runtime（自定义路径 `staged_models()`）→ 自定义模型（Phase E）
- 主力优先级：AIMC → 云 provider[0] → local_runtime 托管 → 自定义模型
- fallback 链：云端(非主力) → local_runtime 托管 → 自定义模型
- 资源全无：引导三条路（配 API key / local_runtime `recommended_entry` 推荐下载 / 加自定义模型），**不再自动装 embedded 0.5B**

**体系 B 退役（P3b 拍板 2026-11-14）**：`hermes local-models` **整体退役**，不再"保留识别"。LLM 三条（qwen-coder-1.5b / qwen-0.5b / minicpm5-1b）迁入 local_runtime catalog（GGUF + ModelScope id 可直接映射；qwen-0.5b 可退役——推荐池已有更优选择）；语音三条由 pm extras 承接（whisper-small → `voice` extra、edge-tts → `edge-tts` extra），**moss-tts-nano 零消费者直接删**（全仓库仅匹配无关色板/邮箱）。`_has_embedded_models()` / `embedded.py` / `model_manager.py` 随命令一并移除。`smart_model_download.py`（CAND-066 骨架，未接线）不参与本 k，ModelScope 通道直接走生产验证过的 `snapshot_download`。

**分期**：
- **P0 断裂修复（~30min）**：main.py 接线 + cn-divergences 修正
- **P1 models_dir 配置化 + 单路径扫描（~3h）**：`models_dir()` 读配置 + quickstart 询问路径 + 扫出已有 GGUF 入编排
- **P2 ModelScope 下载通道（~1d）**：plan 源无关抽象 + `download_source` 配置 + `modelscope_repo` 字段 + HF fallback
- **P3 编排与体系收敛（~1-2d，2026-11-14 拍板拆解）**：
  - **P3a quickstart 编排简化（~2h）**：移除 Ollama / 外部 server / embedded 探测与写入，其他本地服务改走自定义模型面
  - **P3b local-models 整体退役（~4h）**：删 `subcommands/local_models.py` + `model_manager.py` + `embedded.py`；LLM 三条迁 local_runtime catalog；语音三条归 pm extras；moss-tts-nano 删除
  - **P3c SmartRouter Tier 3 改指 local_runtime（~2h）**：`agent/zhineng_luyou.py` 的 embedded 兜底（4 处）改为 `llamacpp` provider（local_runtime 托管），保留"本地兜底"语义、删 `EmbeddedProvider` 依赖
  - **P3d AIMC 门检恢复（~30min）**：从 `c24dc42648` 恢复 `_initialize_aimc_client_or_fail`（含 dict 形态 `model.default` 修复 + 模块级 fail-fast 调用），清 3 个既有基线失败

**验证**：P0 后 `hermes quickstart --help` / `hermes local-models --help` 可用；P1 后指定 Windows 或 WSL 路径下已有 GGUF 能被扫出并作主力/fallback；P2 后 HF 不可达时仍能从 ModelScope 下载 catalog_cn 条目；每阶段 `scripts/run_tests.sh` 零新增失败。

**Revisit**：P2 完成后复核 ModelScope 上 catalog_cn 12 条 repo 的同名可用率（缺者补 `modelscope_repo`）｜若用户群要求自动探测 Ollama 则复评"自定义模型面"｜jev decision onboarding（当前 `model_routing.decision` 手编 YAML）另立项，不在本 k 范围｜下次上游检查（2026-11 月末）复核上游是否已给 `models_dir` / 多源下载等价能力。

**P0 执行记录（2026-11-14）**：
- `hermes_cli/main.py` 三处恢复：import 区加两个 builder；`cmd_quickstart = _forward_command(...)`（`forward_return=True`，因 `cmd_quickstart` 返回 0/1）；`_build_cli_parser` 中紧接 `build_setup_parser` 注册两个命令。`docs/cn-divergences.md:81` 同步改为"2026-11-14 重新接线"，并修正 local-models 注册历史（`10fa47f0ab` 曾注册，bump 丢失；非"从未注册"）。
- 验证：`hermes quickstart --help` / `hermes local-models --help` / `hermes --help`（两命令均出现）通过；`tests/hermes_cli/test_local_models.py` 9/9 pass；quickstart 测试集 26 passed + 3 failed。
- **3 个失败属既有基线，非本次引入**：`test_quickstart_aimc.py` 的 `_initialize_aimc_client_or_fail`（CAND-085 启动门检）实现在 **v0.22 bump 的 main.py 重构中丢失**——bump 前锚点 `cn-pre-v0.23-bump` 的 main.py 同样无此函数而测试一直引用。**P3d 已于同日完成**：从 `c24dc42648` 恢复该函数（含 dict 形态 `model.default` 修复 + 模块级 fail-fast 调用，`asyncio` 改函数内惰性 import），`test_quickstart_aimc.py` **29/29 pass**，相关 5 文件 **64/64 pass**，`hermes --help` 冒烟正常（无 aimc 配置时静默跳过）。

**P1 执行记录（2026-11-14）**：
- `bootstrap.models_dir()` 读可选键 `local_runtime.models_dir`（**未在 `config_defaults.py` 声明**：该文件 2919 行已超 2000 行 ratchet 只降不升，且 `load_config` 对未知子键无 schema 校验；quickstart 写入时自动创建该键），`HERMES_MODELS_DIR` 作无配置场景兜底、配置键优先；相对路径回落默认。
- quickstart Step 1 新增单路径扫描（`staged_models()` 裸 glob + `model_id_from_stem`）、显示与路径询问；写路径后提示"重启生效"（supervisor 的 `--models-dir` 是 spawn 时快照）。
- quickstart.py 本身超 2000 行 ratchet（2332 vs base 2388 已净减），新逻辑 + embedded/Ollama 配置函数拆入新 sibling `quickstart_local_runtime.py`，facade 只保留 import 与调用。
- 验证：新增 `tests/hermes_cli/test_quickstart_models_dir.py` **7/7 pass**；quickstart 全套 **52/52**；local_runtime 相关 10 文件与基线完全一致（197 passed / 15 既有失败 / 5 skipped）；`python -m scripts.code_health --base HEAD` 改动文件 **0 findings**。

**P3a 执行记录（2026-11-14，随 P1 收口）**：
- quickstart 本地档只剩 local_runtime：移除 Ollama / LM Studio / vLLM / LocalAI / FastLLM / embedded 的探测、显示、主力选择与配置写入；Phase E 自定义后端入口移除，其他本地服务统一走 `hermes model` 的自定义 provider。
- 主力优先级：AIMC → 云 provider[0] → local_runtime（`provider=llamacpp` 裸别名，写 `local_runtime.enabled=true`，不写 base_url）。
- fallback 链只保留云端 / AIMC 非主力；`_generate_routing_rules` 删掉 coding / short_chat / Ollama-vision 分支，只留 vision（云）/ reasoning / default。
- `quickstart_local_runtime.py` sibling 收敛为：模型目录扫描、路径配置、资源计数、local_runtime 主力配置。
- facade 净减 572 行（2388 → 1909，已低于 2000 上限）；测试净减 385 行。
- 验证：quickstart + aimc + local_models 6 文件 **68/68**；local_runtime 10 文件与基线一致（197 / 15 / 5）；health 改动文件 **0 findings**；CLI help 文案同步。
- **挂账**：quickstart.py 内仍留约 600 行 Ollama / 外部 server 探测死函数（`_detect_ollama`、`_LOCAL_SERVER_CONFIGS`、`_classify_local_model`、`_detect_local_server`、`_prompt_add_custom_backend` 等）与 `_parse_default_gateway` 测试（A1）——行为已不再调用，属纯死代码清扫项，下次清理时连同测试一并删除。

**P2 执行记录（2026-11-14）**：
- **ModelScope 下载通道**：新增 `local_runtime.download_source`（**modelscope 默认** | `huggingface` | `auto`，未写进 config_defaults——同 models_dir，文件超 ratchet 只降不升；非法值回落 modelscope）。`_ms_url()` 生成与 HF 同构的 ModelScope resolve URL（`https://www.modelscope.cn/models/{repo}/resolve/{rev}/{path}`，**实测 200 + Range 支持**），复用 pm.downloader 的断点续传/并行/进度，不引入 SDK。
- **catalog**：`CatalogEntry` 加 `modelscope_repo`/`modelscope_revision`（缺省回落 HF repo / master），经 `_SCALAR_FIELDS` 从 JSON 解析；新增字段放 dataclass 末尾（默认区）。
- **源无关 plan**：`_download_plan`/`_missing_drafts` 产出 `((primary, fallbacks), dest, size)`；`_asset_urls()` 按 source 生成——`auto` = ms(master→main) 失败后落 HF，`modelscope` = 仅 master→main。`_download_job` 兼容 str 与 pair 两种行格式（手写 plan/测试不变）。browsed 下载（HF 浏览）保持 HF。
- **pm/downloader.py 偏离（记录）**：放开 `run()` 开头的"fallbacks 需 pinned sha256"校验（模型 sha256="" 是本 catalog 政策）——逐 URL 的 https 检查仍是实际闸门；pinned 包的 http-mirror 防篡改语义不变（测试 53/53 无回归）。**when-to-delete**：若上游解除该限制或 CN 放弃双源。
- 验证：新增 `test_local_download_source.py` **16/16**；pm 下载器 5 文件 **53/53**；local 下载链路 4 文件 47 passed（仅 2 个既有 calibrated 基线失败）；health 改动文件 **0 findings**。
- **挂账关闭（2026-11-14）**：catalog_cn 全 12 条国产条目的 ModelScope 可用性已逐一 HEAD 验证——**全部 200（master/main 双分支），repo id 与 HF 同名一致**，无需回填 `modelscope_repo`/`modelscope_revision`（默认回落 + auto 的 master→main→HF 链全覆盖）；`minicpm4-0.5b` 另已实下 306MB GGUF 校验通过。**K-71 全部挂账清零。**

**P3b+P3c 执行记录（2026-11-14）**：
- **P3b 体系 B 退役**：删 `subcommands/local_models.py`、`model_manager.py`、`embedded.py` + `test_local_models.py`——本地 LLM 统一由 local_runtime 托管 + ModelScope 下载（P2）承接，语音由 pm extras 承接，moss-tts-nano 无消费者直接消失；入口模块移除 local-models 子命令注册（`hermes --help` 不再列出）。
- **quickstart 死代码清除（P3a 挂账关闭）**：清 20 个 Ollama / LM Studio / vLLM / embedded 探测链函数 + `agent.model_detection` 共享 import + 两段过时注释，主命令 1909 → **1269 行**；`_parse_default_gateway` 及其测试（A1）随删。
- **P3c SmartRouter Tier 3 改指 local_runtime**：`check_embedded`/`_select_embedded_model` 从 embedded 资产层改查 `bootstrap.staged_model_ids()`，输出 provider 归一 `llamacpp`；`ModelTier.EMBEDDED` 枚举与 `force_tier`/`embedded-only` 模式保留兼容；status/reason/head 文案同步；删未使用的 `EMBEDDED_MODEL_ORDER`。
- 验证：quickstart + SmartRouter + 下载链路 **8 文件 101/101**；`code_health --base HEAD` 改动文件 **0 findings**；全仓库无体系 B 残留 import。

---

### 2026-11-29 — cut-correction：A2A 平台插件连带误裁修正（K-72）

**定性（cut-correction，非新功能）**：9ad817e7a6（2026-10-21 "v0.22 bump 后重新落实减法"）把 `plugins/platforms/a2a/` 整目录 `git rm -r`——与 discord/telegram 等 22 个海外载具同一批，但 a2a 是 **agent-to-agent 本地 JSON-RPC 协议**（HTTP，纯 stdlib，`requires_env: []`，零海外 SaaS 依赖、零写死外部端点），**非消息载具**，不在"只留 CN 六个载具"规则对象内。删除是 v0.22 bump merge 取上游侧导致目录级裁剪失效、重跑减法整目录操作时的**连带误裁**，不是对 a2a 的独立决策。

**恢复依据（减法 4 元原则逐条核对，无冲突）**：
- 用户群：a2a 服务本用户 hermes-tray peer DM / Bot Chat（tray peer-bridge.ts 的 A2A v1.0 client 对照本插件 tools.py 1:1 写成）与跨 profile 私聊，非海外用户群
- 基础设施：本地 HTTP，入站默认绑 `127.0.0.1`（无 token 强制 localhost），物理可达
- 可维护性：连带裁掉留下破碎缝（agent/peer.py 3 条 "A2A plugin 不在 CN 分支" fail-fast 路径 + register silent-skip + session_a2a ImportError 兜底），恢复已验代码反而降维护负担
- 收敛边界：a2a 非消息载具，恢复不扩载具边界；0 改 upstream 面、0 新依赖

**实施**：13 文件（8 插件 + 5 测试，含任务描述未列的被删测试 `test_a2a_plugin.py` / `test_a2a_phase23.py` / `test_a2a_rejected_resend.py` / `test_a2a_tools_gate.py`）从 9ad817e7a6^（与 a2a 最后修复 9b681c38c3 逐字节一致）`git checkout` 原样取回，0 新写。验证：a2a 5 测试文件 + test_peer.py + session_a2a 关联 8 文件 + 护栏共 **186 测试全绿**（仅 2 ERROR 为既有 `hosted_owner` fixture 破损，stash 前后一致与恢复无关）；全量测试树 collection 无新增归零破缺（见执行记录）。恢复后 `agent/peer.py` 的 `register_peer_tools` import 探测走插件在 path 分支（5 工具可注册、3 条 lazy-import 路径复活）；`gateway/session_a2a.py` 存活面（forward_to_owner 签名 / a2a_identity 4 元组）与插件完全对齐，ImportError 兜底 dormant。

**恢复 commit**：`1a8059f444`（恢复）+ `cb698c408d`（文档）+ `86c254eab0`（health ratchet 豁免——恢复时代码作为新增单元触发全审，21 处 BLE001/S110/HX002/HX013 按仓库钦定 `# health: allow <RULE> -- <why>` 通道逐处带因豁免，0 逻辑改动）（待填写；push 由 user 批量决定，不打 tag）

**when-to-delete / 防再裁**：a2a 保持 CN 豁免格（cn-divergences.md 平台清单段豁免注记）；护栏 `tests/plugins/test_a2a_cn_guardrail.py` 断言目录存在——下次 bump 再丢 → 测试红 → 显式决策恢复或正式裁掉，不许静默丢失。

**挂账（留档非本任务范围）**：`agent/peer.py::register_peer_tools` 生产侧无调用方（引入 commit 70c887c38c 自述 "0 现有代码引用 (除 self + test)"，协议层先行接线后置）——恢复使 5 工具"可注册、调用路径复活"，但**不自动进模型工具表**；是否接线进工具注册链是独立决策，待 A2A 消费场景（tray peer 真联通）确认时再做。

---

### 2026-11-30 — 11 月末上游检查（缺口摸底，v0.23.1→v0.23.5/main）

> 节奏约定（K-11-14 拍板）三周一次，本次为约定的 2026-11 月末检查。上游 **v0.24.0 未出**；curated notes 承诺随 v0.24.0 发（本窗口只有 patch release 的 "undocumented highlights"）。

**上游状态**：v0.23.2（11-16）/ v0.23.3（11-19）/ v0.23.4（11-23）/ v0.23.5（11-27）四个 patch release；main tip 距 v0.23.5 又 614 commits（canary 为主）。含安全修复 CVE-2026-130164（docker/ssh backend screen env allowlist，v0.23.2）。

**量化**：v0.23.1→upstream/main 非 merge **12,573** commits（→v0.23.5 为 11,959）；10,637 文件 churn（+681k/−204k）；CN 已裁面的 upstream churn 仅 **256 文件**；CN 侧自 bump 后 30 commit / 1,894 文件（主要=减法第三次 −143k / K-71 / K-70 / 托盘 / A2A）；两边交集（**真实冲突面 457**）= plugin-catalog 272 / desktop 61 / tests 53 / telegram(已裁) 18 / locales 17 / **core 仅 ~30**（hermes_cli 12、gateway 7、agent 3、tools 2、persistence 等）。

**四路深扫结论**：
1. **结构断裂面（最大事件）**：① `persistence/` 存储层拆分（v0.23.3 起 ~121 commits，破坏性收口 `be3d6affc8` "remove the old session store"）——CN 66 个根级 `hermes_state_*.py` 整体位移到 `persistence/sqlite/_state/`，根级只剩 3 个 shim（`hermes_state.py` 标注 v0.27.0 移除）；CN 历史存储补丁需在接口层重放。② 模块移动 shim 批（`hermes_agent/compat/moves.py` MOVES dict）。③ plugin API 新增面（fork_session/redact_text/register_idle_task/turn origin/session_source/cron scheduling/gateway silence/OAuth redirect pin），发布面 `hermes_cli/data/plugin_api.json` 可 diff。④ CLI 增 `hermes fallback check` / `update --force` / `plugins config` / `gateway migrate --backends` / `dashboard password`（dashboard_auth 族）；退役 `qwen auth`、slash `/sessions→/resume`、`/heartbeat→/loop`。⑤ pyproject：base 新增 `aiohttp==3.14.5`+`qrcode==7.4.2`（3.14 marker，给 weixin/qqbot 默认插件）、`pywinpty>=3.1.2`、删 extras wecom/dingtalk/google-meet（CN 需手动续命）。
2. **CN 裁面与共享面（重大）**：① 上游 11-24~26 **把 CN 五平台（feishu/qqbot/weixin/wecom/dingtalk）整目录移出 core 到 Hermes Labs 插件**，并**删除 `gateway/config.py` 的 DINGTALK/FEISHU/WECOM/WECOM_CALLBACK/WEIXIN/QQBOT 枚举成员**——与 a2a 连带误裁同机制，merge 默认执行上游删除，**CN 主载具必须显式保护面**（K-40 yuanbao 先例）。② `gateway/platforms/` 179 commits 全追加式零删函数，但 base.py 回复锚点/自动 TTS/端口绑定改读 `platform_registry` **traits**（thread_reply_anchor/opus_voice/binds_port_fn/listen_port）——CN 插件注册不传 traits 会静默失效。③ `_shared.py` 新增 webhook **replay 窗口**（secrets_match/timestamp_fresh，bc7ff51ace 为 WeCom/Feishu 写）+ YAML env bridge 事务 + DeliveryOutcome；webhook.py 旧 V1 HMAC 默认拒绝、timing-safe、每路由签名 pin。④ `register_platform` 签名逐字未变；plugin.yaml 仅加 `optional_env`；catalog 条目加 `default: ">=X"`。⑤ CN 13 个保留 provider **0 commits**（上游只碰 gemini/solstice/google/nous）；a2a 上游保留并维护（20 commits，Agent Card 签名校验 `20b7a62844`/`de7ff40ee5`——与 CN K-72 恢复面同向）。
3. **core 修复面**（fix/perf/hotfix 3,066 条筛后）：prompt-cache/压缩 **~30 条整体"冲突需重放"**（CN `agent/prompt_caching.py` + `turn_context_compaction.py` 相对上游已漂移 +256 行——CN 自有压缩管线实锤；含 11-18 "先落盘归档再 prune" 架构串联 `ebbaa5288e`→…→`6f4aa5e1f5`、11-26 tier 快照族 `6a73bd9390`、idle 测距 `5b1e7de42c`、keep-alive 竞态族 `112ec9176b` 等）；工具面用户可见（`5acb2859ae` read_file 负 offset tail+目录列举、search_files 诚实化族 `6079024d6b` 等）；session/审批必跟（`49a2af2742` fork 工具授权绑 live 插件 load+profile、`17ce5d9af2` detached fork 审批先拒、profile 改名/移动/删除系列）；gateway 交付（`899dd45829`+`4f15cf431e` 剥 TOOLCALL 标记/final 不重发）；provider 路由（`319938fa5a` overrides 改路由清 primary 失败——CN smartrouter 叠加点）；state.db（`b32b91631e`+`dd1034d7c1` 锁住的 db 不回滚、`aee57c0538` lineage 免 temp b-tree）。
4. **新功能/供给侧**：A 档（立即想要）= prompt-cache 生命周期控制器（`16099a4dbb` `100dd2b3ff` `8ef538374a` + clock `4a89bc6c02` + cache_ttl auto）、压缩归档 tool results + proactive prune 默认开（`ae77ded2f9` `31c8fe2040` + 11-18 防线族）、durable subagents（`f21b52fc68` `51c4e54ff4`）、`hermes fallback check`（`10533b43c8`）、OSC 7577（`2053d341e2`）、`update --force`（`e038cce570`）、`skills.index_desc_limit`（`1bcad483e1`）；B 档 = cron per-job、`plugins config`、`gateway migrate`、gateway client identity（`dcc20cede9`）、dashboard password 无 TTY、deeprelay-provider（`9d1a5ae369`，海外聚合器）；C 档 = dashboard moving / teammates strip / AppImage / 海外模型条目。**窗口内无新增国产直连 provider**；qwen OAuth 有 5 连修。

**定性**：这批 patch release **实质是结构级 bump**（persistence 拆分 + left-core 平台外移 + Platform 枚举删除 + prompt-cache 契约化），不是小补丁。K-44 政策（全量 bump 优先于 cherry-pick，漂移成本持续涨价）成立。

**建议（待拍板）**：
- **bump 目标 v0.23.5**（stable tag；main 领先 614 为 canary，不跟）；等 v0.24.0 只会再加 ~6k commit 漂移，不减少结构工作量。
- 阶段 0（先行，照 v0.23.1 bump 验证过的"断裂面先行"路径）：① **保护面提名单 + 测试核销**——weixin/wecom/feishu/dingtalk/qqbot 五目录（merge 必删）+ Platform 枚举补回 + platform_registry traits 适配 + pyproject extras 续命；② persistence 装配与 CN 存储补丁接口层重放清单（S12/压缩/审批/`f7ed1995c7` prompt-cache clock）；③ prompt-cache/压缩 ~30 条重放清单（按 CN 管线语义逐条）。
- 主体 merge 分区：catalog/桌面/tests/locales 平台化处理（DU 批量化），core ~30 文件逐个。
- 重裁：256 文件（telegram 196 为主）+ upstream 新增 foreign catalog 条目按条目裁。

### 2026-11-30 拍板（承接 11-30 检查）— bump v0.23.5 + 五平台保 CN 版（K-73 / K-74）

| ID | 拍板 | what / why | when-to-delete |
|---|---|---|---|
| K-73 | **bump 全量到 v0.23.5** | 结构级 patch 系列（persistence 拆分/left-core/枚举删除/prompt-cache 契约化）不等 v0.24.0（只加 ~6k commit 漂移、不省结构工作量）；K-44 "全量 bump 优先"延续。执行计划见下 | bump 完成后本条即历史 |
| K-74 | **五平台保 CN 版 + cherry-pick 上游删除前改进** | left-core 移出的 feishu/qqbot/weixin/wecom/dingtalk：保 CN 自有实现（已验证+汉化），把上游删除前对 `plugins/platforms/<五平台>/` 的改进手工 cherry-pick 进 CN 版（webhook replay 窗口 `bc7ff51ace`、feishu 30 commits 中的相关 fix，逐个核对）；merge 前把五目录列入保护面清单 + 测试核销（a2a 教训） | 若上游 Hermes Labs 插件成 CN 需要的官方面再议 |

**阶段 0（bump 执行首步，先行做在 cn 分支；照 v0.23.1 bump 验证的"断裂面先行"路径）**：
1. **保护面清单 + 测试核销夹具**：plugins/platforms/{weixin,wecom,feishu,dingtalk,qqbot} 目录存在测试（仿 `test_a2a_cn_guardrail.py`）+ `Platform` 枚举 6 成员（DINGTALK/FEISHU/WECOM/WECOM_CALLBACK/WEIXIN/QQBOT）存在测试 + 五平台注册 traits（thread_reply_anchor/opus_voice/binds_port_fn/listen_port）+ pyproject wecom/dingtalk extras 续命
2. **persistence 装配预案**：CN 66 个根级 hermes_state*.py 位移映射表 + CN 存储补丁（S12 usage/压缩管线/审批粒度/`f7ed1995c7` prompt-cache clock）接口层重放清单
3. **缓存/压缩重放清单**：~30 条（11-18 归档-prune 架构族 + 11-26 tier/idle/keep-alive 竞态族 + `6a73bd9390`/`5b1e7de42c` 等，逐条按 CN 管线语义 cherry-pick，保 CN UNVERIFIED 标记与本地兜底）
4. **主体 merge 分区**：catalog/desktop/tests/locales 平台化（DU 批量化）；core ~30 文件逐个；重裁 256 文件（telegram 196 为主）+ catalog 新条目裁减
5. **共享面适配**：traits 注册、webhook replay 窗口（`secrets_match`/`timestamp_fresh`）、SendResult.link_fallback、plugin_api.json 新增面核对（fork_session 等为增量能力，CN 平台按需启用）

### 2026-12-01 阶段 2 落地 — 重裁（减法第四次）执行结果

> 执行分支 `sync/upstream-v0.23.5-2026-11-30`｜merge commit `d0bbf458b3`｜裁剪 commit 见本节后

**merge 静默带回的实测面**（对照 merge base `3b42157858`）：CN 删除的目录里上游**新增**的文件会被 merge 静默加回（存量文件的删除胜出，新增文件无冲突）。telegram/discord/slack/matrix 四目录 base 有 39/20/12/10 个文件，merge 后残留 21/5/4/2 = 32 个，全部是上游窗口内新增——这正是"自动合并静默吞保留面"的反向形态。

| ID | 裁面 | what / why | when-to-delete |
|---|---|---|---|
| K-75 | 海外 platform 插件目录 `plugins/platforms/{telegram,discord,slack,matrix}` 全裁（32 文件） | CN 用户群无这些平台（减法第四次）；上游把 telegram/discord/slack/matrix 从 core 移成插件后，CN 保留 core 期遗留（Platform 枚举成员、pyproject extras、e2e driver）但不装插件 | 若 CN 用户群出现 telegram/Discord/Slack 需求 |
| K-76 | plugin-catalog 回基线：裁掉上游新条目 1,321 个，剩 697 | 沿用减法第三次"catalog 回基线（706）"规则——冻结已审基线，不整体吸收上游新增条目；上游下架的 8 条（kiwi→kiwi-shopping、gemini-live-bridge→livetalk 等改名或 delist）沿用其删除 | 若 CN 改为逐条审核上游新增条目 |
| K-77 | `scripts/ci/catalog_core_imports/` index 按 CN catalog 剪裁（2,514→694 行） | index 是上游全 catalog 的 CI 数据，CN 只保留自己 697 条对应的行；`catalog_core_imports.py check` 机制保留（只告警不失败） | 同 K-76 |
| K-78 | `.github/workflows/` 回裁 `canary-e2e.yml` / `catalog-core-imports.yml` / `catalog-dead-repos.yml` | CN 减法第三次已裁过的上游生态监控与发布通道 workflow，merge 带回；裁后 workflow 集合与 CN 基线完全一致（42 个） | 若 CN 恢复 daily catalog 刷新 |
| K-79 | 依赖被裁平台的 72 个上游新增测试全裁（44 平台专属 + 28 共享行为） | 平台专属测试随平台走；28 个"共享行为"测试在 CN 里因平台不存在**也只会 skip**（`importorskip`），保留=零测试价值 + 每次 bump 的冲突面 | 若 CN 重新引入任一海外平台 |

**保护面核销（阶段 0.1 / K-74）**：五平台目录完整（feishu 12→15 含上游新文件、qqbot 12、weixin 4、wecom 9、dingtalk 5）；traits 声明在位（feishu `thread_reply_anchor`/`opus_voice`/`binds_port_fn`、wecom `listen_port`）；护栏测试 `tests/plugins/test_platform_cn_guardrail.py` + `test_a2a_cn_guardrail.py` 全绿（7 tests）；`Platform` 枚举 6 成员在位；serve handler ledger 重生成后 CN 已删的 `/api/messaging/relay` 未回流（649 行，relay test 绿）。

**0.3 清单前提勘误（2026-12-01 merge 后核销时发现）**：`prompt-cache-replay-list-v0.23.5.md` 所列 `agent/context_compressor.py` "CN 独有 8 函数（user-originated-turn 族）"实为 **v0.23.1 merge base 的上游符号**——cn @ 05e1b8c169 该文件与 base 逐字相同（CN 侧 0 改动），上游在窗口内自行重构（`91005c01ee` 删 warm-prefix summary 路由等，5725→5208 行），符号搬迁至 `session_rules/turns.py`（user_originated_turn_view，消费方 turn_context/turn_iteration_prep 已改从新处 import）与 compaction_display/native_compaction 等。**R 类 3 条（#4/#10/#17）实为 M 类**，merge 取上游正确，无需重放； CN 压缩管线的主载具修正为：CN 真正的自有面在压缩**调度与触发**层（context_compressor 调用点 + UNVERIFIED 标记），不在该文件的函数集。

**阶段 3 verify 记录（2026-12-02，全量套件 EXIT=0 + triage）**：
- **全量套件 exit 0**；runner 级"no tests ran"仅 1 文件（见 K-80）；其余全绿或既有基线噪声（relay 2 / scripts/check 8 / test_auth_commands 假凭据告警）。
- **S12 链核销完好**：盖章点（api_server 3629 / run_turn_runner 1152）与新存储层（`_chat_usage_payload` 619）全在；测试桩 `_ensure_session_db`→`_ensure_store`（persistence 拆分改名）已跟，3/3 绿。
- **"_Thread 测试隔离噪声"挂账关闭**：v0.23.1 时代该文件 23 个失败与本次修复前完全同数——根因是测试桩（`_ImmediateThread`/`_FakeThread`）只覆盖 start()：缺 args 转发（stdlib Popen reader 线程经被污染的全局 threading 带参调用 → TypeError）、缺 join/is_alive（生产 join 桩线程 → RuntimeError）。桩改为继承真 Thread + inline 执行 + join no-op（`a4f85683c5`），606→625 绿；余 4 个 ssh/profile cwd 失败为 posix 路径 Windows 语义（`ntpath.isabs("/home/…")=False`，测试与 resolver 自 v0.23.1 逐字节未变，非本批回归）。
- **0.3 清单勘误**：见上节——R 类 3 条实为 M 类，无重放需求。

| ID | 裁面 | what / why | when-to-delete |
|---|---|---|---|
| K-80 | `tests/tools/test_code_execution_rpc.py` 裁掉 | 上游窗口新增；4 测试中 2 个 UDS 用例 `skipIf(win32)`，2 个 file-RPC 用例在 Windows 死锁（首测 300s 超时）——CN 的 Windows/WSL 环境零价值且每轮套件吃 300s；Linux 侧上游自行覆盖 | 若 CN 在 Linux 原生跑套件或上游修好 Windows 路径 |

**collection 归零破缺核销（2026-12-02，全树 --collect-only 两轮）**：首轮 15 处截断视图 + 复检补 2 处。处理：① google/gemini/solstice provider 测试 21 个裁掉——生产码 `plugins/model_providers/google` 是 CN 裁面（0 文件），merge 带回了测试；② telegram 平台残留测试 2 个裁掉（`test_batch_routing_property`/`test_text_then_media_one_turn`，间接 import 平台测试模块）。**v0.23.1 既有破缺 7 处已于收尾批次清零（见下）**：4 个 `tests/scripts/test_*`、`test_reddit_reading_skill`、`test_api_key_providers`/`test_external_process_auth_status`、`test_adapter_guard_cache_race`。

**collection 长尾收敛（2026-12-02 续）**：全树扫描暴露的系统性根因——tests/ 的 delete/modify 批量保删除把一批**活的 gateway 行为测试枢纽**删了，而 merge 带回的新测试仍 import 它们（每轮扫描暴露不同子集，此前看到的"15 处/17 处"都是 head 截断视图）。处理：恢复 12 个非平台枢纽（messaging_slash_command_fifo / multiplex_adapter_registry / plugin_injected_turn / platform_reconnect / wake_during_restart_drain_authority / handoff_thread_session_key / messaging_stop_owner_turn / approval_requester_binding_shared_turns / run_progress_topics / authority_lane_moves_on / local_session_orphan_end / native_fifo_context_exhaustion——CN 保留面的测试基建）；裁面下游清理（telegram/discord 枢纽 import 方 10 个、链式依赖枢纽 3 个、relay/email 测试 2 个、person_controls desktop steering 1 个）；POSIX 限定（fcntl/pwd 模块级 skip）+ keyring 3 测试 importorskip（keychain extra 环境才可跑）。

**收尾批次（2026-12-02，挂账清零）**：
1. **collection 噪声 7 处清零**：恢复上游 `tests/gateway/conftest.py`（cache_race 依赖的 guard-cache 基建）与 `tests/ci/{test_desktop_release_tag_admission,desktop_release_roles}.py`（依赖的 `scripts/releases/desktop_targets.py` CN 基线就有，tests/scripts 四测试的 import 链接通）；api_key_providers/external_process_auth_status 取上游版（CN 旧版 import 的 `hermes_cli.copilot_auth` 在基线与上游都不存在），CN 已裁 deepinfra 故其 profile 断言类删除；恢复 kilocode 插件目录（CN auth 行 `KILOCODE_API_KEY` 保留的配套面，pricing/别名链接通）；裁 google 插件残留（merge 静默带回）+ reddit 测试（skill 目录裁面）；zh-CN 主机 git/bash 的 GBK 输出破坏 utf-8 reader 线程 → desktop 链 3 测试 win32 skip + 相关 spawn env 固定 LC_ALL=C。
2. **汉化**：22 个新键入 17 语言（`gateway.setup.*` 新段 16 + `gateway.update.restart_left_*` 3 + `gateway.admin.stopped_hint` 1 + `sessions.repair_needs_file_store` 1），覆盖 merge 新增的用户可见英文（gateway_setup_service 整族 / drain_report 保温提示 / 旧 unit 停止提示 / repair 无文件存储提示）；4 文件 t() 化。顺带修复 i18n 契约：zh/zh-hant 双写转义、fr/hu 的 `text_choice_last`/`skills.*` 占位符结构对齐 en（上游拆键后 fr/hu 未跟）、fr/hu 键集补齐（上游新增键以英文占位）。
3. **本机环境噪声记录（非仓库问题）**：`display.language: zh` 的用户配置使上游 `test_i18n_layers` 的 en 断言在本机失败（`load_config_readonly` 读 launch profile），CI 干净环境通过。
4. **scripts/check 基线对照（2026-12-02）**：22 项中 11 项失败——**CN 基线（bump 前）scripts/check 本就是红的**（memory 预置 8 项；ruff 实测基线 723 违规）。本批净改善：ruff 723→32（-691，机械项 `ruff --fix` 自动修），health 7,843→7,840。**余项挂账为"CI 基线专项"**（非 bump 范围）：ruff 余 32（CN 自有代码存量，分布 14 文件）、footguns 19、agents-md 超字（上游 AGENTS.md 变长需拆分）、blob-size 16 png、config-readers（上游 config.py 直读需走 config_backend）、no-tmp/line-endings/shebangs/shims 零星。

---

**CI 基线专项核销（2026-12-02，K-81）**：上节挂账的 scripts/check 余项全部清零，`python scripts/check` 22 项全绿（exit 0）。

1. **ruff 32 → 0**（15 文件）：机械项（unused/unpacked 变量加 `_` 前缀或删除、`subprocess.run` 补 `check=False`、`int(round(x))` 去 `int`、`%` 格式串改 f-string、`title: str = None` 改 `str | None`）+ 2 处判断项——`agent/zhineng_luyou.py` 废弃枚举成员 `OLLAMA = "local"` 改别名 `OLLAMA = LOCAL`（消 duplicate-value 且保留 `ModelTier.OLLAMA` 兼容面，全仓无成员访问点）；`hermes_cli/main.py` 的 `_fmt_unix as _fmt_unix` 刻意 re-export 补 `# noqa: PLC0414 -- ...`（仓库先例格式）；`tests/agent/test_routing_decision.py` 的 `assert math.nan != math.nan` 补 `# noqa: PLW0177 -- ...`（NaN 不等契约本身是被测对象）。
2. **footguns 19 → 0**：10 文件 15 处读路径 `encoding="utf-8"` → `utf-8-sig`（BOM 容忍，对 BOM-less 文件等价；写侧保持 utf-8）；`hermes_cli/config.py` 的 2 处随 config_backend 化一并消失。
3. **config-readers 8 → 0**：`hermes_cli/config.py`（`_raw_config_has_explicit_version` / `check_config_version`）、`hermes_cli/model_overrides.py`、`hermes_cli/data_training_catalog.py` 的 `config_path.exists()` / `open()` 直读改走 `hermes_cli.config_backend`（`config_exists` + `read_config_doc`）；hermes_yaml 仅保留 YAMLError 类型引用，`ImportError`（CN minimal install 无 yaml）语义不变。
4. **health + blob-size（同根因）→ 0**：不是文件问题，是 base 推导——upstream `default_base` 只认 `origin/main`，CN 分支下整树被判新代码（health 7,867 blocking / blob-size 16 个 upstream 既有 png 全假阳性）。修法见 `docs/cn-divergences.md` § 本地化配置（`origin/cn` 优先：两处 `default_base` + `scripts/code_health/cli.py` 的 switch_rev）。
5. **no-tmp 8 → 0**：3 处活文档改可移植写法（CHANGELOG_CN 重建命令与 middleware README 示例改 `mktemp -d` / `tempfile.gettempdir()`；onebot README 路径示例 `/tmp/x` → `/etc/x`）；3 处刻意保留加 `no-tmp: ok` 标记（archive 历史深潜原文、approval_classifier_samples 2 条样本命令的载荷路径）。
6. **agents-md 超字 → 0**：root AGENTS.md 13,653 → 11,980（cap 12,100），gateway / tools chain 归限内。长文外移：CN Fork Strategy 全文（工程化操作清单 + notes 工作文档清单）→ `docs/cn-fork-strategy.md`（root 留原则 + 指针）；Package/Python shape 长文 → `website/docs/developer-guide/codebase-ownership.md` § Package and Python shape；rubric 长文沿用既有 contributing.md。顺带清 CN 已裁面的 stale 指针：routing 表 `apps/desktop` 行改 `apps/shared`（CN 无 desktop），TS 规则的 desktop 半边并入 `tui_gateway/AGENTS.md` § TypeScript style rules。

| ID | 裁面 | what / why | when-to-delete |
|---|---|---|---|
| K-81 | scripts/check 基线归零（ruff / footguns / config-readers / health / blob-size / no-tmp / agents-md 七项） | CN 分支 scripts/check 自 bump 后全红；其中 health 与 blob-size 的失败根因是 upstream base 推导在 fork 拓扑下失真（假阳性），其余为 CN 自有代码存量债 | 基线约定失效或 CN 拓扑重回 upstream 单分支时 |

---

**运行时长尾清剿 + runner spawn 归因（2026-12-02，K-82）**：collection 面归零后（K-81 收尾批次），全树的**运行时**依赖面才暴露——测试能 import/collect，跑起来才撞上被裁的平台插件。

**发现方法**：AST 扫描（`tests/**.py` 的 import / `importorskip` / 字符串补丁目标）+ 26 文件批次实测（collection 干净 → 运行期 108 failed + 18 errors + 20 skip）。运行时面必须实测：AST 只给候选，真假看跑起来的行为。**首轮平台清单不全**（漏 whatsapp / mattermost / signal / simplex / email / bluebubbles / google_meet / photon）——补扫后又在 8 个文件里挖出第二批（whatsapp 桥接 5 文件 + mattermost/signal/simplex/email 各自 1），裁掉。

**处置三原则（按 CN 同步原则）**：

- **被裁剪的不合**（测试主体就是被裁平台）：整文件或整用例裁掉——telegram/discord/google_chat 专属文件 5 个（`test_telegram_channel_posts` / `test_discord_allow_bots_yaml_config` / `test_google_chat_setup_files_authz` / `test_telegram_approval_refusal_expired_query` / e2e `test_discord_adapter`）、whatsapp 桥接 5 文件（auth / auth_listeners / env_scrub / log_rotation / session_permissions）、mattermost / signal / simplex / email / bluebubbles / google_meet 各自 1、buzz/whatsapp/photon/irc 专属用例、telegram 传输 hold 机制 2 个（`_hold_inbound_event` / `_held_inbound_events` 是 PTB 插件机制，core 里根本不存在）、messaging-gated 网关 6 文件（`test_native_*` / `test_session_terminal_cwd_restart`——CN 无 telegram/discord 适配器，永久 skip）、e2e 平台契约整棵子树（24 文件 + `tests/fakes/platforms/` 7 文件，自洽无外部引用）。
- **真需要才合**（被测行为属 CN 保留面，被裁平台只是载体）：换载体，覆盖不丢——新建 `tests/gateway/adapter_stub.py`（`StubMessagingAdapter`：`BasePlatformAdapter` 子类，base 的通用 `handle_message` + 记录 send/edit），6 个枢纽文件（authority_lane / fifo / stop_owner / progress_topics / platform_reconnect / wake_drain）由 discord/telegram 插件适配器换成本地 stub + CN 保留平台标签；outbound 媒体投递 6 个用例由 buzz 换 wecom（`_CHUNKED_ROUTES` 里唯一走 live-adapter 媒体路径的 CN 平台），文本异常用例换 feishu（无 standalone policy 的通用文本路径）；e2e `make_adapter` 换同一 stub → 上游唯一 e2e 文件 `test_platform_commands.py`（10 例 × 3 平台）从"结构性不可跑"变 26 例全绿。
- **契约优先于载体**（被测面是通用契约）：按契约重写，不按平台异常重写——cron 队列闸门改用投递状态契约（`delivery_state` 的 none/uncertain/partial），PTB 异常类型不再进测试；secret_scope 的 matrix 守卫去掉后测的是 CN 保留的 `get_scoped_secret`（原先 3 例永久 skip）。

**核心死分支（生产面，随测试清出）**：`gateway/run_adapters.py` 的 listener claim 只认 photon（core 里唯一知道 sidecar 端口的平台）——photon 在 CN 已彻底不存在（core 与插件皆无，只剩 merge 残留的 `plugins/platforms/photon/sidecar/.npmrc`，本批删除），该分支在 CN 不可达；`gateway/authz_mixin.py` 的 `whatsapp_unpaired` 同理。**两处生产码未动**（属减法账，见 `docs/cn-divergences.md`）。

**顺带发现（生产面，非测试，挂账）**：CN 的平台展示档位由插件注册面提供（`PlatformEntry.display_tier`），而 CN 的保留平台**都不声明** `display_tier`；被裁平台（slack/telegram）连档位都没有，于是 `tool_progress` 等落回全局默认。`test_slack_unsupported_card_destination_does_not_degrade_to_text_progress` 的失败即由此而来（前提"slack tier 默认 off"在 CN 不成立），按"被裁剪的不合"裁掉；**CN 保留平台缺失档位声明导致其默认档与上游不一致，是另一笔生产面欠账**（本次未改生产码）。另：`messaging` extra 仍装着被裁平台 SDK（python-telegram-bot / discord.py / slack-bolt / slack-sdk），但它同时是 **aiohttp 的唯一来源**——CN 的 api_server（core）与 feishu/qqbot/wecom/weixin/onebot 都 import aiohttp，而 `pm/extras.py` 的 extra 锚点把 `messaging` 绑在 telegram（已裁）上 → **默认安装是否装得上 aiohttp 需单独核**（本批只报告，未改打包面）。

**runner 体验（同一批）**：

1. **Windows 上 bytecode 预热整条失效**：`compileall ... -- $(git ls-files '*.py')` 的 argv 超过 Windows 32 KB 上限 → "Argument list too long"，被 `|| true` 静默吞掉 → 每个 per-file 子进程自己编译。改法：`git ls-files -z | xargs -0`（分批过 argv 上限）；并加闸门——显式路径的开发循环不再预热（12k 文件 stat 6.6 s 纯税），全量与 CI 照旧。
2. **spawn 固定开销不可见**：runner 的时间分布只给 P50/P90，看不出"每文件固定开销 × 文件数"占全队多少。新增归因行（最快文件 ≈ 地板）+ 非 Linux 平台提示（Windows 无 fork server，每文件全额付；Linux CI 用 `HERMES_TEST_FORKSERVER=1` 共享 pytest 导入）。实测 Windows 地板 ≈ 0.7 s/文件（裸解释器 0.07 + pytest 0.20 + conftest 0.10 + 被测模块自身 import ≈ 0.43），全队 8,196 文件 → 固定开销约 5,700 CPU-s。
3. **duration 缓存治理**：键统一正斜杠（Windows 写的反斜杠键在 POSIX 侧永远匹配不上）、保存时剪除文件已不存在的条目（本机实测剪掉 763 条 / 12,477 s 死重，缓存 8,778 → 8,012）。
4. **`--files-from` 指向已删文件时 runner 直接 traceback 崩溃**（counter 读文件时 FileNotFoundError）→ 改为清晰报错并 exit 2（与"命名不存在的路径"同款处理）。裁测试文件后 CI 的显式文件列表会踩到这条。
5. **CI 侧**：e2e job 的 "messaging-gated gateway cases" 步骤所列 6 个文件本批裁掉 → 步骤删除；e2e job 的 `messaging` extra 保留（它还带着 aiohttp——api_server 与 CN 自有平台都要），注释改为说明其真实用途。

**基线对照（本次改动是否引入新失败）**：`tests/gateway/` 全目录 1,624 文件跑下来 337 failed / 65 errors（135 文件红）；stash 掉本批改动后重跑同一批 127 个红文件 → **335 failed / 65 errors**，失败集合逐文件比对只差 1 个且复跑即绿（flake）→ **本批零新增失败**，那 135 个红文件是 CN 既有失败（另批专项）。本批自身的红：只有 `tests/test_hermes_logging.py` 的 7 例（Windows 文件锁噪声，既有基线）。

| ID | 裁面 | what / why | when-to-delete |
|---|---|---|---|
| K-82 | 运行时长尾清剿（被裁平台的运行时依赖面）+ runner spawn 归因 / 预热修复 / 缓存治理 | collection 面归零后剩下的运行时面：测试能收集、跑起来才撞被裁平台；处置按"被裁剪的不合裁 / 真需要才合换载体 / 契约优先重写"三条 | CN 重新引入任一被裁海外平台，或上游把平台适配器移回 core |

**既有失败挂账清零（2026-12-02 续，遗留两点修复）**：
- **K-7/K-8 注册面被吞（真功能回归，第 3 例 bump 吞保留面）**：上游 v0.23.5 把 ACP slash 面收进 `acp_adapter/commands.py::_COMMANDS` 单表（dispatch = `getattr(self, f"_cmd_{cmd}")`），CN 的 `/init` `/diff` `/focus` 三条只剩 handler、注册条目被吞——命令 advertise 不到也 dispatch 不到（落回 LLM 当普通消息）。修复：`_COMMANDS` 补三条注册 + `_cmd_init` 的 `state.cwd`（str）转 Path（真实会话里原实现直接 TypeError，是第二个被吞点）；`tests/test_k7_context_diff_focus.py` / `tests/test_k8_init_agents_md.py` 的 7 个 source-reading 断言改写为行为契约（注册表 ↔ handler 一致性 + 经 `_handle_slash_command` 真跑 dispatch），17 例全绿——顺带符合 tests/AGENTS.md 的 source-reading 禁令。
- **docs-drift 孤儿检查器复活**：`scripts/ci/check_docs_drift.py` 此前不在 scripts/check 也不在任何 workflow，且 root AGENTS.md 引用的 `tests/ci/test_docs_drift.py` 在 CN 树里不存在。修复：① `agent.cost_aware_fallback.*` 4 键补文档（configuration.md 新增 Cost-Aware Fallback 段）；② baseline 收缩 20 条陈留（`--update`）；③ 检查器真缺陷修——ROOT 入 sys.path 原来只在 config_leaves() 函数内做，独立跑（CI step 方式）时 `_yaml_paths` 先于插入 import `hermes_yaml` 直接崩；④ 新增 `tests/ci/test_docs_drift.py` 3 例（新未文档化 key / stale baseline / exit-0 契约），检查器自此进入测试车道。

**既有失败挂账（非本批引入，均已用 stash 回退验证与本批改动无关）**：
- `tests/hermes_cli/test_data_training_tier.py::test_data_training_warning_meta_contributor_no_provider_still_fires`（guard 对无 provider 的 `-contributor` 模型仍按模型 id 规则告警，与测试期望的"0 provider → tier1 → 0 警告"矛盾）
- `tests/test_k8_init_agents_md.py` 3 例（断言 `acp_adapter/server.py` 含 `_cmd_init` 与 `init` dispatch，`git log -S` 显示该符号从未存在于本分支 server.py——疑为 bump 期 K-8 接线被吞，待查）
- `tests/hermes_cli/test_config.py` 5 例 + `test_config_check_diagnostics.py` 2 例（strict-check 期望 `check_config_version(raise_on_parse_error=...)` 参数——生产函数从未有该参；platform toolsets 诊断一致性 2 例；env denylist near-miss 2 例）
- `tests/scripts/test_code_health_cli.py` 4 例（Windows 平台语义：line-endings guard 在 hooks/ci-only 判定、msys 路径转换、hooks venv 选择）
- `tests/agent/test_process_transport.py`、`tests/agent/test_delegation_switch_next_session.py`、`tests/tools/test_skill_provenance_external.py` 等 7 个文件的 fixture setup/teardown ERROR（Windows 长路径：provider 插件 staging 到深层 temp 目录时 `WinError 3`，属环境限制而非代码缺陷；回退到上一提交复测同样 13 errors）

---

**K-82 生产挂账四项核销（2026-12-03，K-83）**：display_tier 档位、messaging/aiohttp 打包面、core 死分支减法、K-81 既有失败存量——一次批次全部收口。细类已录 `docs/cn-divergences.md`（§1 死分支 / §3 档位），此处记跨类结论。

1. **display_tier 档位拍板**（用户拍板"low/high/low/minimal"）：文档此前记"CN 保留平台全都没声明"已失真——feishu/medium、weixin/wecom/dingtalk/low 是上游插件文件自带声明，真正缺的只有 4 个 CN 自研平台。按能力事实定档：qqbot=low、yuanbao=low（无编辑能力，tool_progress=all 会把每次工具调用变成 QQ 群永久消息）、onebot=high（自有"interim 合并转发+撤回"机制以 gateway 的 interim/progress 消息为输入，high=显式化现状零行为变化）、a2a=minimal（send() 只认 final）。三个无编辑实现的适配器同时如实声明 `SUPPORTS_MESSAGE_EDITING=False`（此前继承基类 True，是能力谎报——用户开 streaming 时 stream consumer 会反复尝试必然失败的 edit 再回退重发）。守卫测试：所有注册平台必须声明档位。
2. **aiohttp 归属**（用户拍板"进核心 dependencies"）：核实结论——默认安装**装得上** aiohttp，但路径是 `[all]`→`[sms]`→aiohttp，载体是已裁 sms 平台的 extra（`pm/extras.py` 里 sms 连锚点都没有，恒读作 unavailable）；`messaging` extra 锚在 `telegram`（已裁，永不可满足），内容还是 4 个被裁平台 SDK+brotlicffi。修复：aiohttp==3.14.5 进核心 dependencies（api_server/webhook/tcp_site/shared_ingress/outbound senders 全是 core 面，websockets/Markdown 已有同类先例）；裁 `sms` extra（[all]/[termux-all] 同步摘除）；`messaging` 精简为 `qrcode`（CN 平台 onboarding 共享依赖）+ 锚点改 qrcode；`gateway/run_turn.py` 代理路径的 `except ImportError`（aiohttp 入核心后不可达）与 `gateway.proxy.requires_aiohttp` i18n 键（17 语言）随删。uv.lock 重锁（清华源，diff 仅 49 行）。
3. **core 死分支减法**（完整清单见 cn-divergences §1）：AST 全扫 + 可达性核验后裁掉 photon listener claim（claims 机制收敛为单凭据 1-tuple）、whatsapp 家族（`gateway/whatsapp_identity.py` 整模块 + 4 个 importer 的门控分支 + creds.json 凭据分支 + `whatsapp_unpaired` + `_ONE_PER_WAVE_PLATFORMS` + `--mention` + 孤儿 `web_whatsapp_session.py`）、buzz npub/bech32 栈、outbound 电话/slack 死分支。要点：whatsapp_identity 一族**全部平台门控**（伪死分支但不裁则永不可达），逐点核验无一处无条件作用于保留平台后才成批裁；上游仍活跃维护的平台分支（discord/telegram/matrix/voice/topics 等）按"enum 成员保留"政策不动，避免每 bump 制造冲突面。
4. **顺带真缺陷**：`a2a` 在 `CN_DISABLED_PLATFORMS` 黑名单里但它是 CN 保留平台（K-72 恢复）→ 被 CLI/TUI 菜单与 dashboard Channels 页隐藏。移出。
5. **K-81 既有失败存量清零**（12 处）：① `hermes_cli/config.py` 重复定义 `check_config_version()`（无参版）遮蔽上游重导出（带 `raise_on_parse_error` 版，config_version_stamp）——merge 吞了上游 81c2145c8d 重构的"移出"半边，`hermes config check`/`config migrate`/`hermes update` 迁移路径**运行时 TypeError**（真 bug，与 K-7/K-8 同类"bump 吞保留面"第 4 例）；删重复 def + 顺带删死代码 `_raw_config_has_explicit_version`（上游 16d700646d 已内联进 migrate_config）。② env denylist near-miss 2 例 = POSIX 大小写语义（Windows 下小写即真名，拒得对）→ 拆 posix 标记测试。③ data_training_tier 1 例 = 测试陈旧（v0.22 bump 已改判"模型 id 规则优先于 provider 分档"，测试名与断言自相矛盾）→ 断言对齐后置契约。④ toolset 诊断 1 例 = `hermes-teams` 在 CN 确实未知（teams 已裁）→ 期望集补入。⑤ code_health_cli 4 例 = 3 例符号链接特权（`@pytest.mark.require_symlinks`）+ 1 例 fixture CRLF（临时仓补 `* text=auto` 镜像真实仓）。

| ID | 裁面 | what / why | when-to-delete |
|---|---|---|---|
| K-83 | display_tier 档位 + aiohttp 打包面 + core 死分支减法 + K-81 既有失败存量 | K-82 遗留的四类生产面欠账一次收口；aiohttp 入核心依赖、sms/messaging extra 重整、whatsapp/buzz/photon 死分支成批裁、config.py 遮蔽 bug 修 | CN 重新引入任一被裁海外平台（死分支与 extra 按上游原样恢复），或 CN 放弃平台分档位 |

---

### 2026-12-24 — 12 月上游检查 + 拍板（bump v1.1.0，K-84 / K-85）

> 阶段 0 扫描与 merge-plan：`archive/2026-12-21/upstream-scan-2026-12-21.md`、`archive/2026-12-21/merge-plan-v9-upstream-v1.1.0.md`（执行分支 `sync/upstream-v1.1.0-2026-12-24`，回滚锚点 `cn-pre-v1.1.0-bump`）。

**上游状态（2026-12-24 同步）**：上游已从 v0.23.x 跳到 v1.0.x→v1.1.0 发版线——`v0.23.6`（12-01）、`v1.0.0`（12-08）… `v1.0.8`（12-20）、**`v1.1.0`（12-23，当前最新 release tag）**；`upstream/main` 仅领先 v1.1.0 **58** 非 merge commits（canary）。此前摸底误记的「617 commits / 最新 tag v0.23.6」已修正。

**量化**：`v0.23.5..v1.1.0` 非 merge **17,011** commits（v0.23.6 2,533 / 至 v1.0.8 14,919 / v1.0.8→v1.1.0 2,092）；文件状态 7,171 A / 9,920 M / 2,040 D；`merge-tree HEAD vs v1.1.0` 总冲突 **3,667**（核心 102；CN 改过 ∩ 冲突 87）；复活面（CN 已裁目录里上游新增）apps/desktop 2,269、tests/ci 50、scripts/ci 35、tests/fixtures 11、optional-skills 10、discord 5、matrix 4、gateway/relay 4、slack 3、bootstrap-installer 3、tests/docker 2、telegram 1、image_gen 1。

**结构断裂面（五项重点核实）**：
1. **审批重组**（`074383f2189` ∈ v0.23.6）：`tools/approval.py` 82KB → `approval/` 包（43+ 文件，`gate.py` 113KB），`tools/approval.py` 缩为 1.6KB shim；v1.0.8→v1.1.0 再 +50 commits（新增 `approvals.tools` 按工具 allow/ask/deny + strictest-wins、preapproved-only 聊天模式、共享聊天审批语义、过期审批存规则、`approval/{tool_policy,preapproved,expired_rules,schedule_card,boundary,allowlist_file}.py`）。`17ce5d9af2`/`aad77673e5` detached fork 拒审只绑定 plugin_session_fork / side_question_request / background_review；`_UNATTENDED_APPROVAL_PLATFORMS = {webhook, msgraph_webhook, api_server}` **不含 a2a**，A2A 插件无 `send_exec_approval` ⇒ **A2A 非交互面撞审批仍会阻塞到 deadline（`[agent did not reply in time]`）**，用户提议的 CN 补丁仍需要、单独立项。CN shape 指纹（11ff07345b）需重放进 `approval/gate.py`。
2. **五平台 left-core 真触发**（五连 ∈ v0.23.6）：feishu/weixin/wecom/dingtalk/qqbot 移出 core（upstream `Platform` 枚举已清六成员）；`left_core_migration.py` 拆包 10 文件且上游新增五平台行。**静默删除风险**：`hermes_cli/dingtalk_auth.py`（CN dingtalk adapter 仍 import）与 40 个 CN 平台测试文件上游删且 CN 未改（无冲突静默删）→ 护栏扩面。五平台 v0.23.5→删除间上游 0 改动（qqbot 仅 1 条 gateway 修复），无需 cherry-pick。
3. **A2A 演进**（34 commits，∈ v0.23.6 起）：Agent Card 签名校验 A2A v1.0 §8.4（`card_signature.py`）、context owner/contextId 防越权、跨域重定向丢 bearer、URL 安全加固 → 按吸收原则取上游覆盖 CN（CN 仅留 K-83 的 display_tier minimal / SUPPORTS_MESSAGE_EDITING=False / health 注释 + 护栏）。
4. **slash 折叠/退役**（`00c6b7bbf2`+`f2b19fd37c` ∈ v0.23.6）：`/focus`→`/verbose focus`、`/battery`/`/indicator`→`/statusbar …`、`/egress`→`/status`、`/codex-runtime`→`/model --runtime`、`/hatch`/`/generate-pet`→`/pet hatch`、`/subgoal`→`/goal …`、`/commands`→`/help`、`/topup`/`/subscription`/`/upgrade`→`/billing …`（`RETIRED_COMMANDS`）。CN CLI 命令表跟上游；CN ACP 侧 `/focus`（K-7/K-8 conversation focus filter）是另一条路径（见 K-85）。
5. **billing/遥测**：共享聊天隐藏 `/billing` `/topup`、`/usage` 私有视图可随进；CN 遥测裁剪点（`main.py` / `setup.py` 两处 consent 问询，上游 v1.1.0 在 main.py:1440 / setup.py:776）merge 后重裁；上游窗口新增遥测面（off-default census / daily latch / group chat 计数等）按政策裁。

**v1.1.0 新增面**：plugin SDK（根 `hermes_sdk/` 24 文件 + `hermes_cli/plugin_sdk/` 26 文件 + `feat(sdk)` 族）；skills.sh/ClawHub 拒绝 + 吊销清单（`e8a7bb0800d`/`2ab4eebbda5`/`e3725fcb752`，CN 未改 skills hub → 自动合并）；ACP 进程内服务器删除 `0c43b135941`（65 文件 −7,689 行，见 K-85）；video_gen FAL 家族 / Claude Opus·Sonnet 5.6（外部服务，按 D-08 裁留）；update 只读 saved-state 兼容预检 + `persistence.state_compat_facts`；cron proactive + capability-tier 审批；`hermes_state` shim 移除窗口顺延 **v1.3.0**（`d2ad2d51dd5`）；`agent/turn_usage.py` 12 条 usage 记账改动（与 CN S12 扩展冲突）。

| ID | 拍板 | what / why | when-to-delete |
|---|---|---|---|
| K-84 | **bump 全量到 v1.1.0**（D-01/D-02 数值拍板） | 上游 stable tag v1.1.0（12-23）；含 v0.23.6 全部关键修复 + v1.0.x→v1.1.0 增量 2,092；main 仅 +58 不跟。发版口径：tag `v1.1.0+cn.1`、pyproject version `1.1.0`、`__release_date__` 2026.12.24、`_CN_TAG_RE` 兼容 1.x | bump 完成后本条即历史 |
| K-85 | **ACP 进程内服务器随上游删 + K-7/K-8 归账**（D-15 选项 a） | 上游 `0c43b135941` 删 `acp_adapter/server.py`/`commands.py` 等（−7,689 行）；核实 CN `HermesACPAgent.__new__` 在 `session_manager is None` 时本就返回 `GatewayACPAgent`，K-7/K-8 `/diff` `/focus` `/init` 的 `_COMMANDS` 注册面在生产**已不可达**（K-81 的注册面修复实落在 dead path，只有测试可达）。随上游删 dead path；若要保留 K-7/K-8 语义另立单项接回 gateway path（`gateway_commands.py` / `hermes_cli/commands.py`），同步核销 `tests/test_k7_context_diff_focus.py` / `test_k8_init_agents_md.py` | 若另立项把 K-7/K-8 接回 gateway path 后，本条收窄为"进程内 server 已删" |

**拍板清单（用户 2026-12-24 同意 D-01~D-15）**：D-03 五平台 K-74 延续 + `left_core_migration` 中和五平台行（yuanbao 行保留，CN 现有 `test_left_core_yuanbao.py` 为其契约）；D-04 上游 catalog 五平台条目（feishu/weixin/wecom/dingtalk/qqbot/onebot/yuanbao）不引入；D-05 审批取上游 `approval/` 包 + CN shape 指纹重放进 `approval/gate.py`；D-06 A2A 非交互面审批补丁**单独立项**（bump 阶段 3 复现取证）；D-07 A2A 取上游覆盖 CN；D-08 voice/cloud/Nous credits/遥测新增面裁，billing 隐私改进保留；D-09 slash 跟上游折叠/退役，CN ACP `/focus` 随 K-85 处置；D-10 v1.1.0 内新功能默认 adopt；D-11 依赖跟上游（`defusedxml`/`quickjs-ng`；`aiohttp`/`qrcode` 与 K-83 一致；CN `requires-python>=3.12`、extras 续命、清华源重锁）；D-12 consent 两处重裁 + `display.language: zh`；D-13 CN 保留面十类逐项守卫；D-14 阶段 1 冲突策略（裁面批量保裁 / core 102 / locales 17 union / ledger 重生成）。

### 2026-12-24 阶段 1-2 执行记录（K-84 落地）

- **merge commit `1527cb565a9`**（`sync/upstream-v1.1.0-2026-12-24`）：`git merge --no-ff v1.1.0`，3,667 冲突路径全解——3,507 DU 批量保裁（`git rm`）、2,293 复活文件回裁（CN 已裁目录里上游新增）、19 UD 逐项、141 UU 分区（17 locales 按块 union + 18 catalog 取上游 + 40 tests 取上游 + 55 core 逐文件）。
- **CN 功能重放 `561d470e4c2`**：approval shape 指纹（`_approval_shape`/`_session_approved_shapes`/`_approval_scope(command=)`/`approve_session(command=)`/`_persist_choice(command=)`）全部落入 `approval/gate.py` 并接通 4 个门（`execute_code` 传原始 `code`；`_run_approval_gate` 传 `display_target`）；`toolsets` 的 `_YUANBAO_TOOLS`/yuanbao 迁移进 `tools/toolsets.py`（discord 族随平台裁）；`left_core_migration` 五平台行剔除（yuanbao 行保留）；`tools/builtin/files/state.py` 重放 CN 锁超时（`FileLockBusy`+30s）；`tools/mcp/policy.py` 恢复 mcp i18n（新增 `approval.mcp.trust_tail_readonly` 17 语言键）；`_registry.py`/`CliHandlers` 补 quickstart/routing 子命令。
- **静默删除修复 `11bdc76f1f1`**：上游 left-core 外移把 CN 未改的 44 个五平台测试 + `hermes_cli/dingtalk_auth.py` + 五平台目录其余文件**无冲突静默删除**（护栏测试抓到）；从 `930e5008700` 全量恢复，`Platform` 补回 DINGTALK/FEISHU/WECOM/WECOM_CALLBACK/WEIXIN，approval 旧路径测试改 `approval.gate`。
- **阶段 2/3 修复 `956b121c97f`**：恢复 upstream 新增的 11 个 `tests/fixtures`（被误当复活裁掉，含 `linear_time.py`/`__init__.py`）；`gateway/relay/obligation_replay.py` 从上游恢复（startup 的通用 obligation 重投递依赖它；CN 只裁 relay 载具，本模块仅依赖 `Platform`+delivery ledger）；`gateway/slash_access.py` 去 whatsapp principal 依赖（CN 裁 whatsapp）；新增外部插件 `plugins/video_gen/fal`/`cron_providers/chronos`/`web/xai` 裁掉；catalog 从 1,352 回 **691**（CN 基线 698 − 上游窗口下架 7 条）。
- **依赖/打包**：`pyproject` 以上游 v1.1.0 为底 + K-28 全部 3.14 marker 剥离 + CN extras（`wecom`/`dingtalk`/`feishu`/`cron=[]`）/`messaging=["qrcode"]`/`sms` 退役/`mempalace==3.11.0`/无 `environments` 覆盖/`exclude-newer` 注释 + version `1.1.0` + `requires-python >=3.12`；`uv.lock` 清华源重锁（`pypi.org` 0 命中，diff 571/−814）。
- **已知挂账**：① `prompt_surface` 快照**未在 Windows 重生成**（脚本伪造 `sys.platform=linux` 触发 `fcntl` 导入失败）→ 需 Linux/WSL 上 `scripts/ci/prompt_surface.py render`；② 本机 Windows 测试环境 `ssl.create_default_context()` 失败（`ssl.SSLError 0xa080024`，aiohttp import 即挂）→ 全量套件/平台测试无法本机跑，用 WSL 冒烟替代；③ **D-08 深裁 deferred**（voice 引擎族 / `hermes_cli/cloud_agents` / Nous credits / 新增遥测深模块：随上游保留、默认开关不动，入口/菜单层面 CN 配置不启用；见 K-86）；④ A2A 非交互面审批补丁仍待单独立项（D-06）；⑤ `tests/approval/test_self_repo_guard_previous_release.py` 1 例在本机 Windows 路径语义下未命中自仓检测（上游测试，文件与 v1.1.0 一致）；⑥ `scripts/check` 本机跑 15 分钟后在 code_health guard（单 job 900s 上限）超时，未取得 22 项绿结论 → WSL/Linux 上补跑。

| ID | 拍板 | what / why | when-to-delete |
|---|---|---|---|
| K-86 | **D-08 深裁 deferred（voice/cloud/Nous credits/新增遥测）** | 这些是上游 v1.0.x 的深度功能模块（`speech/voice` 引擎族、`hermes_cli/cloud_agents`、`nous_billing`、`observability/shared_metrics/*`），core 内部互相 import；本批已在入口/菜单/配置默认值层面保持 CN 不启用，未做文件级移除（避免与上游骨架产生下一次 bump 的大冲突面）。若要做文件级裁，建议单独立项一次性完成并同步上游 import 面 | CN 有可用替代服务或明确不再跟随上游这些模块时 |

### 2026-12-28 推送 / WSL / Linux 验证执行记录（K-84 续）

- **推送（用户批准）**：`cn` `635dc0210d9..13cddfb0450`（含 merge 与后续修复），tags `v1.1.0+cn.1`、`cn-pre-v1.1.0-bump` 已推。
- **WSL 真机（`/root/hermes-agent-cn`）**：`~/hermes-update.sh` 两次（`bf38bca9` → `85938099` → `5c3b76cb` → …），`pm install` 正常，gateway `active`/`NRestarts=0`/`Result=success`、`/health` 200（version 1.1.0）、`0.0.0.0:8642` listening、boot 日志 0 Traceback/0 `Could not import tool module`/0 `refusing to start`；`hermes --version` 显示 `v1.1.0+cn.1 (2026.12.24)`。首轮曾见 `TypeError: get_custom_provider_extra_headers() got unexpected keyword 'provider_name'`，根因=CN `hermes_cli/config.py` 保留 6 个旧副本**遮蔽** `config_providers` 新实现，已删副本并补回归测试 `test_config_reexports_the_providers_signature`（AIMC custom 路由恢复）。
- **`scripts/check --full`（WSL/Linux）**：25 项 **ok**（含 ty 1.4.0 安装后）。修复过程：去掉 `gateway/platform_registry.py` 的 merge 残留（CN 0.5 前瞻块 + 重复 `registered_trait`）、补 `tools.yuanbao_tools` 到 `_TOOL_MODULES`、CN 平台代码旧 shim（`tools.url_safety`→`utils.url_safety`、`tools.clarify_gateway`→`approval.clarify_gateway`）、协议哈希/S602/XML 的 ruff 例外、`scripts/neohorse_replay_eval.py` 入 state.db allowlist、AGENTS.md 限字（root 11,878/chain ≤30,600）。
- **`prompt_surface` 快照**：Linux `render` 成功（9 surfaces），快照已提交（`d4d1284cf5`）。
- **全量测试（WSL，8 workers）**：`8,983 files / 102,160 passed / 2,054 failed / 444 errors / 612 files`（19 collection errors，约 2h17m）。修复后对失败子集二次重跑（444 files）：`8,053 passed / 1,293 failed / 436 files`。**残余失败归因**：① 环境基线——WSL 以 root 跑、PM test venv 位于 `/root/.hermes/installs` 使 `home_io_guard` 误报（~120 例），另有 `/dev/null` 间歇缺失导致的 pytest capture / git `GIT_CONFIG_GLOBAL=/dev/null` 抖动；② 被裁域上游测试残留（`cron_providers.chronos` / `web.xai` / `platforms.discord|telegram` / `image_gen` / `docker/stage2` / `bootstrap-installer` workflows）——已裁 33+35+5+20 个文件，仍有混合文件内的用例参数未清；③ CN 适配缺口（`provider_wire_snapshot` 需按上游 ritual 重生成、`web_server_messaging_profiles` 的 whatsapp 路由、`gateway/test_config` 的 discord 用例、`thinking_toggle_parity` 的 cut provider 参数、`test_update_target_identity` 的 home_io 误报等）；④ 真实合并缺口已修：`sessions_cmd` 局部 `t` 导入导致 UnboundLocal、`update_cmd`/`ladder_notice` 缺 `t` 导入、`run_busy` 缺 `turn_setup_io` 导入、`messaging` 缺 `get_hermes_home` 导入、`_stop_hint` 重复定义、`tools.registry` 引已裁 `discord_tool`。
- **结论**：merge/运行态/静态检查/快照均已达发布条件；全量套件**未清零**，残余以环境与被裁域测试为主，登记为 **K-87 全量套件清零专项**（推荐下次开工先修 WSL 测试环境布局/守卫，再按域批量清测试参数，最后做一枚全量绿基线）。

| ID | 拍板 | what / why | when-to-delete |
|---|---|---|---|
| K-87 | **全量测试清零专项（已关闭 2026-12-30）** | 全量 102k 用例在 WSL root+home 布局下仍有 436 文件/1,293 例失败，环境（home_io guard、/dev/null、git config）与被裁域测试参数占主导；不清零不阻塞本轮发布（运行态/静态检查/冒烟全绿），但需专项收口避免下次 bump 混淆。后续以 non-root 标准环境完成全量基线并清零残余（见下节） | 专项完成、全量套件在标准环境 exit 0 后 |

### 2026-12-30 K-87 全量测试清零关闭记录

- **标准非 root 环境**：WSL Ubuntu-24.04.4 用户 `k87test`（uid 1000），仓库 `/home/k87test/hermes-agent-cn`、隔离 HOME `/home/k87test/k87-home`；测试解释器为 `~/.hermes/installs/test-environments/gen-3cb.../venv/bin/python`，PATH 叠加账号工具库的 `node-26.15.1`/`pnpm-12.15.0`/`uv-0.13.5`（含 `uvx`）与 `~/.local/bin` 软链；不使用 root 测试环境、不写真实 `~/.hermes`；同步仓库时排除 `.venv` 并将文本统一为 LF。
- **全量基线（修复前，24 workers）**：`8,882 files / 103,187 passed / 54 failed / 232 errors / 1,707 skipped`，失败 `72/8,882 files`（含 8 个 import/collection），耗时 3961.4s，exit 1。
- **清零过程**：残余失败按三类处理——① 环境/路径（节点/pnpm/uvx 工具库、git 元数据、孤立测试进程、本地化断言）；② 被裁域测试清理（Telegram/Discord/WhatsApp/Photon/Chronos/xAI/Fireworks/Upstage/DeepInfra/Nous/Ollama-Cloud/OpenCode-Go、desktop/relay/whatsapp 等目录/文件随减法删除）；③ 真实缺陷修复（`pm/environment.py` 对 uv 80 列换行后的 git 连接诊断做 whitespace 归一化；`scripts/bundles/native.py` 将 uv 0.13.5 写入的绝对缓存 symlink 重基为相对链接；`hermes_cli/config_store.py`/`agent/i18n.py` 只读语言读取不生成 home 骨架；`scripts/releases/sequencer.py` Verify 使用注入 `read_log`；`pm/cli.py` 在无 `agent` 树的 standalone 安装回退英文；`agent/i18n.py` 容忍无 `agent.secret_scope` 的安装器夹具；`hermes_cli/uninstall.py` 先解析语言再计算删除计划；`gui_uninstall.py` stub 返回安全不存在路径；`turn_recovery_autorecover.py` 抽共用 platform getattr 保持边界计数；恢复 `tests/gateway/fixtures/automation_peer.py`）。
- **失败文件复跑（修复后）**：对全量基线中所有仍存在的失败文件执行 non-root 复跑：`51 files / 578 passed / 0 failed / 11 skipped`，exit 0（159.0s，8 workers）；此前全量日志中 3 个无测试运行文件亦在对应失败文件复跑中覆盖通过。
- **静态检查**：WSL non-root `scripts/check --only health,ruff`：health `305 files vs a252d3805ec8: 0 blocking, 0 advisory`，ruff ok。
- **状态**：K-87 关闭；后续 bump 的直接验证入口为标准 non-root `k87test` 环境 + 失败文件复跑清单，不再使用 root 测试环境。

### 2026-12-30 — tray 对齐遗留 hermes 侧三件挂账（来源 `docs/tray-protocol-alignment.md` 12-30 节）

- **K-5 / K-6：维持 blocked（暂不立项）** — tray ROADMAP 跟踪标签（源自 CAND-080）：K-5 = `/learn` `/journey` 5 个 SSE event，K-6 = artifact SSE schema + WSL→Windows 路径映射。12-30 复核 `api_server*.py` 对 `/learn` `/journey` `artifact` `wslpath` `/mnt/` 仍 0 命中。tray 无需求则不动；若 tray 要解锁，需在 hermes 侧立项实现路由/事件与路径映射后再谈协议。
- **hosted rooms / room-members 权限模型：待跨项目确认** — `gateway/platforms/api_server_room_grants.py:88-92` 5 路由 + `gateway/hosted_rooms.py` 均在，tray K 项预研依据不变；但成员权限/auth 模型需 hermes 与 tray 跨项目对齐确认后才能推进。
- **`agent/peer.py` dead code 收尾（11-29 对齐清单 #5 延期项）** — A2A 插件已由 K-72 恢复（`1a8059f444`+`cb698c408d`），但 `register_peer_tools` 仍 0 生产调用点、`hermes-peer` toolset 未注册，5 个 `peer_*` 工具实际不存在。二选一：接线（注册进 toolset）或删除；tray 的 A2A Peer DM 走 9900 JSON-RPC 不依赖它，**非阻塞**。

### 2026-12-31 — Google 服务面裁剪（`[google]`/`[google-chat]` extras + `google-workspace` 技能）

- **决策：reject（与 `plugins/google_meet`、`google_chat` 平台、`gemini/google` provider 同口径——依赖海外服务、CN 用户不可达）**。范围：`pyproject.toml` 删 `google`（google-api-python-client / google-auth / oauthlib / httplib2 / pyasn1 等 6 包）与 `google-chat`（google-cloud-pubsub）两个 extra、`[all]`/`termux-all` 引用与 `google-chat` 平台门；`pm/extras.py` 对应两行；删 `optional-skills/productivity/google-workspace/`（8 文件）+ 5 个技能测试 + 生成文档页/目录/hub 页 + unbroker / live-dashboard / email-inbox-triage / box / telephony / weekly-review-planning 的引用与 `related_skills` + unbroker 脚本的 `google_workspace` 能力位；`gateway/authz_mixin.py` 删 Google Chat 死分支（`_space_has_thread_of_another_profile`）。
- **保留**：`google_chat` locale 块与 messaging 文档页、`CN_DISABLED_PLATFORMS` 等容忍表（telegram 先例）；`agent/file_safety.py::GOOGLE_WORKSPACE_CREDENTIAL_FILES` 及其消费者保留（老安装残留 token 仍受读保护/挂载白名单，只改注释）。
- **deferred：Vertex 链路**（`vertex` extra + `agent/vertex_adapter.py` + `auxiliary_client`/`client_lifecycle`/`auth`/`runtime_provider`/`model_setup_flows`/`models_catalog_static`/`config_defaults` + 7 个测试文件）——`vertex` extra 不在 `[all]`、仅按需懒装，不影响安装闭包；完整删除属解析链手术，另立专项（同 K-84 D-08 深裁先例）。
- **动机**：2026-12-31 排查「清华镜像 `google-api-python-client==2.204.1` 403」时发现实为镜像对本机全量 403（`requests` 等同样 403，阿里云/pypi.org 200），与 Google 无关；但核对出 `[google]` 经 `[all]` 进入每个 PM 环境（正是 `[all]` 策略注释警告的“单一 PyPI 包被隔离炸全部新装”形态）且 `google-workspace` 是唯一消费者，遂按减法边界立项执行。
- **阻塞待办**：`uv.lock` 尚未重锁——离线 `uv lock --offline` 缺 `browser-harness==0.1.16` 缓存元数据、清华镜像全 403；镜像恢复后执行 `UV_DEFAULT_INDEX=https://pypi.tuna.tsinghua.edu.cn/simple hermes pm lock` 并连同 `pyproject.toml` 提交 `uv.lock`，随后 `uv lock --check` 与 `tests/pm/` 复核。当前 working tree 未提交（pyproject 与 uv.lock 失步时 PM 驱动的 `run-in-hermes-env`/`scripts/check` 会尝试重新 sync；测试经 `HERMES_PYTHON=<test venv>` 直跑已验关键门禁全绿）。
