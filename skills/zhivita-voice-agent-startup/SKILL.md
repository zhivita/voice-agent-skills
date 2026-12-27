---
name: zhivita-voice-agent-startup
description: "ZhiVita Voice Agent 管理总览与快速起步入口：介绍 ZhiVita Voice Agent 的整体能力、标准使用链路，并将具体任务精准路由到对应的专项 Skill（本地授权与 CLI 管理、新建与调优 Voice Agent、通话体验与复盘）。当用户首次了解 ZhiVita Voice Agent、询问怎么开始使用、不确定下一步做什么，或发起复合型端到端需求（如“从零帮我建一个外呼机器人并打给我试听”）时触发；具体安装授权、建话术、拨打体验电话的执行细则由对应专项 Skill 承接。"
---

# ZhiVita Voice Agent 管理 — 系统总览与起步指引

## 1. ZhiVita Voice Agent 能做什么

**ZhiVita Voice Agent** 是面向企业的 AI 语音智能体构建与外呼平台。通过本地 `zvt`（别名 `zhivita`）命令行工具与云端智能体协同，你可以在对话中一站式完成：

1. **快速搭建语音 Agent**：一句话极速搭建，或通过结构化外呼需求（话术流程、表达风格、业务知识、意向标签、预置/提取变量）专业定制。
2. **随时预览与免登查看**：签发 60 秒单次免登链接，直接打开语音 Agent 详情页查看配置、维护知识库或提交发布审核。
3. **本机一键真机通话体验与复盘**：无需等待审核发布，直接用最新编辑版本自动补齐固定话术音频，免短信直呼当前账号绑定手机号试听，并拉取录音、转写、意向判定与变量抽取结果用于迭代调优。
4. **合规上线**：测试满意后在控制台提交发布，经平台人工审核通过后成为线上版本，供正式批量呼叫任务使用。

---

## 2. 专项 Skill 路由地图（按需加载）

遇到具体环节时，**必须立即读取并执行对应专项 Skill**，不要凭记忆拼凑命令或规则：

| 用户意图 / 当前阶段 | 路由目标 Skill | 核心覆盖能力 |
| --- | --- | --- |
| 未装 `zvt`、未注册账号、未登录授权、需要切换/退出、版本被拦截、环境排查 | [`zhivita-voice-agent-auth-cli`](../zhivita-voice-agent-auth-cli/SKILL.md) | Node.js 环境检测与 npm 全局安装、官网注册引导、主动询问并唤起本地 GUI 授权页、`auth status` 验证、`doctor` 自检与版本升级 |
| 新建语音 Agent、编写专业外呼需求、修改/调优既有 Agent、续聊历史会话、查询会话历史轮次、打开详情页 | [`zhivita-voice-agent-builder`](../zhivita-voice-agent-builder/SKILL.md) | 极速体验 vs 专业定制分流、外呼需求字段编写指南与 6 类 Schema 校验、调用接口与固定提示词模板、会话续聊与轮次历史核查（`turns`）、60s 详情页免登链接与发布审核红线 |
| 给自己打体验电话试听、查看刚才那通电话的录音/转写/意向/变量、根据通话结果做复盘 | [`zhivita-voice-agent-trial-call`](../zhivita-voice-agent-trial-call/SKILL.md) | `zvt trial-call` 一键外呼（最新快照 + 自动补齐音频）、明确错误码转译、`zvt call-record` 异步状态查询与复盘回流调优 |

---

## 3. 端到端标准闭环（新用户首次使用按此顺序推进）

```
① 检查环境与登录态（zhivita-voice-agent-auth-cli）
   └─ 未装 CLI → 检测 Node.js 并 npm 全局安装 → 未注册去官网注册领权益 → 主动询问唤起 GUI 授权页 → auth status 验证通过
        ↓
② 新建或调优语音 Agent（zhivita-voice-agent-builder）
   └─ 极速体验（一句话直建）或 专业定制（按指南编写 JSON 需求 + 校验提交）→ 拿到 session_id 与 Bot ID
        ↓
③ 查看详情与真机体验（zhivita-voice-agent-builder + zhivita-voice-agent-trial-call）
   └─ zvt open-link 打开详情页 / zvt trial-call 直呼绑定手机号 → 挂机后 zvt call-record 复盘 → 如需调整回到 ② 续聊
        ↓
④ 控制台提交发布
   └─ 在详情页点击「提交发布」，等待平台人工审核通过后生效为线上版本
```

---

## 4. 全局统一红线（全系列 Skill 共同遵守）

1. **先检查再执行**：任何云端业务操作前，先确认本机 `zvt` 已安装且登录态有效；未就绪时先转入 `zhivita-voice-agent-auth-cli`。
2. **凭据安全**：严禁要求用户在聊天框明文粘贴保存 API Key，严禁把离线 `file://` 页面发给用户，严禁尝试自动改写桌面端 MCP 配置。
3. **术语规范**：对外统一使用 `ZhiVita`、`ZhiVita Voice Agent`、`语音 Agent`、`API Key for Agent`；禁止暴露内部工程代号。
4. **发布合规**：严禁宣称「免审直发 / 提交即已上线」；正式外呼必须经平台人工审核通过。

---

## 5. 自检出口

回复前核验（全部为 `True`）：
- [ ] 是否已判断用户所处阶段并路由至正确的专项 Skill，而非在总览中臆造命令或参数？
- [ ] 当本机未安装或未登录 `zvt` 时，是否优先引导进入 `zhivita-voice-agent-auth-cli`？
- [ ] 回复中是否未出现任何内部工程术语，且未违背凭据安全与发布审核红线？
