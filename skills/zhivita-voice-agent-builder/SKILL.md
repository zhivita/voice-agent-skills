---
name: zhivita-voice-agent-builder
version: "1.0.6"
last_updated: "2026-12-31"
description: "ZhiVita Voice Agent 全生命周期任务执行（搭建/调整话术、语音 Agent、语音智能体，以及批量模拟测试、通话记录分析、Badcase 修复、提交发布审核与侧边栏详情页链接）：凡用户要求搭建/修改话术（外呼话术/电话话术）、新建/修改语音 Agent、搭建/调整语音智能体（Bot）、构建测试集对 Bot 做批量模拟测试、按通话记录 ID 排查问题通话、修复 Badcase、提交发布审核或调用 open-link 打开侧边栏详情页（首次使用在内置浏览器登录后，直接在侧边栏以登录身份查看 Bot 配置、文本测试与语音通话测试）时一律走本 Skill。真机电话试听走 zhivita-voice-agent-trial-call。"
---

# ZhiVita Voice Agent — 新建、模拟测试、Badcase 修复与详情页协同

> **Skill 版本**：`v1.0.6` ｜ **最近更新**：`2026-12-31`（UTC+8） ｜ **官方仓库与检查更新**：https://github.com/zhivita/voice-agent-skills （更新机制见 [`zhivita-voice-agent-auth-cli`](../zhivita-voice-agent-auth-cli/SKILL.md) §4.3）
>
> **适用范围**：用户提出**搭建话术（外呼话术）**、**搭建语音 Agent** 或 **搭建语音智能体（Bot）** 均对应同一核心业务能力，统一走本 Skill 通过 `zvt` CLI 调度云端完成（切勿仅在对话中纯手写静态话术文本充当交付）。若本机未安装或未登录 `zvt`（`zvt auth status` 返回退出码 `3`），先执行 [`zhivita-voice-agent-auth-cli`](../zhivita-voice-agent-auth-cli/SKILL.md)。

---

## 1. 接口清单与关键概念边界

### 1.1 调用的 CLI 命令与云端接口

| 环节 | CLI 命令 | 对应云端接口 | 用途与必填标识 |
| --- | --- | --- | --- |
| 查历史会话 | `zvt agent sessions [--limit 10]` | `zvt_agent_sessions` | 续聊前列出当前子账号有权限的最近工作台会话摘要 |
| 提交云端 Agent 任务 | `zvt agent send [参数] --wait` | `zvt_agent_send` | 统一承载 **Bot 新建、Bot 调整、Bot 批量模拟测试、通话记录诊断、Badcase 修复、提交发布审核** |
| 查单轮进度/结果 | `zvt agent result --session-id <id> [--turn-id <tid>]` | `zvt_agent_result` | 等待超时后继续查轮次状态（`queued / running / needs_input / succeeded / failed`） |
| 查会话轮次历史 | `zvt agent turns --session-id <id> --limit <n>` | `zvt_agent_turns` | 只读枚举最近 `n` 轮的 `turn_id / created_at / user_message / agent_message`（各 ≤40 字） |
| 获取侧边栏详情页链接 | `zvt open-link --bot-id <id> [--tab <tab>]` | `zvt_open_link` | 生成 Bot 侧边栏详情页直达链接；首次使用在内置浏览器登录后，可在侧边栏直接以登录身份查看完整配置、维护知识库、做文本测试或语音通话测试 |

### 1.2 严格区分「Bot 模拟测试」「通话试听」与「侧边栏页面测试」
- **Bot 模拟测试（测试，本 Skill 负责）**：不打真机电话；通过 `zvt agent send` 指示云端 Agent 为指定 `Bot ID` 构建多场景测试集，对 Bot 批量跑一轮模拟对话测试并输出评估报告。
- **通话试听（试听 / 体验话术，转 [`zhivita-voice-agent-trial-call`](../zhivita-voice-agent-trial-call/SKILL.md)）**：执行 `zvt trial-call --bot-id <id>`，用最新编辑版本真实拨打当前账号绑定手机号亲耳试听（每天可用时间段 `09:00–20:00`，超出会受线路限制不可用，可改走下方 `zvt open-link` 侧边栏详情页语音通话测试）。
- **详情页侧边栏测试（本 Skill §5 负责）**：执行 `zvt open-link --bot-id <id>` 生成侧边栏详情页链接；**首次使用需在客户端内置浏览器里完成登录，登录后即可在侧边栏直接以登录身份查看 Bot 完整 6 项配置**、手动做单轮**文本测试**或用电脑麦克风做**语音通话测试**。

---

## 2. 两条推荐操作流程（按用户场景严格编排）

### 流程 A：体验功能场景（快速尝鲜，3 步闭环）
1. **创建体验 Bot**：用下方「模板 1」一句话请求云端 Agent 免确认快速生成体验 Bot，拿到 `Bot ID` 与 `session_id`；
2. **通话试听**：立即转入 [`zhivita-voice-agent-trial-call`](../zhivita-voice-agent-trial-call/SKILL.md) 执行 `zvt trial-call --bot-id <bot_id>` 拨打绑定手机试听；
3. **自动跟进与分析**：受理后立即按试听 Skill 第 3 节跟进同一通电话，默认预计 3 分钟。记录就绪即交付单通分析和 HTML 复盘单，允许页内嵌入录音，仅应明确要求单独发录音。

### 流程 B：生产工作场景（正式业务投产，5 步高可靠闭环）
1. **确认业务需求**：按第 3 节把客户描述和资料整理成 HTML《语音 Agent 需求确认单》，交给客户核对并等待回复。
2. **生成生产级 Bot**：客户确认当前版本且已要求搭建后，校验最终需求，用「模板 2」提交云端生成 Bot。
3. **做一批 Bot 模拟测试与调优**：用「模板 4」让云端 Agent 构建多路径测试集对 Bot 跑一轮模拟测试验证；若发现未达预期或 Badcase，用「模板 3 / 模板 6」在同会话内迭代修复直至测试通过；
4. **真机通话试听**：测试优化通过后，转入 [`zhivita-voice-agent-trial-call`](../zhivita-voice-agent-trial-call/SKILL.md) 执行 `zvt trial-call` 真机确认音色、语速与打断体感；
5. **提交发布上线**：试听满意并经用户明确确认后，用「模板 7」把发布需求直接发给云端 Agent，由云端 Agent 自动补齐全部固定话术音频并提交至平台人工审核。

---

## 3. 专业定制的客户确认与提交

1. 按[外呼需求编写指南](references/outbound-requirement-authoring.md)从对话、话术稿和 FAQ 提取业务事实。宿主在本地整理内部草稿 `requirement_draft.json`（结构见指南 §3）。客户只需用业务语言描述或提供资料，禁止让客户阅读、填写或确认 JSON。
2. 用[内置渲染脚本](scripts/render_requirement_report.py)生成自包含的 `requirement_confirmation_report.html`。以[内置模板](assets/agent-requirement-spec-report.template.html)为样式基准，禁止把模板样例当作客户需求。确认单展示外呼目标、流程、红线与异议处理、表达风格、意向分级、呼前预置与通话后提取变量、参考附件。
3. 回复中提供可点击的 HTML 文件，按编号列出实际待确认项和可选建议，等待客户在对话里确认或修改。无缺口时只请客户确认整单。客户修改后更新草稿、重新渲染并确认新版。文件生成失败、口径冲突未解决或客户未确认时，禁止调用 `zvt agent send` 搭建。
4. 按确认结果生成内部提交文件 `agent_requirement_spec.json`（`schemaVersion: "1.0"`），通过[本地校验](scripts/validate_requirement_spec.py)后才可用模板 2。仅将原始业务附件通过 `--file` 独立传递，确认单不上传。

---

## 4. 七大核心场景：向云端 Agent 发起请求的提示词模板（`zvt agent send`）

### 模板 1：创建体验 Bot（体验流程第 1 步，一句话免确认直建）
```bash
zvt agent send --wait \
  "【业务需求】汽车品牌售后服务中心致电满 6 个月未保养的老车主，提醒常规保养并邀约本周末到店时段，老车主享免费全车检测。请参照以上业务要求，自行补足业务细节，快速搭建一个可直接体验的语音 Agent，过程中无需向我确认，直接完成搭建并返回 Bot ID。"
```

### 模板 2：创建生产级 Bot（生产流程第 2 步，结构化需求 + 可选附件）
仅在第 3 节完成后执行。`zvt agent send --spec` 内置 6 类 Schema + 3 项唯一性校验（若报 `SPEC_VALIDATION_FAILED` 退出码 `2`，按 `[字段路径]` 定点修复后再提）：
```bash
zvt agent send \
  --spec "<agent_requirement_spec.json 绝对路径>" \
  [--file "<产品手册或FAQ附件绝对路径>"] \
  --message "请按已确认的需求搭建一个可测试的语音 Agent。" \
  --wait
```

### 模板 3：Bot 调整 / 话术与配置修改（须明确携带 `Bot ID`）
优先通过 `--session-id` 复用原会话（未知时先调 `zvt agent sessions` 查找）：
```bash
zvt agent send --session-id "<session_id>" --wait \
  "请对语音 Agent（Bot ID：<bot_id>）执行以下调整并更新版本：
1. 【修改模块】<如：开场白 / 主流程 / 异议问答 / TTS音色 / 意向标签 / 提取变量>
2. 【具体改动】<如：开场白缩短到 18 字以内；客户询问价格时先说明首节免费体验再追问方便时段；音色切换为自然亲切顾问女声>
3. 【保持不变】其余流程、合规红线与已有知识库保持不变。完成后请返回更新结果与详情页信息。"
```

### 模板 4：Bot 批量模拟测试（生产流程第 3 步：构建测试集跑一轮测试验证，须带 `Bot ID`）
当用户要求“测一下 Bot / 跑一轮模拟测试 / 验证话术逻辑”时调用（**注意：这是云端构建测试集跑模拟对话，不是 `trial-call` 打手机**）：
```bash
zvt agent send [--session-id "<session_id>"] --wait \
  "请为语音 Agent（Bot ID：<bot_id>）构建一套覆盖核心业务路径的模拟测试集，并执行一轮完整的批量模拟测试与效果评估：
1. 【测试集覆盖场景】至少包含：① 客户配合并达成目标（高意向）；② 客户提出高频异议/追问知识库后转化或待定（中意向）；③ 客户明确拒绝或要求不再致电（无意向礼貌挂断）；④ 客户正忙/开车/无应答等特殊边界场景。
2. 【输出要求】跑完本轮测试后，请汇总总用例数、通过率、意向标签与提取变量是否符合预期，并列出未通过或表现生硬的用例及优化建议。"
```

### 模板 5：通话记录深度查询与诊断（须携带 `通话记录 ID`，建议附 `Bot ID`）
> 本机试听默认走试听 Skill 第 3 节完成跟进和单通分析。对指定历史通话或需要进一步排查的问题，使用本模板，默认只返回分析和证据。
```bash
zvt agent send [--session-id "<session_id>"] --wait \
  "请查询并分析通话记录（通话记录 ID：<call_id>，关联 Bot ID：<bot_id，若已知>）：
1. 拉取该通电话的逐轮对话转写、命中意向标签、变量抽取结果与关键节点耗时；
2. 结合当前话术配置，诊断客户关注点或体验不佳的具体轮次与根因（如：话术抢话/冗长、知识未命中、意图识别偏差、意向规则误判等），并给出具体修改建议。"
```

### 模板 6：Badcase 定位与定点修复（须携带问题 `通话记录 ID` + `Bot ID` + 问题现象）
当用户反馈某通电话效果不好并要求直接修好时（若用户未给 `通话记录 ID` 或 `Bot ID`，先主动向用户索取）：
```bash
zvt agent send [--session-id "<session_id>"] --wait \
  "请针对语音 Agent（Bot ID：<bot_id>）在通话记录（通话记录 ID：<call_id>）中出现的 Badcase 完成定位、修复与回归验证：
1. 【用户反馈问题】<如：第 3 轮客户明确说正在开车不方便，机器人没有立即致歉收尾，仍在继续推销活动>
2. 【执行要求】先调取该通通话记录与当前话术/意向配置定位根因，定点修复对应提示词、规则或知识口径并导入新版本（避免破坏其他正常主流程）；
3. 【回归验证】修复后请复刻该 Badcase 对话路径跑一次模拟回归验证，确认问题已消除并返回修复前后对比。"
```
> **本地可视化单通复盘单输出**：模板 5（单通深度诊断）或模板 6（Badcase 修复前后验证）拿到云端返回结论后，可复用 [`zhivita-voice-agent-trial-call`](../zhivita-voice-agent-trial-call/SKILL.md) §3.2 的 `scripts/render_call_diagnosis_report.py --input call_diagnosis_<call_id>.json --output call_diagnosis_<call_id>.html` 生成本地可视化单通复盘与改前/改后对照 HTML 报告交付用户。

### 模板 7：提交发布审核（生产流程第 5 步，须经用户明确确认并带 `Bot ID` 独立发送）
新建和调优默认均停留在 `草稿` 状态。**仅当用户明确表达“提交发布 / 提交审核 / 可以发布了”时**，才单独发送本条提审请求交由云端 Agent 操作（自动检查补齐固定话术音频并流转至 `审核中`）：
```bash
zvt agent send [--session-id "<session_id>"] --wait \
  "请将语音 Agent（Bot ID：<bot_id>）正式提交发布审核，自动检查并补齐全部固定话术音频，提交完成后返回当前审核状态。"
```

---

## 5. 会话状态守卫、Bot 详情页卡片与发布审核红线

1. **会话续聊守卫**：传 `--session-id` 返回 `SESSION_NOT_FOUND / ACCESS_DENIED / SESSION_CLOSED` 时立即停止并如实报错，**严禁静默省略 `--session-id` 另建新会话**；返回 `SESSION_BUSY` 时按 `active_turn_id` 调 `zvt agent result` 等待；`--wait` 超时（退出码 `124`）时用 `zvt agent result` 续查，禁止重复 `send`；轮次异常时用 `zvt agent turns --session-id <id> --limit <n>` 只读核查。
2. **获取 Bot 侧边栏详情页链接（`zvt open-link` 首次内置浏览器登录与侧边栏身份复用机制）**：
   - 执行 `zvt open-link --bot-id <bot_id> [--tab <tab>]` 生成 Bot 侧边栏详情页直达链接；明确告知用户**首次使用时需要在客户端的内置浏览器中完成登录，登录一次后即可在侧边栏直接以登录身份查看该 Bot 完整 6 项配置、维护知识库，并直接进行文本测试或语音通话测试（语音测试）**；
   - **优先**用带地址栏、可持久化同域登录 Cookie 的常规内置浏览器网页 Tab 打开（不支持自动打开常规 Tab 时输出标准 Markdown 超链接供用户点击）；**严禁**使用无状态的 `artifact-preview` / `preview` 隔离预览容器，以免无法保存登录身份。
3. **发布审核标准动作与红线**：
   - 模拟测试与通话试听均使用最新编辑版本，无需先发布；
   - **标准发布动作**：正式批量外呼前，须经用户明确确认后通过 `zvt agent send`（模板 7）将提审需求发给云端 Agent 操作，等待平台人工审核通过后生效为线上版本（未获用户明确指令前严禁擅自自动提审；`审核中` 配置锁定，如需修改须先撤回审核；严禁宣称「免审直发 / 提交即已上线」）。

---

## 6. 输出契约与自检出口

需求确认阶段只交付第 3 节的确认单和确认提示，无需会话或 Bot 标识。云端执行后每次回复固定包含：**执行结论**、**关键标识（`session_id` / `Bot ID` / `通话记录 ID`）**、**按当前所处流程（体验流程 / 生产流程）推荐的下一步动作**。

回复前逐条核验（全部为 `True`）：
- [ ] 是否准确区分了「Bot 模拟测试（构建测试集跑验证）」与「通话试听（`zvt trial-call` 打手机）」，未将两者混淆？
- [ ] 专业定制是否只向客户展示 HTML 确认单，提交前已获当前版本确认、校验通过且原始附件独立传递？
- [ ] 调整 Bot、模拟测试、查问题通话或修 Badcase 时，是否在请求中明确携带了 `Bot ID` / `通话记录 ID`（缺失时先向用户确认或从会话上下文提取）并套用了对应场景提示词模板？
- [ ] 提交发布时是否已获用户明确指令并采用「模板 7」发给云端 Agent 执行（未要求用户手动找按钮，也未擅自提审或宣称「免审直发」）？
- [ ] 打开详情页是否走 `zvt open-link` 生成侧边栏链接、明确说明首次使用需在内置浏览器登录（之后可在侧边栏直接以登录身份查看 Bot 和做测试，未误称为“免登链接”，禁用 `preview` 隔离容器），且未暴露内部工程代号？
