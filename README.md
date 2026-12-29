<div align="center">

<a href="#1-安装"><img alt="ZhiVita Voice Agent Skills" src="./assets/hero-v12.svg" width="100%" /></a>

<a href="#1-安装"><img alt="ZhiVita Voice Agent 汽车售后保养邀约示例" src="./assets/usecase-v4.svg" width="100%" /></a>

</div>

---

**ZhiVita Voice Agent** 将需求对齐、商业级话术生成与线上录音复盘，全部收进你的本地 Agent 里完成——草稿直呼手机，即可体验像金牌顾问一样的自然倾听、随时打断与高情商对话。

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

#### 1.4 检查更新与升级（当前 Skill 版本 `v1.0.3` · `2026-12-29`）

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

1. **Bot 新建**：一句话生成快速体验 Bot，或按完整需求模板定制高可靠生产级 Bot。
2. **Bot 调整**：针对指定 **`Bot ID`** 修改开场白、主流程、问答口径、音色、意向标签或提取变量。
3. **Bot 批量测试（模拟测试）**：针对指定 **`Bot ID`** 让云端 Agent 自动构建多路径测试集，对 Bot 跑一轮模拟对话测试与评估。
4. **通话记录查询**：按 **`通话记录 ID`** 查询体验通话或历史通话的录音、逐轮转写、命中意向与变量抽取明细。
5. **Badcase 诊断与修复**：提供效果不佳的 **`通话记录 ID`**（及 **`Bot ID`**），自动调取该通对话定位根因、定点改写话术并做回归验证。
6. **提交发布审核**：测试与试听满意后，直接告诉 Agent 提交发布（提供 **`Bot ID`**），由云端 Agent 自动检查补齐固定话术音频并提交人工审核。
7. **Bot 详情页免登卡片（侧边栏协同）**：签发 60 秒单次免登链接打开 Bot 详情页，可在侧边栏/浏览器网页中**查看完整配置、维护知识库、手动做文本测试或在线实时语音测试**。

#### 关键概念区分

| 方式 | 含义与执行机制 | 适用时机 |
| :--- | :--- | :--- |
| **Bot 模拟测试**（测试） | **不打真机电话**：让云端 Agent 构建正常、异议、拒绝、边界等多场景测试集，对 Bot 批量跑一轮对话测试验证 | 话术建好或修改后，批量验证业务流程、问答口径与意向判据 |
| **通话试听**（试听） | **触发 `zvt trial-call` 打手机**：用最新编辑版本自动补齐固定话术音频，免短信直呼当前账号绑定手机号（**体验线路可用时间 09:00–20:00**；非该时段可打开 Bot 详情页卡片改用侧边栏「语音测试」） | 亲耳确认 TTS 音色、语速停顿、随时打断与真实对话体感 |
| **侧边栏文本 / 在线语音测试** | **打开详情页网页**：在侧边栏页面里逐句打字对话，或用电脑麦克风在线实时语音对话 | 边对照完整配置边单点调试某几轮回复 |

---

### 3. 推荐操作流程

#### 3.1 体验功能场景：`创建体验 Bot → 通话试听 → 查看通话记录`

适合首次快速感受外呼体感，直接发给 AI Agent：

```text
帮我快速创建一个体验用的汽车售后保养邀约 Bot：针对满 6 个月未保养的老车主，提醒常规保养并邀约本周末到店时段（老客送免费全车检测），无需向我确认细节直接建好，然后打给我手机试听。
```
> 挂机后直接说：**「帮我查一下刚才那通试听电话的通话记录和意向结果」** 即可完成体验闭环。

#### 3.2 生产工作场景：`填完整需求模板 → 生成 Bot → 跑一批模拟测试 → 通话试听 → 让 Agent 提交发布`

面向正式业务投产时，**先基于标准需求模板把业务流程、合规红线、高频问答、意向判据与变量填写完整——内容越完整，生成的 Bot 越可靠**：

1. **填写完整需求结构**（可直接参考 [`examples/`](./examples/README.md) 下的 3 套行业模板，或展开下方完整示例）：

<details>
<summary>点击查看完整生产需求结构示例（<code>agent_requirement_spec.json</code>）</summary>

```json
{
  "schemaVersion": "1.0",
  "basicInfo": {
    "industry": "汽车出行",
    "sceneType": "邀约确认",
    "background": "本品牌售后服务中心客服专员，致电距上次保养已满 6 个月或里程接近 1 万公里的老车主，提醒常规保养并邀约到店时段。",
    "goal": "确认车主本周或下周的到店保养日期与具体时段，车主明确给出时间即算达成；次要目标为确认是否需要发送门店定位。"
  },
  "businessRequirements": {
    "flow": "1. 开场自报品牌售后身份并核对车主称呼与车型。\n2. 说明距上次保养周期，提醒常规保养并告知老客免费基础检测权益。\n3. 询问近期是否方便安排到店，若方便则确认具体日期与上午/下午时段。\n4. 若车主犹豫或追问报价，仅按已知政策简明回复并询问是否改约时间或先发门店定位。\n5. 复述确认信息并礼貌收尾。",
    "rulesAndSpecial": "1. 合规红线：严禁承诺未授权的折扣、免费换件或额外赠品。\n2. 拒绝退出：客户明确拒绝时最多礼貌补充一次免费检测权益，再次拒绝立即致歉挂断。\n3. 特殊场景：客户开车或忙碌时立即致歉并询问是否改约时间后挂断；质疑号码来源时说明为品牌售后常规保养提醒；无应答最多重复 2 次后挂断；要求转人工时记录诉求告知售后顾问回电。\n4. 能力边界：具体故障维修报价不编造，记录后交售后顾问回电核实。",
    "knowledge": "1. 问：常规小保养大概多久？答：预约到店走快保通道约 45 至 60 分钟即可完成。\n2. 问：周末营业吗？答：周一至周日 08:30-18:00 均正常接待保养预约。",
    "expression": {
      "personaTone": "亲切顾问",
      "proactiveLevel": "适度引导",
      "extraTone": "尊称客户为「您」，自然口语化，每轮只问一个核心问题"
    }
  },
  "callbackRequirements": {
    "intentTags": [
      { "label": "A(高意向)", "condition": "客户明确同意到店保养并给出具体日期或时段" },
      { "label": "B(中意向)", "condition": "客户有保养意愿或询问权益/地址，但时间待定或约定后续回访" },
      { "label": "C(无意向)", "condition": "客户明确拒绝保养、已在他处完成保养或要求不再致电" },
      { "label": "D(未接通)", "condition": "无人接听、忙音、拒接或线路未接通" },
      { "label": "E(停机空号)", "condition": "空号、停机、关机或号码状态异常" },
      { "label": "F(语音助手)", "condition": "命中运营商来电提醒、秘书台或语音信箱" }
    ],
    "presetVariables": [
      { "name": "客户姓名", "desc": "呼前名单中的车主称呼，用于开场白核身", "example": "陈先生" },
      { "name": "车型名称", "desc": "车主名下车辆型号，用于建立信任感", "example": "知维塔 S7" }
    ],
    "extractVariables": [
      { "name": "意向到店时间", "desc": "客户明确确认的到店保养日期与时段，未确认留空" },
      { "name": "是否需发定位", "desc": "客户明确需要发送门店定位填「是」，否则留空" },
      { "name": "核心异议或备注", "desc": "客户未确认到店的主要原因或约定回访时间，无则留空" }
    ]
  }
}
```

</details>

2. **提交生成 Bot** → 3. **构建测试集跑一轮批量模拟测试并修复 Badcase** → 4. **真机通话试听确认音色与打断** → 5. **告诉 Agent 提交发布审核（由 Agent 自动补齐音频并提审）**。

---

### 4. 核心场景对话提示词示例（建议携带对应 ID）

| 核心场景 | 直接发给 AI 助手的提示词模板 / 示例 | 建议提供的关键标识 |
| :--- | :--- | :--- |
| **生产定制新建** | `参考我填好的需求文件 ./my-spec.json 和产品 FAQ 文档 ./faq.docx，帮我生成一个生产级语音 Agent。` | 结构化需求文件 + 附件（可选） |
| **Bot 调整** | `帮我调整 Bot bot_1024：1. 开场白压缩到 18 字以内；2. 客户问价格时先报老客免费检测权益再问方便时段；3. 换一个干练亲切的顾问女声。` | **`Bot ID`** + 具体改动点 |
| **Bot 模拟测试** | `帮我给 Bot bot_1024 构建一套模拟测试集跑一轮测试验证，覆盖正常预约、追问价格、开车正忙和明确拒绝四类场景，输出通过率和优化建议。` | **`Bot ID`** |
| **通话试听** | `把 Bot bot_1024 打到我绑定的手机号上试听一下。` | **`Bot ID`** |
| **通话记录查询** | `帮我查一下通话记录 call_88901 的逐轮转写、命中意向和提取变量，看看为什么这通没约成功。` | **`通话记录 ID`**（可选附 `Bot ID`） |
| **Badcase 修复** | `Bot bot_1024 的通话记录 call_88901 效果不好：第 3 轮客户说正在开车，机器人没有及时致歉挂断还在继续推销。帮我查原因、修好话术并跑一次回归验证。` | **`通话记录 ID`** + **`Bot ID`** + 问题现象 |
| **提交发布审核** | `试听没问题了，帮我把 Bot bot_1024 提交发布审核。` | **`Bot ID`** |
| **打开详情页卡片** | `给我生成 Bot bot_1024 的详情页免登链接，我要在侧边栏看完整配置并做在线语音测试。` | **`Bot ID`** |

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
zvt agent send --spec <spec.json> [--file <附件>] --wait   # 生产级专业定制（内置 6 类校验）
zvt agent turns --session-id <sid> --limit 10              # 查看最近轮次历史
zvt open-link --bot-id <bot_id>                            # 签发 60 秒单次免登详情页链接

# 3. 真机通话试听与试听记录查询
zvt trial-call --bot-id <bot_id>                           # 用最新编辑版本直呼绑定手机号试听
zvt call-record --call-id <call_id> --wait --timeout 60    # 拉取试听录音、转写、意向与变量
```

---

### 安全与合规约定

- 密钥不进聊天框：API Key 仅通过本地授权页写入操作系统凭据库，不在对话中明文传输。
- 体验通话锁定本人手机号与开放时段：通话试听免短信直呼当前账号绑定手机号（体验线路可用时间 **09:00–20:00**，单号日限 10 通、企业日限 30 通、单通最长 5 分钟；非开放时段可通过 Bot 详情页卡片侧边栏的「语音测试」功能体验）。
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
