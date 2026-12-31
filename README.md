<div align="center">

<a href="#1-安装"><img alt="ZhiVita Voice Agent Skills" src="./assets/hero-v12.svg" width="100%" /></a>

<a href="#1-安装"><img alt="ZhiVita Voice Agent 汽车售后保养邀约示例" src="./assets/usecase-v4.svg" width="100%" /></a>

</div>

---

**ZhiVita Voice Agent** 将需求对齐、商业级外呼话术 / 语音 Agent / 语音智能体搭建与线上录音复盘，全部收进你的本地 Agent 里完成——草稿直呼手机，即可体验像金牌顾问一样的自然倾听、随时打断与高情商对话。

不必在传统后台的表单和流程画布里来回切换，从写需求、批量模拟测试、真机试听到 Badcase 定点修复，全部在你的本地 AI Agent 对话里一气呵成。

---

### 工作流参考

<p align="center">
  <img alt="ZhiVita Voice Agent 五步使用闭环" src="./assets/workflow-v4.svg" width="100%" />
</p>

---

### 1. 安装

#### 1.1 让 Agent 自己装好（推荐）

把下面这段粘进你的 AI Agent 对话框：

```text
帮我装好 ZhiVita Voice Agent Skill：https://github.com/zhivita/voice-agent-skills

安装完成后，先向我简短介绍一下核心能力与推荐操作流程，再带我完成授权。
```

首次使用时，Agent 会自动检测环境、安装 CLI、优先向你介绍可用能力，并唤起本机浏览器图形化授权页，无需手动在终端敲命令。

#### 1.2 用 npx 添加 Skill

```bash
npx skills add https://github.com/zhivita/voice-agent-skills
```

#### 1.3 CLI npm 全局安装路径（`@zhivita/cli`）

本地配套 CLI（命令 `zvt`，别名 `zhivita`）通过 npm 分发，连接官方控制台 `https://voiceagent.zhivita.com`（要求 Node.js ≥ 18，缺失时 Agent 会自动引导安装）：

```bash
npm install -g @zhivita/cli --registry=https://registry.npmmirror.com
```

#### 1.4 检查更新与升级（当前 Skill 版本 `v1.0.6` · `2026-12-31`）

直接对你的 AI Agent 说 `帮我检查并更新 ZhiVita Voice Agent Skill 和 CLI`，或手动执行：

```bash
# 更新 Skill 套件（从官方 GitHub 仓库 https://github.com/zhivita/voice-agent-skills 拉取覆盖）
npx skills add https://github.com/zhivita/voice-agent-skills

# 更新本地 CLI
zvt upgrade
```

---

### 2. 核心能力与「模拟测试 vs 通话试听」区分

装好并完成授权后，你可以通过本地 AI Agent 直接调度以下 **7 大核心能力**：

1. **Bot 新建**：一句话快速生成体验 Bot，或在核对 HTML 需求确认单后定制生产级 Bot。
2. **Bot 调整**：针对指定 **`Bot ID`** 修改开场白、主流程、问答口径、音色、意向标签或提取变量。
3. **Bot 批量测试（模拟测试）**：针对指定 **`Bot ID`** 让云端 Agent 自动构建多路径测试集，对 Bot 跑一轮模拟对话测试与评估。
4. **通话记录查询**：自动分析体验通话，也可按通话记录 ID 复盘历史通话。
5. **Badcase 诊断与修复**：提供效果不佳的 **`通话记录 ID`**（及 **`Bot ID`**），自动调取该通对话定位根因、定点改写话术并做回归验证。
6. **提交发布审核**：测试与试听满意后，直接告诉 Agent 提交发布（提供 **`Bot ID`**），由云端 Agent 自动检查补齐固定话术音频并提交人工审核。
7. **Bot 侧边栏详情页链接（侧边栏协同）**：调用 `zvt open-link` 生成 Bot 详情页直达链接；**首次使用时在客户端内置浏览器完成登录，之后即可在侧边栏直接以登录身份查看完整配置、维护知识库、手动做文本测试或语音通话测试**。

#### 关键概念区分

| 方式 | 含义与执行机制 | 适用时机 |
| :--- | :--- | :--- |
| **Bot 模拟测试**（测试） | **不打真机电话**：让云端 Agent 构建正常、异议、拒绝、边界等多场景测试集，对 Bot 批量跑一轮对话测试验证 | 话术建好或修改后，批量验证业务流程、问答口径与意向判据 |
| **通话试听**（试听） | **触发 `zvt trial-call` 打手机**：用最新编辑版本自动补齐固定话术音频，免短信直呼当前账号绑定手机号（**每天体验话术可用时间段是 09:00–20:00，超出会受线路限制不可用**；超出时段可调用 `zvt open-link --bot-id <bot_id>` 生成链接，转为使用侧边栏详情页的语音通话测试功能；首次使用需在内置浏览器登录，登录后即可在侧边栏直接以登录身份查看 Bot 和做测试） | 亲耳确认 TTS 音色、语速停顿、随时打断与真实对话体感 |
| **侧边栏文本 / 语音通话测试** | **调用 `zvt open-link` 打开侧边栏详情页**：首次使用在内置浏览器中完成登录后，即可在侧边栏直接以登录身份查看 Bot 配置、逐句打字对话，或用电脑麦克风进行实时语音通话测试 | 边对照完整配置边单点调试，或在 `09:00–20:00` 以外时段在线体验语音对话 |

---

### 3. 推荐操作流程

#### 3.1 体验功能场景：`创建体验 Bot → 通话试听 → 自动跟进与单通分析`

适合首次快速感受外呼体感，直接发给 AI Agent：

```text
帮我快速创建一个体验用的汽车售后保养邀约 Bot：针对满 6 个月未保养的老车主，提醒常规保养并邀约本周末到店时段（老客送免费全车检测），无需向我确认细节直接建好，然后打给我手机试听。
```
> 体验通话预计 3 分钟。助手会跟进到通话结束，记录就绪后提供单通分析和 HTML 复盘单。可在页内回听，单独获取录音时请明确说明。

#### 3.2 生产工作场景

1. **核对 HTML 需求确认单**。直接描述致电对象、目标和业务规则，可附话术稿或 FAQ。助手会整理出可打开的《语音 Agent 需求确认单》，列明流程、红线、意向分级和回传信息。在对话中回复修改意见或确认整单即可。

2. **提交生成 Bot** → 3. **构建测试集跑一轮批量模拟测试并修复 Badcase** → 4. **真机通话试听确认音色与打断** → 5. **告诉 Agent 提交发布审核（由 Agent 自动补齐音频并提审）**。

---

### 4. 核心场景对话提示词示例（建议携带对应 ID）

| 核心场景 | 直接发给 AI 助手的提示词模板 / 示例 | 建议提供的关键标识 |
| :--- | :--- | :--- |
| **生产定制新建** | `帮我邀约老车主到店保养，客户拒绝就结束，记录预约时段。请结合 FAQ 整理成需求确认单，我确认后再搭建。` | 业务描述和可选附件 |
| **Bot 调整** | `帮我调整 Bot bot_1024：1. 开场白压缩到 18 字以内；2. 客户问价格时先报老客免费检测权益再问方便时段；3. 换一个干练亲切的顾问女声。` | **`Bot ID`** + 具体改动点 |
| **Bot 模拟测试** | `帮我给 Bot bot_1024 构建一套模拟测试集跑一轮测试验证，覆盖正常预约、追问价格、开车正忙和明确拒绝四类场景，输出通过率和优化建议。` | **`Bot ID`** |
| **通话试听** | `把 Bot bot_1024 打到我绑定的手机号上试听一下。` | **`Bot ID`** |
| **通话记录查询** | `帮我查一下通话记录 call_88901 的逐轮转写、命中意向和提取变量，看看为什么这通没约成功。` | **`通话记录 ID`**（可选附 `Bot ID`） |
| **Badcase 修复** | `Bot bot_1024 的通话记录 call_88901 效果不好：第 3 轮客户说正在开车，机器人没有及时致歉挂断还在继续推销。帮我查原因、修好话术并跑一次回归验证。` | **`通话记录 ID`** + **`Bot ID`** + 问题现象 |
| **提交发布审核** | `试听没问题了，帮我把 Bot bot_1024 提交发布审核。` | **`Bot ID`** |
| **打开侧边栏详情页** | `给我生成 Bot bot_1024 的侧边栏详情页链接，我要看完整配置并做语音通话测试。` | **`Bot ID`** |

---

### ZhiVita 内置 CLI 常用命令速查

```bash
# 1. 安装、环境与授权
npm install -g @zhivita/cli --registry=https://registry.npmmirror.com
zvt version                                                # 查看 CLI 版本与端点
zvt auth login --gui                                       # 唤起本机浏览器授权页
zvt auth status                                            # 验证登录态与绑定手机号
zvt doctor                                                 # 凭据库 / 网络 / 鉴权自检

# 2. 新建、调整、模拟测试、Badcase 修复与详情页
zvt agent sessions --limit 10                              # 列出最近会话
zvt agent send --wait "<请求云端 Agent 的任务提示词>"        # 体验新建 / 调整 / 模拟测试 / Badcase 修复 / 提交发布审核
zvt agent send --spec <spec.json> [--file <附件>] --wait   # 宿主内部调用，仅限需求已确认且校验通过后
zvt agent turns --session-id <sid> --limit 10              # 查看最近轮次历史
zvt open-link --bot-id <bot_id>                            # 生成 Bot 侧边栏详情页链接（首次在内置浏览器登录后，侧边栏直接以登录身份查看与测试）

# 3. 真机通话试听与试听记录查询
zvt trial-call --bot-id <bot_id>                           # 用最新编辑版本直呼绑定手机号试听
python3 skills/zhivita-voice-agent-trial-call/scripts/follow_trial_call.py --call-id <call_id> --bot-id <bot_id>  # 内部跟进同一通电话
```

---

### 安全与合规约定

- 密钥不进聊天框：API Key 仅通过本地授权页写入操作系统凭据库，不在对话中明文传输。
- 体验通话锁定本人手机号与开放时段：通话试听免短信直呼当前账号绑定手机号（每天体验话术可用时间段是 **09:00–20:00**，单号日限 10 通、企业日限 30 通、单通最长 5 分钟；超出 `09:00–20:00` 会受线路限制不可用，可调用 `zvt open-link` 生成链接转为使用侧边栏详情页的语音通话测试功能，首次使用需在内置浏览器登录，登录后即可在侧边栏直接以登录身份查看 Bot 和做测试）。
- 正式外呼需人工审核：草稿可直接做模拟测试和通话试听；正式批量外呼前直接告诉 Agent 提交发布审核（自动补齐固定话术音频并进入审核队列），经人工审核通过后生效。

---

<details>
<summary>支持的 AI Agent 客户端</summary>

适配所有支持 `SKILL.md` 或 `npx skills` 规范的 AI Agent，包括但不限于：

- **海外 / 通用**：Claude Code、Cursor、OpenAI Codex、Antigravity、OpenCode、OpenClaw、Windsurf
- **国内办公 / 编程助手**：WorkBuddy（CodeBuddy）、千问办公、豆包工作、Trae

</details>

---

### License

本项目采用 [Apache-2.0](./LICENSE) 开源协议。
