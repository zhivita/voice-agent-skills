---
name: zhivita-voice-agent-trial-call
version: "1.0.6"
last_updated: "2026-12-31"
description: "ZhiVita Voice Agent 通话试听（体验话术/体验通话）与试听记录可视化复盘：负责对话术/语音 Agent/语音智能体的最新编辑版本（不以已发布为前提）自动校验并合成固定话术音频、免短信一键拨打当前 API Key 绑定手机号进行真机通话试听（zvt trial-call，每天可用时间段 09:00–20:00，超出受线路限制不可用时调用 zvt open-link 生成链接引导转为侧边栏详情页语音通话测试），以及默认按每通 3 分钟自动跟进至挂机并分析试听通话记录（zvt call-record）、一键渲染本地单通通话复盘 HTML 报告、转译限流/音频错误码并衔接 Badcase 修复或提交发布。当用户要求试听话术/语音 Agent/语音智能体、打电话到手机体验或查看/复盘单通试听记录时触发。"
---

# ZhiVita Voice Agent — 通话试听（体验通话）与复盘

> **Skill 版本**：`v1.0.6` ｜ **最近更新**：`2026-12-31`（UTC+8） ｜ **官方仓库与检查更新**：https://github.com/zhivita/voice-agent-skills （更新机制见 [`zhivita-voice-agent-auth-cli`](../zhivita-voice-agent-auth-cli/SKILL.md) §4.3）
>
> **前置条件**：无论用户要试听的是「外呼话术」「语音 Agent」还是「语音智能体」，均统一走本 Skill 处理。若本机尚未安装或未登录 `zvt`（`zvt auth status` 返回退出码 `3`），先执行 [`zhivita-voice-agent-auth-cli`](../zhivita-voice-agent-auth-cli/SKILL.md)。

---

## 1. 概念边界与接口清单

### 1.1 先确认用户要的是「通话试听」还是「Bot 模拟测试」
- **通话试听（本 Skill 负责）**：触发 `zvt trial-call --bot-id <bot_id>`，真实拨打当前账号绑定手机号，亲耳试听 TTS 音色、语速、随时打断与对话体感。
  - 在 **体验功能流程** 中，受理后自动跟进至记录就绪并交付单通分析。
  - 在 **生产工作场景流程** 中：建议先在 [`zhivita-voice-agent-builder`](../zhivita-voice-agent-builder/SKILL.md) 完成一轮 **Bot 批量模拟测试** 并优化通过后，再进入本步做上线前真机试听。
- **Bot 模拟测试（转 [`zhivita-voice-agent-builder`](../zhivita-voice-agent-builder/SKILL.md)）**：不打真机电话，由云端 Agent 构建测试集对 Bot 跑一轮模拟对话验证。若用户说“帮我构建测试集测一下 Bot”，切勿误调 `zvt trial-call`。
- **侧边栏文本 / 在线语音测试**：通过 `zvt open-link --bot-id <bot_id>` 打开详情页网页，在页面内手动打字或用电脑麦克风在线测试。

### 1.2 调用的 CLI 命令与云端接口

| 环节 | CLI 命令 | 对应云端接口 | 用途与必填标识 |
| --- | --- | --- | --- |
| 发起真机通话试听 | `zvt trial-call --bot-id <bot_id>` | `zvt_trial_call` | 用最新编辑版本自动补齐音频，免短信直呼当前 Key 绑定手机号（必传 `Bot ID`） |
| 查询试听通话记录 | `zvt call-record --call-id <call_id> [--wait]` | `zvt_call_record` | 拉取录音、逐轮转写、意向判定、变量抽取与通话小结（必传 `通话记录 ID`） |
| 打开测试记录详情页 | `zvt open-link --bot-id <bot_id> --tab test-records` | `zvt_open_link` | 仅应客户明确回听要求生成侧边栏详情页链接（首次使用在内置浏览器登录后，可在侧边栏直接以登录身份回听录音或对照完整配置） |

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
6. **受理后立即跟进**：向用户展示 `call_id`、`Bot ID` 和返回的脱敏号，提示「请接听来电，预计体验约 3 分钟。我会跟进到通话结束，随后发你单通分析。」随即执行第 3 节，禁止停在受理成功。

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

## 3. 自动跟进与单通分析

### 3.1 跟进同一通电话

拿到通话记录 ID 后立即运行[跟进脚本](scripts/follow_trial_call.py)。在当前任务目录保存内部记录，等待进程完成，宿主工具提前返回时继续等待原进程。用户要求停止时结束跟进。

```bash
python3 "<本Skill目录>/scripts/follow_trial_call.py" --call-id "<call_id>" --bot-id "<bot_id>" > "call_record_<call_id>.json"
```

- 默认每通按 3 分钟预估。脚本首次用 `zvt call-record --wait --timeout 180`，提前就绪立即分析。超时仍为 `calling`（通话中）或 `generating`（挂机处理中），每次再等 60 秒，沿用同一组 ID。禁止按计时推断挂机、重复拨号或要求用户通知挂机。
- 仅退出码为 0 且 `record_status=ready` 才进入分析。明确未接通时只说明接通结果及可核实原因。无转写时只报告已有事实和分析限制。查询失败、标识不符或状态异常时说明原因及通话标识，禁止编造诊断。
- 仅把原始记录作为内部输入。HTML 有录音地址时自动嵌入播放器。聊天默认不发录音文件、直链、回听页或原始 JSON。仅当客户明确要求听录音或下载时，才单独提供本通可用的录音链接或 `test-records` 入口。

### 3.2 单通通话结果分析模板

记录就绪后由宿主对照本通转写、业务目标与已知规则做单通诊断。仅有系统小结时不得宣称完成逐轮核对。默认回复如下，缺少依据的项目写明「未核实」。

> **通话结果**　<接通状态、实际时长、目标是否达成及依据>
>
> **关键对话**　<第几轮、客户表达、Bot 如何回应、效果或偏差>
>
> **意向与回传**　<实际标签、提取变量及与原话是否一致>
>
> **建议**　<最值得保留或修改的一点及具体做法>
>
> **单通复盘单**　<可点击 HTML> · Bot ID <bot_id> · 通话记录 ID <call_id>

用[内置渲染器](scripts/render_call_diagnosis_report.py)生成[单通复盘模板](assets/call-diagnosis-replay-report.template.html)对应的 HTML。保留原始转写和录音地址。把宿主核对结论写入内部记录副本的 `reviewSummary`，问题逐条写入 `diagnosisItems`，含 `title`、`turnJump`（如 `#turn-2`）、`observation`、`suggestion`。仅将有证据的达标项写入 `baselineChecks`（`title`、`desc`）。没有问题时不虚构问题。渲染失败时先交付文字分析。

```bash
python3 "<本Skill目录>/scripts/render_call_diagnosis_report.py" \
  --input "call_diagnosis_<call_id>.json" --output "call_review_<call_id>.html"
```

需要深入排查时转搭建 Skill 模板 5，只有实际做过对比才附优化对比页。

### 3.3 试听后的两条标准去向
- **发现效果不佳（转 Badcase 定点修复）**：用户要求修复时，若试听中发现回答生硬、未按规则收尾或意向误判，携带本通 **`通话记录 ID`（`call_id`）+ `Bot ID` + 具体问题现象** 转入 [`zhivita-voice-agent-builder`](../zhivita-voice-agent-builder/SKILL.md) 套用「模板 6：Badcase 定位与定点修复」直接修好并回归验证。
- **试听满意（交由 Agent 提交发布上线）**：若试听效果符合预期，主动询问用户「试听没问题的话，需要我现在帮您把该 Bot 提交发布审核吗？」；用户确认后转入 [`zhivita-voice-agent-builder`](../zhivita-voice-agent-builder/SKILL.md) 套用「模板 7：提交发布审核」，把提审需求直接发给云端 Agent 完成音频补齐与提交审核。

---

## 4. 自检出口

回复前逐条核验（全部为 `True`）：
- [ ] 是否已确认用户意图确为「真机电话试听」而非「构建测试集跑模拟测试」？
- [ ] 调用 `zvt trial-call` 时是否仅传了 `--bot-id`（未传自定义手机号），且未要求用户先提交发布？
- [ ] 超出每天 `09:00–20:00` 体验话术可用时间段受线路限制不可用时，是否已告知时段规则、调用 `zvt open-link --bot-id <bot_id>` 生成链接引导转为使用侧边栏详情页的语音通话测试功能，并提醒首次登录需要在内置浏览器里面登录？
- [ ] 遇限流、繁忙或合成异常时是否准确转译错误码且未编造剩余配额；`calling / generating` 时是否未编造通话结果？
- [ ] 是否跟进同一通电话至记录就绪或明确失败，优先交付有依据的单通分析与 HTML，且仅在明确要求时单独发录音？
