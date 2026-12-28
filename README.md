<div align="center">

<img alt="ZhiVita Voice Agent Skills" src="./assets/hero-light.svg" width="100%" />

<p>
  <a href="./examples/README.md">场景样例</a> · <a href="./CHANGELOG.md">更新日志</a> · <a href="https://www.npmjs.com/package/@zhivita/cli">@zhivita/cli</a>
</p>

</div>

---

<p align="center">
  <img alt="ZhiVita Voice Agent Use Case — 30s Loop" src="./assets/usecase-light.svg" width="100%" />
</p>

> **20 秒真实体验链路**：在 Claude Code / Cursor / Codex / Antigravity 里输入一句业务需求 → 自动搭建语音 Agent → `zvt trial-call` 免短信直呼你的手机试听 → 挂机自动拉取录音、转写、意向判定与变量抽取 → 继续对话微调话术。

---

## 为什么用这套 Skills

- **零表单极速起盘**：一句话就能出可真机拨打的语音 Agent；复杂业务也支持结构化 `agent_requirement_spec.json` + 附件透传。
- **改完即打，不用等审核**：体验通话始终直连最新编辑版本，自动补齐固定话术 TTS 音频，免短信直呼绑定手机号。
- **凭据安全不落明文**：本地 `zvt auth login --gui` 浏览器弹窗配置，密钥写入系统原生凭据库（macOS Keychain / Windows DPAPI / Linux Secret Service）。
- **四层按需加载架构**：1 个总览路由 Skill + 3 个专项 Skill，不污染上下文窗口。

---

## 工作流一览

```mermaid
flowchart LR
    A["① 安装与授权<br/>zvt auth login --gui"] --> B["② 搭建 / 调优<br/>zvt agent send --wait"]
    B --> C["③ 真机试听<br/>zvt trial-call"]
    C --> D["④ 挂机复盘<br/>zvt call-record --wait"]
    D -->|继续优化| B
    D -->|测试满意| E["⑤ 详情页提交发布<br/>zvt open-link（人工审核上线）"]
```

---

## 30 秒快速安装

### 1. 安装 Skill 套件

**方式 A：通过 Skills CLI 一键安装（通用：Cursor / Codex / Antigravity / Claude Code）**

```bash
npx skills add https://github.com/zhivita/voice-agent-skills
```

**方式 B：Claude Code 插件市场一键安装**

```text
/plugin marketplace add zhivita/voice-agent-skills
/plugin install zhivita-voice-agent@zhivita-voice-agent-skills
```

**方式 C：手动克隆**

```bash
git clone https://github.com/zhivita/voice-agent-skills.git
# 将 skills/ 下的 4 个目录复制或软链到你的 Agent skills 目录（如 .agents/skills/）
```

### 2. 安装配套 CLI（Node.js ≥ 18）

```bash
npm install -g @zhivita/cli --registry=https://registry.npmmirror.com
```

> 海外网络或企业私有源可直接使用 `npm install -g @zhivita/cli`。

### 3. 浏览器一键授权

```bash
zvt auth login --gui
zvt auth status
```

---

## 装完后直接这样说（Prompt 示例）

| 你想做什么 | 直接发给 AI 助手 |
| --- | --- |
| **首次上手** | `帮我检查 ZhiVita 环境并完成授权` |
| **一句话极速搭建** | `帮我建一个汽车售后保养邀约外呼语音 Agent，邀请满 6 个月的老车主周末到店，做完打给我试听` |
| **专业定制** | `参考 examples/auto-maintenance-invite.json 和我的产品手册，定制一个外呼语音 Agent` |
| **挂机复盘并优化** | `帮我拉一下刚才那通体验电话的转写和意向判定，把开场白缩到 15 字以内再测一通` |
| **进网页提交发布** | `给我打开这个语音 Agent 的详情页，我要提交发布审核` |

---

## 套件结构与职责分工

```text
voice-agent-skills/
├── .claude-plugin/
│   └── marketplace.json                           # Claude Code 插件市场声明
├── .github/workflows/
│   └── validate.yml                               # 自动校验 SKILL.md 与示例 JSON Schema
├── assets/                                        # 官网同源晴空光学矢量资产（Logo / Hero / Use-Case）
├── examples/                                      # 3 个可直接复用的真实外呼场景样例
│   ├── auto-maintenance-invite.json               # 汽车出行 · 保养到店邀约
│   ├── edu-trial-class-followup.json              # 教育培训 · 体验课线索回访
│   └── retail-nps-survey.json                     # 零售电商 · 售后满意度调研
└── skills/
    ├── zhivita-voice-agent-startup/               # 总览与快速起步（入口路由）
    ├── zhivita-voice-agent-auth-cli/              # 本地授权与 CLI 版本管理
    ├── zhivita-voice-agent-builder/               # 新建与调优（含编写指南与 Schema 校验脚本）
    └── zhivita-voice-agent-trial-call/            # 真机体验通话与挂机复盘
```

| Skill | 触发场景 | 核心能力 |
| --- | --- | --- |
| [`zhivita-voice-agent-startup`](./skills/zhivita-voice-agent-startup/SKILL.md) | 首次了解、端到端需求 | 能力介绍、四步闭环与精准路由 |
| [`zhivita-voice-agent-auth-cli`](./skills/zhivita-voice-agent-auth-cli/SKILL.md) | 未装 CLI、未登录、报错排查、版本升级 | Node.js 检测、`@zhivita/cli` 安装、`zvt auth login --gui`、`zvt doctor` |
| [`zhivita-voice-agent-builder`](./skills/zhivita-voice-agent-builder/SKILL.md) | 新建/修改语音 Agent、续聊、查历史、看详情页 | 极速/专业/调优三模式、6 类 Schema 校验、`zvt agent turns`、60s 免登详情页 |
| [`zhivita-voice-agent-trial-call`](./skills/zhivita-voice-agent-trial-call/SKILL.md) | 打体验电话、查录音转写、复盘优化 | `zvt trial-call` 最新版本直呼、`zvt call-record` 异步复盘与回流调优 |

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
