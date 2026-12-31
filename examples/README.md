# 外呼场景样例（`examples/`）

以下 JSON 是宿主内部数据样例。客户通过 HTML 需求确认单核对内容，在对话中回复。

| 样例文件 | 行业 | 场景 | 风格与推进力度 |
| --- | --- | --- | --- |
| [`auto-maintenance-invite.json`](./auto-maintenance-invite.json) | 汽车出行 | 邀约确认 | 亲切顾问 / 适度引导 |
| [`edu-trial-class-followup.json`](./edu-trial-class-followup.json) | 教育培训 | 线索清洗 | 热情销售 / 积极推进 |
| [`retail-nps-survey.json`](./retail-nps-survey.json) | 零售电商 | 满意度调研 | 干练客服 / 解答为主 |

## 使用方式

```bash
python3 skills/zhivita-voice-agent-builder/scripts/render_requirement_report.py \
  --spec examples/auto-maintenance-invite.json \
  --output requirement_confirmation_report.html
```
