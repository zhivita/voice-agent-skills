---
name: zhivita-voice-agent-auth-cli
version: "1.0.5"
last_updated: "2026-12-30"
description: "ZhiVita Voice Agent 本地授权、CLI 与 Skill 版本管理（支撑话术、语音 Agent、语音智能体全流程接入）：负责检查本机 Node.js 与 zvt/zhivita CLI 安装状态、按操作系统引导安装 Node.js 并通过 npm 全局安装 @zhivita/cli、安装/授权后衔接简短能力介绍、引导官网注册并获取 API Key for Agent、主动询问并唤起本地图形化授权页（zvt auth login --gui）、配置后执行鉴权验证（zvt auth status）、退出登录（zvt auth logout）、环境自检（zvt doctor），以及 CLI 版本升级（zvt upgrade）和 Skill 套件自身的轻量版本检查与 GitHub 更新。当用户未安装 zvt、未登录、密钥失效、收到 CLI_UPGRADE_REQUIRED、询问当前版本/检查更新，或主动要求配置/升级本地 CLI 与 Skill 时触发。"
---

# ZhiVita Voice Agent — 本地授权、CLI 与 Skill 版本管理

> **Skill 版本**：`v1.0.5` ｜ **最近更新**：`2026-12-30`（UTC+8） ｜ **官方 GitHub 仓库**：https://github.com/zhivita/voice-agent-skills

## 1. 环境与登录态探测

执行任何云端业务操作前，先运行两条只读命令确认就绪状态：
```bash
zvt version
zvt auth status
```

| 探测结果 | 处理路径 |
| --- | --- |
| `zvt` 命令不存在（未安装） | 执行第 2 节（检测 Node.js 并通过 npm 全局安装 `@zhivita/cli`） |
| 退出码 `3` 且错误码 `CLI_UPGRADE_REQUIRED` | 执行第 5 节（版本升级） |
| 退出码 `3` 且 `authenticated: false`（未登录或密钥失效） | 执行第 3 节（注册与本地 GUI 授权） |
| 退出码 `0` 且 `authenticated: true` | 已就绪；若用户刚完成安装，先按 [`zhivita-voice-agent-startup`](../zhivita-voice-agent-startup/SKILL.md) 做简短能力介绍，否则直接衔接用户请求的业务 Skill |
| 网络异常 / 凭据库异常 | 执行第 4 节（`zvt doctor` 诊断） |

---

## 2. 环境准备与 CLI npm 安装（跨平台免证书）

### 2.1 检测 Node.js 环境（要求 Node.js ≥ 18）
```bash
node -v
npm -v
```
若未安装 Node.js 或主版本低于 `18`，按操作系统引导或经用户确认后执行官方安装：
- **Windows 10 / 11（PowerShell，系统自带 `winget`）**：
  ```powershell
  winget install OpenJS.NodeJS.LTS --accept-package-agreements --accept-source-agreements
  ```
  > 提示用户：安装时 Windows 会弹出一次系统权限确认框，点击「是」即可；装完刷新当前终端 `PATH`（或重开终端）再验证 `node -v`。
- **macOS**：已装 Homebrew 执行 `brew install node`；未装 Homebrew 引导下载官网安装包（https://nodejs.org/）或使用 `fnm` / `nvm` 安装 LTS。
- **Linux**：通过包管理器或 `nvm` / `fnm` 安装 Node.js LTS（≥ 18）。

### 2.2 通过 npm 全局安装 `zvt` CLI（同时注册 `zhivita` 别名）
确认 `node -v` 与 `npm -v` 就绪后执行（默认附带国内镜像加速，避免官方源超时）：
```bash
npm install -g @zhivita/cli --registry=https://registry.npmmirror.com
```
> 若企业使用自有私有源，可替换为对应 `--registry` 或官方源 `npm install -g @zhivita/cli`。

安装完成后运行 `zvt version` 确认版本号。**若本轮是首次安装完成，先向用户做一段简短能力介绍**（说明支持 Bot 新建、调整、批量模拟测试、通话记录查询、Badcase 修复、让 Agent 提交发布审核，以及获取详情页卡片做侧边栏文本/在线语音测试，见 [`zhivita-voice-agent-startup`](../zhivita-voice-agent-startup/SKILL.md) §1），再紧接进入第 3 节完成授权。

---

## 3. 注册引导与本地 GUI 授权闭环

### 3.1 新用户注册（如用户尚未注册 ZhiVita 账号）
引导打开 ZhiVita Voice Agent 官网/控制台登录页（`https://voiceagent.zhivita.com`），使用手机号验证码或微信扫码注册（首次注册自动建企业并发放体验话费与积分）；注册完成后直接回对话继续，无需重装 CLI。

### 3.2 本地 GUI 授权四步闭环
1. **主动询问用户确认**：用简洁业务语言说明绑定效果（不让用户去终端手敲命令）：
   > 「绑定你的 ZhiVita 专属密钥后，我就能直接帮你新建、模拟测试、一键电话试听并调优语音 Agent。需要我现在帮你打开授权配置页面吗？」
2. **确认后拉起本地 GUI 配置页**：执行以下命令（自动在浏览器打开本机页面并输出 `http://127.0.0.1:<port>/`）：
   ```bash
   zvt auth login --gui
   ```
   提示用户按页面两步图文指引（可点击放大看大图），在控制台（`https://voiceagent.zhivita.com`）「开放平台 → API KEY → API Key for Agent」新建并复制一次性密钥，粘贴后点击 **「确认并完成配置」**，看到完成页后回对话说一声（如「我已经配置好了」）。
3. **配置完成后必做鉴权验证**：用户告知配置完成后，**必须立即执行验证**：
   ```bash
   zvt auth status
   ```
4. **反馈结果并给出双路径推荐**：
   - 验证通过（`authenticated: true`）：告知授权已生效（展示绑定用户名、企业与脱敏手机号）；若此前尚未介绍过核心能力与推荐流程，简短给出 **「快速体验（创建体验 Bot → 通话试听 → 查通话记录）」** 与 **「生产落地（填完整需求模板 → 生成 Bot → 跑一批模拟测试 → 通话试听 → 让 Agent 提交发布审核）」** 两条路径供用户选择，随后无缝转入 [`zhivita-voice-agent-builder`](../zhivita-voice-agent-builder/SKILL.md) 或恢复原任务。
   - 验证未通过（`authenticated: false` 或退出码 `3`）：通俗说明原因，询问是否重新拉起授权页再次绑定。

### 3.3 凭据安全硬规则
- 凭据仅存入操作系统原生凭据库（macOS Keychain / Windows DPAPI / Linux Secret Service），严禁明文落盘。
- **严禁**要求用户在聊天框明文粘贴保存 API Key；授权绑定环节**严禁**发送离线 `file://` 静态页面替代 `zvt auth login --gui`；**严禁**尝试自动改写桌面端 MCP 配置。
- 用户要求退出或解绑本机账号时，执行 `zvt auth logout`。

---

## 4. 环境自检、CLI 升级与 Skill 轻量检查更新机制

### 4.1 环境自检（`zvt doctor`）
遇网络或凭据库报错时运行 `zvt doctor`，按 `checks[]`（`keyring` / `cloud_health` / `auth_verify`）逐项说明并给修复动作。

### 4.2 CLI 版本升级（`zvt upgrade`）
收到云端 `CLI_UPGRADE_REQUIRED`（HTTP `426` / 退出码 `3`）或用户要求升级 CLI 时，执行 `zvt upgrade` 或：
```bash
npm install -g @zhivita/cli@latest --registry=https://registry.npmmirror.com
```
升级后执行 `zvt version` 核实新版本并重试原命令。

### 4.3 Skill 套件版本检查与轻量升级机制
现阶段 Skill 迭代较频繁，官方唯一更新源为 GitHub 仓库：**https://github.com/zhivita/voice-agent-skills**

1. **查看本地已装版本**：直接读取本文件（或同套件任一 `SKILL.md`）顶部的 `version`（当前 `1.0.5`）与 `last_updated`（`2026-12-30`）。
2. **检查线上最新版本（短超时非阻塞）**：
   - **触发时机**：用户询问版本或要求「检查更新 / 升级 Skill」时必查；新会话首次冷启动或发现本地规则与云端响应不一致时可顺带静默检查（**超时 ≤ 3 秒，网络不可达时静默跳过，绝不阻塞主业务**）。
   - **检查命令**：拉取线上清单中的 `metadata.version` 与本地 `version` 比对：
     ```bash
     curl -fsSL --max-time 3 https://raw.githubusercontent.com/zhivita/voice-agent-skills/main/.claude-plugin/marketplace.json
     ```
     （若 `raw.githubusercontent.com` 受限，也可调用 `curl -fsSL --max-time 3 https://api.github.com/repos/zhivita/voice-agent-skills/contents/.claude-plugin/marketplace.json` 或对本地 git 克隆目录执行 `git fetch --dry-run`。）
3. **执行轻量更新**：当线上版本高于本地 `version`（或用户明确要求更新至最新）时，向用户告知「本地版本 → 线上最新版本」并附上官方仓库链接 https://github.com/zhivita/voice-agent-skills ，经用户确认后执行对应一键覆盖更新：
   - **通过 `npx skills` 安装的环境（推荐通用方式）**：
     ```bash
     npx skills add https://github.com/zhivita/voice-agent-skills
     ```
   - **通过 `git clone` 安装的目录**：进入对应本地仓库目录执行 `git pull origin main`。

---

## 5. 自检出口

回复前逐条核验（全部为 `True`）：
- [ ] 未安装 `zvt` 时，是否先检测 `node -v` / `npm -v`（≥ 18），缺失时按系统引导安装 Node.js，再执行 `npm install -g @zhivita/cli`？
- [ ] 首次安装完成或授权验证通过后，是否已优先向用户做简短能力介绍并给出「快速体验 / 生产落地」推荐路径？
- [ ] 未登录时是否先主动询问确认再执行 `zvt auth login --gui`，且在用户配置完成后执行了 `zvt auth status` 验证？
- [ ] 全程是否未要求用户在聊天框明文贴密钥、未发离线 `file://` 页面、未尝试自动安装 MCP？
- [ ] 当涉及版本查询或检查更新时，是否准确报告了当前 Skill `version` / `last_updated` 及官方 GitHub 地址 `https://github.com/zhivita/voice-agent-skills`（远端检查超时不阻塞业务）？
