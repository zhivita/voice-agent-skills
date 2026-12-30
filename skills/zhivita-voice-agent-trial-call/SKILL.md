---
name: zhivita-voice-agent-trial-call
version: "1.0.5"
last_updated: "2026-12-30"
description: "ZhiVita Voice Agent 通话试听（体验话术/体验通话）与试听记录可视化复盘：负责对话术/语音 Agent/语音智能体的最新编辑版本（不以已发布为前提）自动校验并合成固定话术音频、免短信一键拨打当前 API Key 绑定手机号进行真机通话试听（zvt trial-call，每天可用时间段 09:00–20:00，超出受线路限制不可用时调用 zvt open-link 生成链接引导转为侧边栏详情页语音通话测试），以及挂机后拉取试听通话记录（zvt call-record）、一键渲染本地单通通话复盘 HTML 报告、转译限流/音频错误码并衔接 Badcase 修复或提交发布。当用户要求试听话术/语音 Agent/语音智能体、打电话到手机体验或查看/复盘单通试听记录时触发。"
---

# ZhiVita Voice Agent — 通话试听（体验通话）与复盘

> **Skill 版本**：`v1.0.5` ｜ **最近更新**：`2026-12-30`（UTC+8） ｜ **官方仓库与检查更新**：https://github.com/zhivita/voice-agent-skills （更新机制见 [`zhivita-voice-agent-auth-cli`](../zhivita-voice-agent-auth-cli/SKILL.md) §4.3）
>
> **前置条件**：无论用户要试听的是「外呼话术」「语音 Agent」还是「语音智能体」，均统一走本 Skill 处理。若本机尚未安装或未登录 `zvt`（`zvt auth status` 返回退出码 `3`），先执行 [`zhivita-voice-agent-auth-cli`](../zhivita-voice-agent-auth-cli/SKILL.md)。

---

## 1. 概念边界与接口清单

### 1.1 先确认用户要的是「通话试听」还是「Bot 模拟测试」
- **通话试听（本 Skill 负责）**：触发 `zvt trial-call --bot-id <bot_id>`，真实拨打当前账号绑定手机号，亲耳试听 TTS 音色、语速、随时打断与对话体感。
  - 在 **体验功能流程** 中：创建体验 Bot 后直接进入本步试听，挂机后查通话记录；
  - 在 **生产工作场景流程** 中：建议先在 [`zhivita-voice-agent-builder`](../zhivita-voice-agent-builder/SKILL.md) 完成一轮 **Bot 批量模拟测试** 并优化通过后，再进入本步做上线前真机试听。
- **Bot 模拟测试（转 [`zhivita-voice-agent-builder`](../zhivita-voice-agent-builder/SKILL.md)）**：不打真机电话，由云端 Agent 构建测试集对 Bot 跑一轮模拟对话验证。若用户说“帮我构建测试集测一下 Bot”，切勿误调 `zvt trial-call`。
- **侧边栏文本 / 在线语音测试**：通过 `zvt open-link --bot-id <bot_id>` 打开详情页网页，在页面内手动打字或用电脑麦克风在线测试。

### 1.2 调用的 CLI 命令与云端接口

| 环节 | CLI 命令 | 对应云端接口 | 用途与必填标识 |
| --- | --- | --- | --- |
| 发起真机通话试听 | `zvt trial-call --bot-id <bot_id>` | `zvt_trial_call` | 用最新编辑版本自动补齐音频，免短信直呼当前 Key 绑定手机号（必传 `Bot ID`） |
| 查询试听通话记录 | `zvt call-record --call-id <call_id> [--wait]` | `zvt_call_record` | 拉取录音、逐轮转写、意向判定、变量抽取与通话小结（必传 `通话记录 ID`） |
| 打开测试记录详情页 | `zvt open-link --bot-id <bot_id> --tab test-records` | `zvt_open_link` | 生成侧边栏详情页链接（首次使用在内置浏览器登录后，可在侧边栏直接以登录身份回听录音或对照完整配置） |

---

## 2. 发起通话试听（`zvt trial-call`）

### 2.1 执行命令与核心规则
```bash
zvt trial-call --bot-id "<bot_id>"
```
1. **无需等待审核发布**：统一采用该语音 Agent **最近提交的编辑版本（最新 `snapshot`）**，草稿、审核中、审核驳回、已发布任一状态均可直接试听。
2. **自动音频补齐**：呼出前云端自动校验全部固定话术音频，未就绪项自动触发 TTS 合成并在完成后呼出（首次合成可能耗时数秒至数十秒，属正常现象）。
3. **被叫号码锁定**：仅免短信直呼当前 `API Key for Agent` 绑定的子账号手机号，**严禁接受或传入任意外部手机号参数**。
4. **每天体验话术可用时间段与超出时段的替代方案**：
   - **可用时间段**：每天体验话术（体验外呼）可用时间段是 **09:00–20:00（北京时间）**，**超出该时间段会受线路限制不可用**；
   - **超出时段转为侧边栏语音通话测试**：若当前处于 **09:00–20:00 以外**的时间段（或调用 `zvt trial-call` 受线路时段限制不可用），必须明确告知用户「每天体验话术可用时间段是 09:00–20:00，超出时段会受线路限制不可用」，并**主动调用 `zvt open-link --bot-id "<bot_id>"` 生成详情页链接，引导用户转为使用侧边栏详情页的语音通话测试（语音测试）功能**（全天可用，不受外呼线路时段限制）；
   - **首次登录与侧边栏身份复用提示**：提供 `zvt open-link` 链接时同步告知用户——**首次使用需要在客户端的内置浏览器（常规网页 Tab）里面完成登录，登录一次后即可在侧边栏直接以登录身份查看 Bot 并使用语音通话测试功能**（切勿使用隔离 `preview` 预览容器）。
5. **共享体验线路与限额**：共用默认体验线路（最高 30 并发）及单企业日限 30 通、单手机号日限 10 通、单通最长 5 分钟自动挂断风控。
6. **受理后提示**：向用户展示返回的 **`通话记录 ID`（`call_id`）**、`Bot ID` 与被叫脱敏号 `masked_phone`，提醒注意接听手机来电，并提示「挂机后告诉我一声，我帮你拉取这通电话的转写、意向与复盘」。

### 2.2 明确错误码转译（严禁假设或编造剩余配额）

| 错误码 / 场景 | 面向用户的明确解释与建议 |
| --- | --- |
| 非可用时段（`09:00–20:00` 以外 / 受线路限制不可用） | 每天体验话术可用时间段是 **09:00–20:00**，超出会受线路限制不可用；立即调用 `zvt open-link --bot-id <bot_id>` 生成链接，引导转为使用**侧边栏详情页的语音通话测试（语音测试）**功能，并说明**首次使用需要在内置浏览器里面登录，登录后即可在侧边栏直接以登录身份查看 Bot 和做测试** |
| `PHONE_DAILY_LIMIT_EXCEEDED` | 当前绑定手机号今日体验次数已达 10 通上限，请明日再试（或打开详情页侧边栏使用「语音测试」/ 分享二维码由同事扫码体验） |
| `TENANT_DAILY_LIMIT_EXCEEDED` | 当前企业今日体验次数已达 30 通上限，请明日再试 |
| `LINE_BUSY` | 平台默认体验线路当前并发已满，请稍候 1–2 分钟后重试 |
| `PHONE_BLACKLISTED` | 当前绑定手机号命中黑名单或谢绝来电拦截，无法呼出 |
| `AUDIO_SYNTHESIS_FAILED` | 固定话术音频自动合成失败，展示失败项并引导重试 |
| `AUDIO_SYNTHESIS_TIMEOUT` | 固定话术音频自动合成超时，引导稍后重新触发一次 `zvt trial-call` |
| `BOT_NOT_FOUND` / `ACCESS_DENIED` | 目标语音 Agent 不存在或当前账号无权限访问，请核对 `Bot ID` |
| `SERVICE_UNAVAILABLE` | 外呼通道或上游服务暂时异常，请稍后重试 |

---

## 3. 查看通话记录与衔接 Badcase 修复 / 发布（`zvt call-record`）

### 3.1 拉取试听通话记录
用户挂机后要求查看通话记录或复盘时执行（推荐加 `--wait` 自动等待挂机后的异步分析）：
```bash
zvt call-record --call-id "<call_id>" --wait --timeout 60
```

按返回的 `record_status` 如实反馈（**严禁在未生成完成时编造对话内容或意向**）：
- **`calling`**：通话仍在进行中，提示用户挂机后再查。
- **`generating`**：刚挂机，录音、转写、意向判定与变量抽取正在异步生成中，稍候重查。
- **`ready`**：已生成完成，按固定结构汇报并产出**本地可视化单通通话复盘 HTML 报告**（基准模板 `assets/call-diagnosis-replay-report.template.html`，严禁通读 `.py` 脚本源码）：
  1. **通话概况**：`通话记录 ID`（`call_id`）、接通状态（`call_result`）、时长（`duration_sec`）、被叫脱敏号、起止时间；
  2. **意向与提取变量**：命中意向标签（`intent_result`）与变量抽取明细（`extracted_vars`）；
  3. **对话小结与转写亮点/问题**：`summary` 与关键轮次 `transcript[]`（附 `recording_url` 或 `zvt open-link --bot-id <id> --tab test-records` 供回听原声）；
  4. **一键渲染本地 HTML「单通通话复盘与内容诊断单」**（双视图自适应：主视图必有「通话内容与诊断」呈现**完整对话逐句记录 + 内容/意向提取诊断**；选配第二 Tab「优化前后对比」非必要，仅在传入 `abComparison` / `resultDiffs` 时自动激活）：
     - **模式 A（试听挂机直出完整对话与诊断，单视图无多余空 Tab）**：将 `zvt call-record --call-id "<call_id>" --wait --timeout 60 --json` 输出保存为 `call_record_<call_id>.json` 后直接渲染（内含原声录音播放条、全轮次对话气泡、内容诊断、通话小结与意向提取表及吸顶模块导航）：
       ```bash
       python3 "<本Skill目录>/scripts/render_call_diagnosis_report.py" \
         --input "call_record_<call_id>.json" \
         --output "call_review_<call_id>.html" \
         [--agent-name "<Bot名称>"] \
         [--fault-turn <问题轮次号> --fault-note "<偏差点说明>"]
       ```
     - **模式 B（深度内容诊断，按需选配优化前后对比第二 Tab）**：整理单通完整对话诊断（或附带修复前后对比）时，写出 `call_diagnosis_<call_id>.json` 并调用同一脚本渲染（`abComparison` 与 `resultDiffs` 为选配项，不填时仅展示「通话内容与诊断」主视图）：
       ```json
       {
         "agentName": "五菱车主年度车险续保提醒专员",
         "botId": "10073",
         "callRecordId": "100000000269",
         "callMeta": "通话体验 · 已接通 · 46 秒（共 6 轮）",
         "summary": "开场核身与权益传达清晰；主要待优化点为开车场景反问微信号及意向规则顺序导致同意加微落入 C 档。",
         "callSummary": "致电车主周先生提醒车险到期及赠保养权益，车主开车中同意用接听手机号加微信看报价。",
         "diagnosisItems": [
           {
             "severity": "high",
             "category": "私域加微与安全承接",
             "title": "客户说明正在开车并同意加微后，反问客户口述微信号",
             "turnJump": "#turn-2",
             "turnLabel": "定位对话 → 第 2 轮",
             "observation": "客户已说明正在开车要求加微发报价单，仍询问微信号。",
             "suggestion": "同意加微时默认复用当前接听手机号添加微信并带「再见」礼貌收尾。"
           }
         ],
         "presetVars": [{"name": "车主称呼", "value": "周先生"}],
         "dialogue": [
           {"speaker": "bot", "turn": 1, "meta": "Bot · 00:01", "text": "周先生您好，五菱官方售后提醒您车险即将到期。"},
           {"speaker": "user", "turn": 1, "meta": "客户 · 第 1 轮", "text": "我在开车，加我微信发报价吧。"},
           {"speaker": "bot", "turn": 2, "meta": "Bot · 00:18", "text": "方便报一下微信号吗？", "faultNote": "开车场景反问微信号不安全"},
           {"speaker": "user", "turn": 2, "meta": "客户 · 第 2 轮", "text": "这个手机号就能搜到。"},
           {"speaker": "bot", "turn": 3, "meta": "Bot · 00:29", "text": "好的周先生，稍后用本机号加您微信，祝您一路顺风，再见。"}
         ],
         "resultAudits": [
           {"name": "最终意向标签", "actualValue": "C(一般咨询)", "status": "medium", "statusLabel": "档位偏低", "note": "客户同意加微看报价，应归 A(高意向)"}
         ],
         "abComparison": {
           "changeSummary": "选配（非必要）：同意加微时默认复用当前接听手机号添加微信并带「再见」收尾。",
           "beforeReply": "方便现在报一下您的微信号吗？",
           "afterReply": "您开车注意安全！稍后直接用本机号加您微信发报价单，祝您一路顺风，再见。"
         },
         "resultDiffs": [
           {"name": "最终意向标签", "beforeValue": "C(一般咨询)", "afterValue": "A(高意向)", "changed": true}
         ]
       }
       ```
     生成后向用户交付本地 `call_review_<call_id>.html` / `call_diagnosis_<call_id>.html` 文件路径供浏览器打开查阅。
- **`failed`**：告知可读失败原因（`error.message`）并建议重试。

### 3.2 试听后的两条标准去向
- **发现效果不佳（转 Badcase 定点修复）**：若试听中发现回答生硬、未按规则收尾或意向误判，携带本通 **`通话记录 ID`（`call_id`）+ `Bot ID` + 具体问题现象** 转入 [`zhivita-voice-agent-builder`](../zhivita-voice-agent-builder/SKILL.md) 套用「模板 6：Badcase 定位与定点修复」直接修好并回归验证。
- **试听满意（交由 Agent 提交发布上线）**：若试听效果符合预期，主动询问用户「试听没问题的话，需要我现在帮您把该 Bot 提交发布审核吗？」；用户确认后转入 [`zhivita-voice-agent-builder`](../zhivita-voice-agent-builder/SKILL.md) 套用「模板 7：提交发布审核」，把提审需求直接发给云端 Agent 完成音频补齐与提交审核。

---

## 4. 自检出口

回复前逐条核验（全部为 `True`）：
- [ ] 是否已确认用户意图确为「真机电话试听」而非「构建测试集跑模拟测试」？
- [ ] 调用 `zvt trial-call` 时是否仅传了 `--bot-id`（未传自定义手机号），且未要求用户先提交发布？
- [ ] 超出每天 `09:00–20:00` 体验话术可用时间段受线路限制不可用时，是否已告知时段规则、调用 `zvt open-link --bot-id <bot_id>` 生成链接引导转为使用侧边栏详情页的语音通话测试功能，并提醒首次登录需要在内置浏览器里面登录？
- [ ] 遇限流、繁忙或合成异常时是否准确转译错误码且未编造剩余配额；`calling / generating` 时是否未编造通话结果？
- [ ] 汇报 `ready` 通话复盘时是否清晰给出了 `Bot ID` 与 `通话记录 ID`（`call_id`）、按需通过 `scripts/render_call_diagnosis_report.py` 生成了本地单通复盘 HTML，并在发现问题时引导携带这两个 ID 进入 Badcase 修复？
