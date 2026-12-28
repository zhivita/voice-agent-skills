<div align="center">

<a href="#1-安装"><img alt="ZhiVita Voice Agent Skills" src="./assets/hero-light.svg" width="100%" /></a>

<a href="#1-安装"><img alt="ZhiVita Voice Agent 汽车售后保养邀约示例" src="./assets/usecase-v3.svg" width="100%" /></a>

<p>
  <a href="https://aicc.zhivita.com/workbench">在线工作台</a> · <a href="#1-安装">快速安装</a> · <a href="./examples/README.md">场景样例</a> · <a href="./CHANGELOG.md">更新日志</a> · <a href="https://www.npmjs.com/package/@zhivita/cli">@zhivita/cli</a>
</p>

</div>

---

**ZhiVita Voice Agent** 让你的 AI 助手直接搭建并拨打真人级外呼语音 Agent。支持按你的业务需求自己写话术，草稿直接打到手机上试听对话，挂机自动出录音转写、意向判定与变量抽取。

不必在传统后台的表单和流程画布里来回切换——从需求对齐、文本测试、真机试听到录音复盘，全部在 Claude Code、Cursor、Codex、WorkBuddy 或 Antigravity 的同一个对话里完成。

---

## 工作流一览

<p align="center">
  <img alt="ZhiVita Voice Agent 五步使用闭环" src="./assets/workflow-v2.svg" width="100%" />
</p>

---

## 1. 安装

### 1.1 让 Agent 自己装好

把下面这段粘进你的 Agent（Claude Code / Cursor / Codex / WorkBuddy / Antigravity）：

```text
帮我装好 ZhiVita Voice Agent Skill：https://github.com/zhivita/voice-agent-skills

安装完成后，先向我介绍一下内置 CLI 的核心能力与使用方式。
```

首次使用时，Agent 会自动检测 Node.js 环境、安装 `@zhivita/cli`，并在浏览器拉起授权页绑定你的 `API Key for Agent`（尚未注册可先前往 [ZhiVita 在线工作台](https://aicc.zhivita.com/workbench) 开通）。

### 1.2 用 npx 添加 Skill

只安装 Skill 套件：

```bash
npx skills add https://github.com/zhivita/voice-agent-skills
```

> Claude Code 用户也可以直接运行 `/plugin marketplace add zhivita/voice-agent-skills` 安装插件包；如需手动安装配套 CLI（要求 Node.js ≥ 18），执行 `npm install -g @zhivita/cli --registry=https://registry.npmmirror.com`。

---

## 2. 拿第一个任务练练手

装好并完成授权后，直接用大白话告诉 Agent 你想建什么外呼机器人：

```text
帮我建一个汽车售后保养邀约外呼机器人，针对满 6 个月的老车主，建完直接打给我试听。
```

Agent 会自动生成话术、意向分级与提取变量，并通过 `zvt trial-call` 直接拨通你绑定的手机号。挂机后对它说「拉一下刚才那通电话的复盘」，就会自动取回录音转写与意向结果，不满意直接继续对话微调。

更多高频指令：

| 你想做什么 | 直接发给 AI 助手 |
| --- | --- |
| **专业定制** | `参考 examples/auto-maintenance-invite.json 和我的产品手册，定制一个外呼语音 Agent` |
| **多轮文本测试** | `对刚才搭建的 Bot 跑一轮多轮模拟文本测试，覆盖预约、问价和拒绝三种路径` |
| **换音色 / 改话术** | `把开场白缩到 15 字以内，换一个更自然的顾问女声，改完再打给我试听` |
| **提交发布上线** | `给我打开这个语音 Agent 的详情页，我要提交发布审核` |

---

## 3. 内置 Skills 与 CLI 速查

| Skill | 职责 |
| --- | --- |
| [`zhivita-voice-agent-startup`](./skills/zhivita-voice-agent-startup/SKILL.md) | 总览入口与四步闭环路由 |
| [`zhivita-voice-agent-auth-cli`](./skills/zhivita-voice-agent-auth-cli/SKILL.md) | Node.js 检测、`@zhivita/cli` 安装、GUI 授权与 `zvt doctor` 自检 |
| [`zhivita-voice-agent-builder`](./skills/zhivita-voice-agent-builder/SKILL.md) | 极速/专业搭建、6 类 Schema 校验、多轮调优与 60s 免登详情页 |
| [`zhivita-voice-agent-trial-call`](./skills/zhivita-voice-agent-trial-call/SKILL.md) | 最新草稿直呼绑定手机试听、`zvt call-record` 复盘回流调优 |

---

## 内置 CLI（`zvt` / `zhivita`）常用命令速查

```bash
# 1. 环境与授权
zvt version                                                # 查看 CLI 版本与端点
zvt auth login --gui                                       # 唤起本机浏览器授权页
zvt auth status                                            # 验证登录态与绑定手机号
zvt doctor                                                 # 凭据库 / 网络 / 鉴权自检

# 2. 搭建、续聊与详情页
zvt agent sessions --limit 10                              # 列出最近会话
zvt agent send --wait "<一句话需求>"                        # 极速搭建
zvt agent send --spec <spec.json> [--file <附件>] --wait   # 专业定制（内置 6 类校验）
zvt agent turns --session-id <sid> --limit 10              # 查看最近轮次摘要
zvt open-link --bot-id <bot_id>                            # 签发 60 秒单次免登详情页

# 3. 真机试听与复盘
zvt trial-call --bot-id <bot_id>                           # 用最新编辑版本直呼绑定手机号
zvt call-record --call-id <call_id> --wait --timeout 60    # 拉取录音、转写、意向与变量
```

---

## 安全与合规约定

- **密钥不进聊天框**：`API Key for Agent` 仅通过 `zvt auth login --gui` 写入系统凭据库，绝不要求明文粘贴到对话。
- **体验呼叫锁定本机绑定号**：`zvt trial-call` 仅免短信呼叫当前密钥绑定的子账号手机号（单号日限 10 通 / 企业日限 30 通 / 单通最长 5 分钟）。
- **正式外呼须人工审核**：体验通话无需先发布，但用于正式批量外呼前必须在详情页点击 **「提交发布」** 并通过平台人工审核。

---

## License

本项目采用 [Apache-2.0](./LICENSE) 开源协议。
