# ZhiVita Voice Agent 管理 — Skill 套件（GitHub 分发结构）

> **GitHub 仓库地址**：`https://github.com/zhivita/voice-agent-skills`  
> **npm 包地址**：`[待补充：npm 包链接，例如 https://www.npmjs.com/package/@zhivita/cli]`  
> **当前版本**：`v1.0.1`

本仓库提供 **ZhiVita Voice Agent 管理** 模块化 Skill 套件，采用「1 个总览起步 Skill + 3 个专项执行 Skill」分层路由架构，支持直接从 GitHub 一键安装或克隆使用。

---

## 仓库目录结构（标准 GitHub Skill 规范）

```text
voice-agent-skills/
├── README.md
└── skills/
    ├── zhivita-voice-agent-startup/                  # 总览与快速起步（入口路由）
    │   └── SKILL.md
    ├── zhivita-voice-agent-auth-cli/                 # 本地授权与 CLI 版本管理
    │   └── SKILL.md
    ├── zhivita-voice-agent-builder/                  # 新建与调优 Voice Agent
    │   ├── SKILL.md
    │   ├── references/
    │   │   └── outbound-requirement-authoring.md     # 外呼需求全字段业务编写指南
    │   └── scripts/
    │       └── validate_requirement_spec.py          # 可选离线 6 类 Schema 校验脚本
    └── zhivita-voice-agent-trial-call/               # 通话体验与复盘
        └── SKILL.md
```

---

## 从 GitHub 安装 Skill

### 方式一：通过 Skills CLI 一键安装（推荐）
```bash
npx skills add https://github.com/zhivita/voice-agent-skills
```

### 方式二：从 GitHub 克隆到本地 Skills 目录
```bash
git clone https://github.com/zhivita/voice-agent-skills.git
# 将仓库下的 4 个 Skill 目录复制或软链至本机 AI 助手的 skills/ 目录
```

---

## 套件能力与职责分工

| Skill 名称 | 职责定位 | 配套资源 |
| --- | --- | --- |
| **`zhivita-voice-agent-startup`** | 系统总览与起步入口：介绍 ZhiVita Voice Agent 能力、端到端四步闭环与专项 Skill 路由表 | — |
| **`zhivita-voice-agent-auth-cli`** | 本地授权与 CLI 版本管理：Node.js 环境检测与自动安装引导、npm 全局安装 `@zhivita/cli`、官网注册、主动询问唤起 `zvt auth login --gui`、`auth status` 验证、`doctor` 自检与版本升级 | — |
| **`zhivita-voice-agent-builder`** | 新建与调优 Voice Agent：极速/专业/调优三类调用提示词模板、外呼需求编写与 6 类校验、会话续聊与轮次历史查询（`turns`）、60s 详情页免登链接与发布审核红线 | `references/outbound-requirement-authoring.md`<br>`scripts/validate_requirement_spec.py` |
| **`zhivita-voice-agent-trial-call`** | 通话体验与复盘：按最新编辑版本自动补齐音频直呼绑定手机号、明确错误码转译、异步通话记录查询与复盘回流调优 | — |

---

## 配套 CLI（`zvt` / `zhivita`，纯 Node.js npm 包）

要求本机 Node.js ≥ 18（缺失时由 `zhivita-voice-agent-auth-cli` Skill 自动引导通过 Windows `winget` / macOS `brew` 或官网安装）：

```bash
npm install -g @zhivita/cli --registry=https://registry.npmmirror.com
```
