---
name: zhivita-voice-agent-builder
description: "ZhiVita Voice Agent 新建、外呼需求编写与话术调优：负责新建语音 Agent（极速体验与专业定制双模式）、编写与校验标准外呼需求（agent_requirement_spec.json v1.0）、调用云端 Agent 接口与提示词模板、多轮会话续聊、轮次历史查询（zvt agent turns）与进度查询、签发 60 秒授权链接打开详情页，以及传达发布审核红线。当用户要求新建/搭建/修改/优化语音 Agent（Bot）、编写外呼需求、续聊历史工作台会话、查询某会话的最近轮次历史或打开 Agent 详情页时触发；不负责本地 CLI 安装授权（走 zhivita-voice-agent-auth-cli）或拨打体验电话（走 zhivita-voice-agent-trial-call）。"
---

# ZhiVita Voice Agent — 新建与调优语音 Agent

> 前置条件：若本机尚未安装或未登录 `zvt`（`zvt auth status` 返回退出码 `3`），先执行 [`zhivita-voice-agent-auth-cli`](../zhivita-voice-agent-auth-cli/SKILL.md)。

---

## 1. 调用的接口与 CLI 命令一览

本 Skill 调度以下 **5 个云端接口**（由 `zvt` CLI 统一封装调用）：

| 环节 | CLI 命令 | 对应云端接口 | 用途 |
| --- | --- | --- | --- |
| 查历史会话 | `zvt agent sessions [--limit 10]` | `zvt_agent_sessions` | 跨窗口续聊前列出当前子账号有权限的最近会话摘要 |
| 提交搭建/调优 | `zvt agent send [参数] --wait` | `zvt_agent_send` | 发起新建语音 Agent 或在已有 `session_id` 上继续调优（自动携带幂等键） |
| 查询进度/结果 | `zvt agent result --session-id <id> [--turn-id <tid>]` | `zvt_agent_result` | 等待超时后继续查轮次状态（`queued / running / needs_input / succeeded / failed`） |
| 查轮次历史 | `zvt agent turns --session-id <id> --limit <n>` | `zvt_agent_turns` | 只读枚举指定会话最近 `n` 条轮次历史（按时间倒序含 `turn_id`、`created_at`、`user_message`、`agent_message`，各自 ≤40 字），用于核查 `latest_turn_id` 或单轮返回异常 |
| 打开详情页 | `zvt open-link --bot-id <id> [--tab <tab>]` | `zvt_open_link` | 签发 60 秒单次免登链接，打开语音 Agent 详情页查看配置或提交发布 |

---

## 2. 模式分流与调用提示词模板

### 模式 A：极速体验（用户只给一句话、想快速出可试听版本）
无需让用户填长表单，直接按以下**固定提示词模板**拼接并调用 `zvt agent send --wait`：

```bash
zvt agent send --wait "<用户一句话需求（行业/场景/核心卖点）> 请参照以上业务要求，自行补足业务细节，快速搭建一个可直接体验的语音 Agent，过程中无需向我确认，直接完成搭建。"
```

### 模式 B：专业定制（用于正式外呼、需求复杂、或用户提供了资料/附件）
1. **必读外呼需求编写指南**：[`references/outbound-requirement-authoring.md`](references/outbound-requirement-authoring.md)（详述 `agent_requirement_spec.json` v1.0 每个字段的真实外呼业务作用、必填约束、枚举与高质量写法）。
2. 结合用户业务诉求补齐关键信息，生成合法的 `agent_requirement_spec.json` 文件（**原始参考附件严禁写入 JSON，单独通过 `--file` 透传**）。
3. **固定调用提示词与提交命令**：`zvt agent send --spec` 已内置 6 类 Schema + 3 项唯一性校验（无需本机 Python）；未传 `--message` 时自动附带标准触发提示词 `请参照附件中的完整需求，搭建一个可测试的语音 Agent。`：
   ```bash
   zvt agent send \
     --spec "<spec.json 绝对路径>" \
     [--file "<原始业务附件绝对路径>"] \
     --message "请参照附件中的完整需求，搭建一个可测试的语音 Agent。" \
     --wait
   ```
   - 若返回 `SPEC_VALIDATION_FAILED`（退出码 `2`），按 `details[]` 中的 `[字段路径]` 报错逐条定点修复（最多修 5 次）再重提；如需离线预检且本机有 Python，也可用 `scripts/validate_requirement_spec.py`。

### 模式 C：修改 / 调优既有语音 Agent（或根据体验通话复盘优化）
1. 若不知道历史 `session_id`，先执行 `zvt agent sessions` 找到目标会话。
2. 编写**明确、可执行的调优提示词**（写清目标 `Bot ID` + 要改的具体模块 + 期望效果，避免空泛描述），示例：
   ```bash
   zvt agent send --session-id "<session_id>" --wait \
     "针对 Bot <bot_id> 做如下调整：1. 开场白缩短到 15 字以内，直接报品牌和来意；2. 客户问价格时先报活动价再追问微信号；3. 意向标签新增「需要晚点回拨」。修改后直接更新版本。"
   ```

---

## 3. 会话续聊、超时与状态处理硬规则

1. **防误建硬约束**：传入 `--session-id` 若返回 `SESSION_NOT_FOUND`、`ACCESS_DENIED` 或 `SESSION_CLOSED`（退出码 `3/4`），必须立即停止并告知原因，**严禁静默省略 `--session-id` 另建新会话**。
2. **会话忙碌**：返回 `SESSION_BUSY` 时，读取返回的 `active_turn_id` 改用 `zvt agent result` 等待，不重复提交。
3. **等待超时续查**：`zvt agent send --wait` 返回退出码 `124`（仍在 `running`）时，用 `zvt agent result --session-id <id> --turn-id <tid>` 续查，**禁止重复执行 `send`**。
4. **追问与失败**：`status = "needs_input"` 时原样转达 `question`，拿到用户答复后发回同一 `session_id`；`status = "failed"` 时展示可读 `error.message`。
5. **轮次历史查询与异常核查**：当用户需要回顾某会话最近几轮对话，或发现 `latest_turn_id` / 单轮结果与预期不符时，调用 `zvt agent turns --session-id <id> --limit <n>`（只读，按时间倒序返回 `turn_id`、`created_at`、`user_message`、`agent_message`，各自 ≤40 字）；如需某轮完整正文，再拿目标 `turn_id` 调 `zvt agent result`。若返回 `SESSION_NOT_FOUND` / `ACCESS_DENIED` / `INVALID_ARGUMENT`，直接如实转达错误码，不误判为空会话。

---

## 4. 打开详情页（60 秒免登链接）与发布审核红线

### 4.1 60 秒授权链接三级打开策略
搭建或调优成功后，执行 `zvt open-link --bot-id <bot_id>` 获取 60 秒单次免登链接，按以下顺序打开：
1. **优先**：若当前工具环境支持直接打开**常规内置浏览器网页 Tab（带地址栏、支持同域 Cookie 持久化）**，直接打开该链接完成静默登录；
2. **禁止**：严禁使用隔离预览容器（如 `artifact-preview` / `preview`）打开登录链接；
3. **降级**：若禁止自动打开常规网页 Tab，在回复中输出标准 Markdown 超链接供用户点击打开（核销后种下同域持久 Cookie，后续同域免登）。

### 4.2 发布审核红线与体验衔接
- **体验衔接**：搭建完成后主动提示用户「可以直接让我拨打一通体验电话到你绑定的手机号试听效果」，用户同意后转入 [`zhivita-voice-agent-trial-call`](../zhivita-voice-agent-trial-call/SKILL.md)。
- **发布审核红线**：体验通话使用最新编辑版本、不以发布为前提；但**正式批量外呼必须先在详情页点击「提交发布」并经平台人工审核通过**。处于 `审核中` 时配置锁定，修改前须先在详情页 `撤回审核`。严禁宣称「免审直发 / 提交即已上线」。

---

## 5. 输出契约与自检出口

每次完成搭建或调优，回复固定包含：**执行结论**、`session_id`、`Bot ID`、**详情页入口与下一步建议（体验通话 / 提交发布）**。

回复前逐条核验（全部为 `True`）：
- [ ] 专业定制时是否先读取了 `references/outbound-requirement-authoring.md`、通过了 6 类 Schema 校验，且未把附件写入 JSON？
- [ ] 调用 `zvt agent send` 时是否使用了对应的极速/专业/调优提示词，且在传错 `session_id` 时未静默新建会话？
- [ ] 打开详情页是否走 `zvt open-link` 60 秒链接且**未调用** `artifact-preview` / `preview` 隔离容器？
- [ ] 是否未宣称「免审直发 / 提交即已上线」，且未暴露内部工程术语？
