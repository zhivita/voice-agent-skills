---
name: zhivita-voice-agent-trial-call
description: "ZhiVita Voice Agent 通话体验与复盘：负责基于最新编辑版本（不以已发布为前提）自动校验并合成固定话术音频、免短信一键拨打当前 API Key 绑定子账号手机号进行真机试听（zvt trial-call），以及挂机后查询通话记录（zvt call-record）、转译错误码、输出结构化复盘并衔接话术调优。当用户要求给自己打体验电话、真机试听某个语音 Agent、查看刚才那通体验电话的录音/转写/意向判定/变量抽取或做通话复盘时触发；不负责本地安装授权（走 zhivita-voice-agent-auth-cli）或新建/修改话术（走 zhivita-voice-agent-builder）。"
---

# ZhiVita Voice Agent — 通话体验与复盘

> 前置条件：若本机尚未安装或未登录 `zvt`（`zvt auth status` 返回退出码 `3`），先执行 [`zhivita-voice-agent-auth-cli`](../zhivita-voice-agent-auth-cli/SKILL.md)。

---

## 1. 调用的接口与 CLI 命令一览

| 环节 | CLI 命令 | 对应云端接口 | 用途 |
| --- | --- | --- | --- |
| 一键发起体验通话 | `zvt trial-call --bot-id <bot_id>` | `zvt_trial_call` | 用最新编辑版本自动补齐音频，免短信直呼当前 Key 绑定手机号 |
| 查询通话记录详情 | `zvt call-record --call-id <call_id> [--wait]` | `zvt_call_record` | 获取录音、逐轮转写、意向判定、变量抽取与通话小结（兼容异步生成） |
| 打开测试记录详情页 | `zvt open-link --bot-id <bot_id> --tab test-records` | `zvt_open_link` | 需要用户在网页端回听录音或查阅历史多通测试记录时签发 60s 链接 |

---

## 2. 发起一键体验通话（`zvt trial-call`）

### 2.1 执行命令与核心规则
```bash
zvt trial-call --bot-id "<bot_id>"
```
1. **无需等待审核发布**：体验通话统一使用该语音 Agent **最近提交的编辑版本（最新 `snapshot`）**，无论当前处于 `草稿`、`审核中`、`审核驳回` 还是 `已发布` 均可直接拨打。
2. **自动音频补齐**：发起外呼前云端自动校验全部固定话术音频，未就绪项自动触发 TTS 合成并等待完成后再呼出（请求可能需要数秒至数十秒，属正常行为）。
3. **被叫号码锁定**：仅免短信直呼当前 `API Key for Agent` 绑定的子账号手机号，**严禁接受或传递任意外部手机号参数**。
4. **共享体验线路与限额**：与控制台 `通话体验` 共用默认体验线路（最高 30 并发）与单租户日限 30 通、单手机号日限 10 通、单通最长 5 分钟自动挂断风控。
5. **受理后必做**：记录返回的 `call_id`、`masked_phone`、`snapshot_version` 与 `audio_synthesized`，提示用户注意接听来电，并告知「挂机后随时告诉我，我帮你拉取录音转写与意向抽取做复盘」。

### 2.2 明确错误码转译（严禁假设或编造剩余配额）

| 错误码 | 面向用户的明确解释与建议 |
| --- | --- |
| `PHONE_DAILY_LIMIT_EXCEEDED` | 当前绑定手机号今日体验次数已达 10 通上限，请明日再试（或在控制台分享二维码由同事扫码体验） |
| `TENANT_DAILY_LIMIT_EXCEEDED` | 当前企业今日体验次数已达 30 通上限，请明日再试 |
| `LINE_BUSY` | 平台默认体验线路当前并发已满，请稍候 1–2 分钟后重试 |
| `PHONE_BLACKLISTED` | 当前绑定手机号命中黑名单或谢绝来电拦截，无法呼出 |
| `AUDIO_SYNTHESIS_FAILED` | 固定话术音频自动合成失败，展示返回的失败项并引导重试 |
| `AUDIO_SYNTHESIS_TIMEOUT` | 固定话术音频自动合成超时，引导稍后重新触发一次 `zvt trial-call` |
| `BOT_NOT_FOUND` / `ACCESS_DENIED` | 目标语音 Agent 不存在或当前账号无权限访问，请核对 `Bot ID` |
| `SERVICE_UNAVAILABLE` | 外呼通道或上游服务暂时异常，请稍后重试 |

---

## 3. 查询通话记录与复盘调优（`zvt call-record`）

### 3.1 执行命令与异步状态处理
用户挂机后要求查看结果、录音或复盘时执行（推荐带 `--wait` 自动等待异步生成）：
```bash
zvt call-record --call-id "<call_id>" --wait --timeout 60
```

按返回的 `record_status` 精确反馈（**严禁在未生成完成时编造对话或意向**）：
- **`calling`**：通话仍在进行中，尚未挂机；提示用户挂机后再查。
- **`generating`**：刚挂机，录音、转写、意向判定与变量抽取正在异步生成中；可稍候再次执行 `zvt call-record --call-id <id> --wait`。
- **`ready`**：已就绪，按固定结构向用户汇总复盘：
  1. **通话概况**：接通状态（`call_result`）、通话时长（`duration_sec`）、被叫脱敏号（`masked_phone`）、起止时间；
  2. **命中意向与抽取变量**：`intent_result` 与 `extracted_vars` 明细；
  3. **对话小结与关键转写**：`summary` 及关键轮次 `transcript[]`（如需听原声，提供 `recording_url` 或通过 `zvt open-link --bot-id <id> --tab test-records` 打开页面回听）；
  4. **可落地调优建议**：指出开场白节奏、异议应答、意向判定或变量抽取中的不足。
- **`failed`**：明确告知失败原因（`error.message`）并建议重试或检查话术配置。

### 3.2 复盘后无缝回流调优
当用户认可复盘建议并提出修改话术/流程/意向标签时，携带目标 `Bot ID` 与明确修改点转入 [`zhivita-voice-agent-builder`](../zhivita-voice-agent-builder/SKILL.md) 执行续聊更新，更新完毕后可再次回到本 Skill 拨打新一轮体验电话验证。

---

## 4. 自检出口

回复前逐条核验（全部为 `True`）：
- [ ] 发起体验通话时是否只传了 `--bot-id`（未试图传自定义手机号），且未要求用户先「提交发布」？
- [ ] 遇到超限、繁忙、合成失败或服务异常时，是否准确转译了对应错误码且未编造剩余配额数字？
- [ ] 查询通话记录返回 `calling` 或 `generating` 时，是否如实告知生成中而未编造转写/意向结果？
- [ ] 是否未暴露内部工程术语，且回复中包含 `Bot ID` / `call_id` 与下一步入口？
