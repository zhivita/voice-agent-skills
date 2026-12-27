---
name: zhivita-voice-agent-auth-cli
description: "ZhiVita Voice Agent 本地授权与 CLI 版本管理：负责检查本机 Node.js 与 zvt/zhivita CLI 安装状态、按操作系统自动引导安装 Node.js（Windows winget / macOS brew 或官网安装包）并通过 npm 全局安装 @zhivita/cli、引导官网注册并获取 API Key for Agent、主动询问并唤起本地图形化授权页（zvt auth login --gui）、配置后执行鉴权验证（zvt auth status）、退出登录（zvt auth logout）、环境自检（zvt doctor）以及云端版本硬拦截时的升级（zvt upgrade / npm 更新）。当用户未安装 zvt、未安装 Node.js、未登录、密钥失效、收到 CLI_UPGRADE_REQUIRED、或主动要求配置/更换/排查本地 CLI 与授权时触发；不负责编写外呼需求或发起体验通话。"
---

# ZhiVita Voice Agent — 本地授权与 CLI 版本管理

## 1. 环境与登录态探测

执行任何云端业务操作前，先运行两条只读命令确认就绪状态：
```bash
zvt version
zvt auth status
```

| 探测结果 | 处理路径 |
| --- | --- |
| `zvt` 命令不存在（未安装） | 执行第 2 节（检测 Node.js 并通过 npm 全局安装） |
| 退出码 `3` 且错误码 `CLI_UPGRADE_REQUIRED` | 执行第 5 节（版本升级） |
| 退出码 `3` 且 `authenticated: false`（未登录或密钥失效） | 执行第 3 节（注册与本地 GUI 授权） |
| 退出码 `0` 且 `authenticated: true` | 已就绪，直接衔接业务 Skill（`zhivita-voice-agent-builder` 或 `zhivita-voice-agent-trial-call`） |
| 网络异常 / 凭据库异常 | 执行第 4 节（`zvt doctor` 诊断） |

---

## 2. 环境准备与 CLI 安装（纯 Node.js npm 包，跨平台免证书）

### 2.1 检测 Node.js 环境（要求 Node.js ≥ 18）
先运行：
```bash
node -v
npm -v
```
若未安装 Node.js 或主版本低于 `18`，按用户当前操作系统引导或经用户确认后执行对应安装方式：

- **Windows 10 / 11（PowerShell，使用系统自带 `winget`）**：
  ```powershell
  winget install OpenJS.NodeJS.LTS --accept-package-agreements --accept-source-agreements
  ```
  > 提示用户：安装过程中 Windows 会弹出一次系统权限确认框，点击「是」即可；安装完成后刷新当前会话 `PATH`（或重开终端）再验证 `node -v`。
- **macOS**：
  - 已安装 Homebrew：执行 `brew install node`；
  - 未安装 Homebrew：引导前往 Node.js 官网下载官方 `.pkg` 安装包（https://nodejs.org/）双击安装，或使用 `fnm` / `nvm` 安装 LTS 版本。
- **Linux**：通过发行版包管理器或 `nvm` / `fnm` 安装 Node.js LTS（≥ 18）。

### 2.2 全局安装 `zvt` CLI（同时提供 `zhivita` 别名）
确认 `node -v` 与 `npm -v` 正常后，执行安装（默认附带国内镜像加速，避免连官方源超时）：
```bash
npm install -g @zhivita/cli --registry=https://registry.npmmirror.com
```
> 若企业内网使用自有私有源，可改用对应 `--registry` 地址或官方源 `npm install -g @zhivita/cli`。

安装完成后运行 `zvt version` 确认输出版本号，再进入第 3 节。

---

## 3. 注册引导与本地 GUI 授权闭环

### 3.1 新用户注册（如用户尚未注册 ZhiVita 账号）
引导用户打开 ZhiVita Voice Agent 官网/登录页，使用手机号验证码或微信扫码完成注册（首次注册自动创建企业并发放体验话费与积分）；注册完成后直接回到对话继续，无需重装 CLI。

### 3.2 本地 GUI 授权四步闭环（核心流程）
1. **主动询问用户确认**：用简洁的业务语言说明配置后的效果（不堆砌技术术语，不让用户去终端手敲命令）：
   > 「绑定你的 ZhiVita 专属密钥后，我就能直接帮你搭建、测试并一键电话试听语音 Agent。需要我现在帮你打开授权配置页面吗？」
2. **确认后拉起本地 GUI 配置页**：执行以下命令（自动在浏览器打开本机页面并输出 `http://127.0.0.1:<port>/`）：
   ```bash
   zvt auth login --gui
   ```
   告知用户按页面内的两步图文指引（支持点击放大查看大图），去控制台「开放平台 → API KEY → API Key for Agent」新建并复制一次性密钥，粘贴到页面输入框点击 **「确认并完成配置」**；看到完成页后回到对话告知一声（例如回复「我已经配置好了」）。
3. **配置完成后必做鉴权验证**：用户回复已配置完成（或 CLI 返回退出码 `0`）后，**必须立即执行验证**：
   ```bash
   zvt auth status
   ```
4. **反馈结果并无缝衔接后续任务**：
   - 验证通过（`authenticated: true`）：明确告知授权已生效（展示绑定用户名、企业与脱敏手机号），立刻无缝引导进入 [`zhivita-voice-agent-builder`](../zhivita-voice-agent-builder/SKILL.md)（询问想搭建什么业务场景的语音 Agent）或恢复用户原本的任务；
   - 验证未通过（`authenticated: false` 或退出码 `3`）：用通俗语言说明原因（如密钥填错或子账号被停用），询问是否重新打开授权页面再次绑定。

### 3.3 凭据安全硬规则
- 凭据仅存入操作系统原生凭据库（macOS Keychain / Windows DPAPI / Linux Secret Service），严禁明文落盘。
- **严禁**要求用户在聊天框明文粘贴保存 API Key；**严禁**发送离线 `file://` 页面；**严禁**尝试自动改写桌面端 MCP 配置。
- 用户要求退出或解绑本机账号时，执行 `zvt auth logout` 清理凭据。

---

## 4. 环境自检（`zvt doctor`）

遇到网络超时、凭据库报错或无法判断问题根因时，执行：
```bash
zvt doctor
```
按返回的 `checks[]`（`keyring` / `cloud_health` / `auth_verify`）逐项向用户解释原因并给出直接修复动作。

---

## 5. CLI 版本管理与硬拦截升级

每次请求都会携带 `X-ZVT-CLI-Version` 请求头。若云端返回 `CLI_UPGRADE_REQUIRED`（HTTP `426` / CLI 退出码 `3`），或用户主动要求更新版本：
1. 查看当前版本：`zvt version`；
2. 执行升级（优先 `zvt upgrade`，或直接通过 npm 更新至最新版）：
   ```bash
   npm install -g @zhivita/cli@latest --registry=https://registry.npmmirror.com
   ```
3. 升级完成后执行 `zvt version` 确认新版本号，再重试被拦截的业务命令。

---

## 6. 自检出口

回复前逐条核验（全部为 `True`）：
- [ ] 未安装 `zvt` 时，是否先检测了 `node -v` / `npm -v`（≥ 18），缺失时按系统引导安装 Node.js，再执行 `npm install -g @zhivita/cli`？
- [ ] 未登录时是否先主动询问用户确认，再执行 `zvt auth login --gui` 拉起本地授权页？
- [ ] 用户告知配置完成后，是否执行了 `zvt auth status` 验证登录态，并在通过后主动衔接后续业务？
- [ ] 全程是否未要求用户在聊天框明文粘贴密钥、未发送离线 `file://` 链接、未尝试自动安装 MCP？
