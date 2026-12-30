---
name: zhivita-voice-agent-builder
version: "1.0.5"
last_updated: "2026-12-30"
description: "ZhiVita Voice Agent 全生命周期任务执行（搭建/调整话术、语音 Agent、语音智能体，以及批量模拟测试、通话记录分析、Badcase 修复、提交发布审核与侧边栏详情页链接）：凡用户要求搭建/修改话术（外呼话术/电话话术）、新建/修改语音 Agent、搭建/调整语音智能体（Bot）、构建测试集对 Bot 做批量模拟测试、按通话记录 ID 排查问题通话、修复 Badcase、提交发布审核或调用 open-link 打开侧边栏详情页（首次使用在内置浏览器登录后，直接在侧边栏以登录身份查看 Bot 配置、文本测试与语音通话测试）时一律走本 Skill。真机电话试听走 zhivita-voice-agent-trial-call。"
---

# ZhiVita Voice Agent — 新建、模拟测试、Badcase 修复与详情页协同

> **Skill 版本**：`v1.0.5` ｜ **最近更新**：`2026-12-30`（UTC+8） ｜ **官方仓库与检查更新**：https://github.com/zhivita/voice-agent-skills （更新机制见 [`zhivita-voice-agent-auth-cli`](../zhivita-voice-agent-auth-cli/SKILL.md) §4.3）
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
3. **查看通话记录**：挂机后执行 `zvt call-record --call-id <call_id> --wait` 查看录音、转写与意向抽取。

### 流程 B：生产工作场景（正式业务投产，5 步高可靠闭环）
1. **基于需求模板填写完整内容**：先读取 [`references/outbound-requirement-authoring.md`](references/outbound-requirement-authoring.md) 并结合第 3 节完整需求结构引导用户补齐业务细节——**明确告知用户：流程、红线、异议口径、意向判据和变量写得越完整，生成的 Bot 越可靠**；
2. **生成生产级 Bot**：校验 `agent_requirement_spec.json` 无误后，用「模板 2」连同业务附件提交云端生成 Bot；
3. **做一批 Bot 模拟测试与调优**：用「模板 4」让云端 Agent 构建多路径测试集对 Bot 跑一轮模拟测试验证；若发现未达预期或 Badcase，用「模板 3 / 模板 6」在同会话内迭代修复直至测试通过；
4. **真机通话试听**：测试优化通过后，转入 [`zhivita-voice-agent-trial-call`](../zhivita-voice-agent-trial-call/SKILL.md) 执行 `zvt trial-call` 真机确认音色、语速与打断体感；
5. **提交发布上线**：试听满意并经用户明确确认后，用「模板 7」把发布需求直接发给云端 Agent，由云端 Agent 自动补齐全部固定话术音频并提交至平台人工审核。

---

## 3. 生产工作场景：完整外呼需求结构模板（`agent_requirement_spec.json`）

> 字段级业务作用与禁止项详见 [`references/outbound-requirement-authoring.md`](references/outbound-requirement-authoring.md)；仓库 `examples/` 下亦提供汽车保养、教培回访、零售调研 3 份完整可运行样例。**注意：原始参考文档/FAQ 附件严禁写入 JSON，统一用 `--file` 独立透传。**

```json
{
  "schemaVersion": "1.0",
  "basicInfo": {
    "industry": "教育培训",
    "sceneType": "线索清洗",
    "background": "青苗少儿编程课程顾问，致电刚领完免费体验课资料包的家长，确认孩子年龄段并邀约周末线上 1 对 1 试听课时段。",
    "goal": "确认孩子当前年级并敲定本周六或周日的线上试听课具体时段，家长明确给出时段即算达成；次要目标为确认是否添加助教微信收课前链接。"
  },
  "businessRequirements": {
    "flow": "1. 开场自报青苗编程课程顾问身份，核对家长称呼与刚领取的体验课权益。\n2. 询问孩子目前几年级及此前是否接触过编程，匹配对应难度班型。\n3. 介绍 40 分钟免费线上真人试听课亮点，邀约本周六或周日上午/下午时段。\n4. 若家长顾虑时间不确定或问后续收费，按口径简明解答并引导先预约免费试听或加微信发课表。\n5. 复述确认的试听时段与课前提醒事项，礼貌收尾。",
    "rulesAndSpecial": "1. 合规红线：严禁承诺保过竞赛奖项，严禁虚构限时涨价逼单。\n2. 拒绝退出：家长明确表示不需要时，最多礼貌补充一次免费测评权益；二次拒绝立即致歉挂断。\n3. 特殊语境：家长开会/开车忙碌时立即致歉并询问方便回电时段后挂断；质疑号码来源时说明因刚在活动页领取编程资料包而做课前确认；无应答最多追问 2 次后礼貌挂断；要求转人工时记录诉求告知专属班主任回电。\n4. 能力边界：具体长期课包折扣以试听后测评方案为准，通话中不编造具体底价。",
    "knowledge": "1. 问：试听课收费吗？答：首节 40 分钟 1 对 1 真人在线试听完全免费，不绑卡不扣费。\n2. 问：用平板能上课吗？答：支持电脑或 iPad 上课，课前助教会协助调试好环境。",
    "expression": {
      "personaTone": "亲切顾问",
      "proactiveLevel": "适度引导",
      "extraTone": "尊称家长为「您」，语速适中自然，每轮只问一个核心问题，避免长篇背诵"
    }
  },
  "callbackRequirements": {
    "intentTags": [
      { "label": "A(高意向)", "condition": "家长明确同意参加试听课并确认了具体日期或上下午时段" },
      { "label": "B(中意向)", "condition": "家长有试听兴趣或同意加微信看课表，但具体上课时间待定" },
      { "label": "C(无意向)", "condition": "家长明确拒绝试听、孩子年龄不符或要求不再致电" },
      { "label": "D(未接通)", "condition": "无人接听、忙音、拒接或线路未接通" },
      { "label": "E(停机空号)", "condition": "空号、停机、关机或号码状态异常" },
      { "label": "F(语音助手)", "condition": "命中运营商秘书台、来电提醒或AI代接语音信箱" }
    ],
    "presetVariables": [
      { "name": "家长称呼", "desc": "外呼名单中的家长姓氏称呼，用于开场白核身", "example": "王女士" },
      { "name": "领取渠道", "desc": "家长领取资料包的活动名称，用于说明来电事由", "example": "少儿逻辑思维体验营" }
    ],
    "extractVariables": [
      { "name": "孩子年级", "desc": "通话中家长透露的孩子当前年龄或就读年级，未提及留空" },
      { "name": "预约试听时段", "desc": "家长明确确认的试听日期与具体时段，未确认留空" },
      { "name": "未预约原因", "desc": "家长未确认试听时的核心顾虑或期望回电时间，无则留空" }
    ]
  }
}
```

---

## 4. 七大核心场景：向云端 Agent 发起请求的提示词模板（`zvt agent send`）

### 模板 1：创建体验 Bot（体验流程第 1 步，一句话免确认直建）
```bash
zvt agent send --wait \
  "【业务需求】汽车品牌售后服务中心致电满 6 个月未保养的老车主，提醒常规保养并邀约本周末到店时段，老车主享免费全车检测。请参照以上业务要求，自行补足业务细节，快速搭建一个可直接体验的语音 Agent，过程中无需向我确认，直接完成搭建并返回 Bot ID。"
```

### 模板 2：创建生产级 Bot（生产流程第 2 步，结构化需求 + 可选附件）
`zvt agent send --spec` 内置 6 类 Schema + 3 项唯一性校验（若报 `SPEC_VALIDATION_FAILED` 退出码 `2`，按 `[字段路径]` 定点修复后再提）：
```bash
zvt agent send \
  --spec "<spec.json 绝对路径>" \
  [--file "<产品手册或FAQ附件绝对路径>"] \
  --message "请参照附件中的完整需求，搭建一个可测试的语音 Agent。" \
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
> 注：刚通过本机 `zvt trial-call` 打完的试听电话，优先直接用 `zvt call-record --call-id <call_id> --wait` 秒级拉取；若用户给出任意测试/外呼 `通话记录 ID` 要求查详情或排查为什么效果不好，使用本模板交云端 Agent 深度分析：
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
> **本地可视化单通复盘单输出**：模板 5（单通深度诊断）或模板 6（Badcase 修复前后验证）拿到云端返回结论后，可复用 [`zhivita-voice-agent-trial-call`](../zhivita-voice-agent-trial-call/SKILL.md) §3.1 的 `scripts/render_call_diagnosis_report.py --input call_diagnosis_<call_id>.json --output call_diagnosis_<call_id>.html` 生成本地可视化单通复盘与改前/改后对照 HTML 报告交付用户。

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

每次回复固定包含：**执行结论**、**关键标识（`session_id` / `Bot ID` / `通话记录 ID`）**、**按当前所处流程（体验流程 / 生产流程）推荐的下一步动作**。

回复前逐条核验（全部为 `True`）：
- [ ] 是否准确区分了「Bot 模拟测试（构建测试集跑验证）」与「通话试听（`zvt trial-call` 打手机）」，未将两者混淆？
- [ ] 生产场景新建时是否引导用户按完整需求模板填写（提示越完整越可靠）、通过了 6 类校验且未将附件写入 JSON？
- [ ] 调整 Bot、模拟测试、查问题通话或修 Badcase 时，是否在请求中明确携带了 `Bot ID` / `通话记录 ID`（缺失时先向用户确认或从会话上下文提取）并套用了对应场景提示词模板？
- [ ] 提交发布时是否已获用户明确指令并采用「模板 7」发给云端 Agent 执行（未要求用户手动找按钮，也未擅自提审或宣称「免审直发」）？
- [ ] 打开详情页是否走 `zvt open-link` 生成侧边栏链接、明确说明首次使用需在内置浏览器登录（之后可在侧边栏直接以登录身份查看 Bot 和做测试，未误称为“免登链接”，禁用 `preview` 隔离容器），且未暴露内部工程代号？
