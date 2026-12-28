# 外呼场景样例（`examples/`）

本目录提供 3 个已通过 `validate_requirement_spec.py` 全量校验的标准 `agent_requirement_spec.json` 模板，可直接复制修改并提交搭建。

| 样例文件 | 行业 | 场景 | 风格与推进力度 |
| --- | --- | --- | --- |
| [`auto-maintenance-invite.json`](./auto-maintenance-invite.json) | 汽车出行 | 邀约确认 | 亲切顾问 / 适度引导 |
| [`edu-trial-class-followup.json`](./edu-trial-class-followup.json) | 教育培训 | 线索清洗 | 热情销售 / 积极推进 |
| [`retail-nps-survey.json`](./retail-nps-survey.json) | 零售电商 | 满意度调研 | 干练客服 / 解答为主 |

## 使用方式

```bash
# 1. 可选：本地离线校验
python3 skills/zhivita-voice-agent-builder/scripts/validate_requirement_spec.py \
  examples/auto-maintenance-invite.json

# 2. 直接提交云端搭建（可选通过 --file 透传原始产品手册/FAQ）
zvt agent send \
  --spec examples/auto-maintenance-invite.json \
  --wait
```
