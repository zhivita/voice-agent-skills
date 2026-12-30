#!/usr/bin/env python3
"""Unit tests for host skill zhivita-voice-agent-trial-call 2-Tab / adaptive single-view HTML renderer."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "scripts" / "render_call_diagnosis_report.py"


class HostCallReviewRendererTests(unittest.TestCase):
    def test_mode_a_raw_zvt_call_record_ready_renders_full_transcript_and_omits_optional_tab2(self) -> None:
        raw_record = {
            "request_id": "req_01",
            "call_id": "100000000315",
            "bot_id": "10084",
            "record_status": "ready",
            "masked_phone": "138****6721",
            "call_result": "已接通",
            "duration_sec": 52,
            "recording_url": "https://voiceagent.zhivita.com/media/recordings/100000000315.mp3",
            "intent_result": "A(高意向)",
            "extracted_vars": {"预约到店时段": "本周六下午", "关注车型": "星途瑶光"},
            "summary": "车主同意本周六下午到店试驾星途瑶光。",
            "transcript": [
                {"role": "bot", "turn": 1, "text": "您好，这边是星途汽车客户助理，看您之前关注过瑶光，本周末有专场试驾，您方便过来体验下吗？"},
                {"role": "user", "turn": 1, "text": "周六下午有空，大概多久能试完？"},
                {"role": "bot", "turn": 2, "text": "全程大概四十分钟，那帮您登记周六下午，稍后发定位给您，祝您生活愉快，再见。"},
            ],
        }
        with tempfile.TemporaryDirectory() as td:
            ip = Path(td) / "call_record.json"
            op = Path(td) / "call_review.html"
            ip.write_text(json.dumps(raw_record, ensure_ascii=False), encoding="utf-8")
            r = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT_PATH),
                    "--input",
                    str(ip),
                    "--output",
                    str(op),
                    "--agent-name",
                    "星途汽车周末试驾邀约助手",
                    "--fault-turn",
                    "2",
                    "--fault-note",
                    "未再次确认具体几点",
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertEqual(json.loads(r.stdout)["status"], "ok")
            out_html = op.read_text(encoding="utf-8")
            self.assertIn('aria-label="ZhiVita"', out_html)
            self.assertIn("单通通话复盘与内容诊断单", out_html)
            self.assertIn("星途汽车周末试驾邀约助手", out_html)
            self.assertIn("<audio controls", out_html)
            self.assertIn('id="sec-diagnosis"', out_html)
            self.assertIn('id="sec-transcript"', out_html)
            self.assertIn('id="sec-result"', out_html)
            self.assertIn("本周六下午", out_html)
            self.assertIn("未再次确认具体几点", out_html)
            self.assertIn("vh >= 560 && contentHeight >= 860", out_html)
            # Raw call-record has no before/after comparison, so optional Tab 2 must be omitted cleanly
            self.assertNotIn('id="panel-compare"', out_html)

    def test_mode_a_rejects_generating_status(self) -> None:
        raw_record = {"call_id": "100000000316", "bot_id": "10084", "record_status": "generating"}
        with tempfile.TemporaryDirectory() as td:
            ip = Path(td) / "pending.json"
            op = Path(td) / "pending.html"
            ip.write_text(json.dumps(raw_record, ensure_ascii=False), encoding="utf-8")
            r = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "--input", str(ip), "--output", str(op)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r.returncode, 2)
            self.assertIn("not_ready", r.stderr)

    def test_mode_b_renders_both_tabs_when_optional_comparison_provided(self) -> None:
        payload = {
            "agentName": "五菱续保提醒专员",
            "botId": "10073",
            "callRecordId": "100000000269",
            "dialogue": [
                {"speaker": "bot", "turn": 1, "text": "周先生您好，五菱售后提醒车险到期。"},
                {"speaker": "user", "turn": 1, "text": "我在开车，加我微信发报价吧"},
                {"speaker": "bot", "turn": 2, "text": "报一下微信号", "faultNote": "开车场景反问微信号"},
            ],
            "abComparison": {
                "changeSummary": "默认确认本机手机号添加微信。",
                "beforeReply": "报一下微信号",
                "afterReply": "您开车注意安全！稍后直接用本机号加您微信，祝您一路顺风，再见。",
            },
            "resultDiffs": [
                {"name": "最终意向标签", "beforeValue": "C(一般)", "afterValue": "A(高意向)", "changed": True}
            ],
        }
        with tempfile.TemporaryDirectory() as td:
            ip = Path(td) / "diag.json"
            op = Path(td) / "diag.html"
            ip.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "--input", str(ip), "--output", str(op)],
                check=True,
                capture_output=True,
                text=True,
            )
            out_html = op.read_text(encoding="utf-8")
            self.assertIn("单通通话复盘与内容诊断单", out_html)
            self.assertIn('data-tab="diagnosis"', out_html)
            self.assertIn('data-tab="compare"', out_html)
            self.assertIn('id="sec-diagnosis"', out_html)
            self.assertIn('id="sec-transcript"', out_html)
            self.assertIn('id="panel-compare"', out_html)
            self.assertIn('id="sec-ab"', out_html)
            self.assertIn('id="sec-result-diff"', out_html)


if __name__ == "__main__":
    unittest.main()
