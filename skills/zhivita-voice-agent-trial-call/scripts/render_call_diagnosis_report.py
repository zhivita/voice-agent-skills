#!/usr/bin/env python3
"""Render a ZhiVita Voice Agent single-call full-transcript & content diagnosis HTML report (with optional Tab 2 before/after comparison).

Supports two input schemas seamlessly (pure Python 3 standard library, zero external dependencies):
1. Structured single-call content diagnosis JSON (with full `dialogue[]`, `diagnosisItems[]`, `callSummary`, `resultAudits[]`, and optional `abComparison` / `resultDiffs` to activate Tab 2):
   python3 scripts/render_call_diagnosis_report.py --input call_diagnosis.json --output call_diagnosis_report.html
2. Direct `zvt call-record --call-id <id> --wait --json` output (`record_status == "ready"`):
   python3 scripts/render_call_diagnosis_report.py --input call_record.json --output call_review.html [--agent-name "售后专员"]
"""

from __future__ import annotations

import argparse
import datetime
import html
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

ZHIVITA_LOGO_SVG = """<svg class="brand-logo-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1033.1 217.2" aria-label="ZhiVita">
  <defs>
    <linearGradient id="zv-grad-1" x1="35.3" y1="21.7" x2="187.4" y2="21.7" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#38bdf8"/><stop offset="1" stop-color="#0a4dfb"/>
    </linearGradient>
    <linearGradient id="zv-grad-2" x1="57" y1="195.5" x2="209.1" y2="195.5" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#0a4dfb"/><stop offset="1" stop-color="#38bdf8"/>
    </linearGradient>
  </defs>
  <g>
    <path fill="url(#zv-grad-1)" d="M35.3,0h130.4l21.7,43.5H57L35.3,0Z"/>
    <path fill="#0c61f3" d="M187.4,43.5h57l-103.2,103.2-19-38s65.2-65.2,65.2-65.2Z"/>
    <path fill="#0c61f3" d="M0,173.8l103.2-103.2,19,38-65.2,65.2H0Z"/>
    <path fill="url(#zv-grad-2)" d="M57,173.8h130.4l21.7,43.4H78.8l-21.7-43.4Z"/>
  </g>
  <g fill="#0f172a">
    <path d="M306.9,27.2h122.2v27.2l-85.5,108.6h88.3v27.2h-124.9v-25.8l85.5-110h-85.5v-27.2Z"/>
    <path d="M453.5,27.2h28.5v56.9c8.1-13,22.5-19.6,39.9-19.6,27.2,0,42.9,17.4,42.9,47.2v78.3h-28.5v-74.8c0-17.1-9-26.3-23.6-26.3s-30.7,10.9-30.7,29.1v72.1h-28.5V27.2h0Z"/>
    <rect x="586.3" y="70.7" width="28.5" height="119.4"/>
    <path d="M628.5,27.2h30.1l40.5,118.4,40.5-118.4h30.1l-55.7,162.9h-29.9l-55.7-162.9h0Z"/>
    <rect x="783.2" y="70.7" width="28.5" height="119.4"/>
    <path d="M847,46.2l28.5-10.9v35.3h23.1v23.9h-23.1v53.5c0,12.8,4.9,19,16.3,19h9.5v23.9c-4.1.8-9.5,1.4-15.5,1.4-26.1,0-38.8-14.1-38.8-41.6v-56.2h-17.7v-23.9h17.7v-24.4h0Z"/>
    <path fill-rule="evenodd" d="M1005.4,70.6h27.7v119.5h-27.7v-16.8c-9,12.5-22.5,19-38.8,19-30.7,0-51.6-26.1-51.6-61.9s20.9-61.9,51.6-61.9,29.9,6.5,38.8,19v-16.8h0ZM973.3,167.3c19,0,32-15.2,32-36.9s-13-36.9-32-36.9-31.2,15.2-31.2,36.9,12.2,36.9,31.2,36.9Z"/>
    <circle cx="600.5" cy="40.4" r="15.8"/>
    <circle cx="797.5" cy="40.4" r="15.8"/>
  </g>
</svg>"""

DEFAULT_BASELINES = [
    {"title": "开场核身与来意传达", "desc": "首轮礼貌核对客户身份并清晰说明本次致电事由与核心价值。"},
    {"title": "身份坦诚合规 · 先答后推", "desc": "遇客户追问来电身份或业务细节时先正面回应，无冒充或生硬回避。"},
    {"title": "业务承诺与口径边界合规", "desc": "未脱离既定业务资料编造价格、优惠幅度或违规承诺。"},
    {"title": "收尾礼貌完整", "desc": "结束对话前完成必要提醒并以礼貌告别语规范收尾，无拖沓追问。"},
]


def esc(val: object) -> str:
    if val is None:
        return ""
    return html.escape(str(val).replace("\\n", "\n"))


def _is_raw_zvt_call_record(raw: dict[str, Any]) -> bool:
    if "record_status" in raw:
        return True
    if "call_id" in raw and ("transcript" in raw or "extracted_vars" in raw or "intent_result" in raw):
        return True
    return False


def _extract_turn_no(item: dict[str, Any], fallback_turn: int) -> int:
    for key in ("turn", "turn_index", "turnNo"):
        if item.get(key) is not None:
            try:
                return max(1, int(item[key]))
            except (TypeError, ValueError):
                pass
    meta_str = str(item.get("meta") or "")
    m = re.search(r"第\s*(\d+)\s*轮", meta_str)
    if m:
        return max(1, int(m.group(1)))
    return max(1, fallback_turn)


def normalize_zvt_call_record(
    raw: dict[str, Any],
    agent_name_arg: str = "",
    summary_arg: str = "",
    fault_turn: int | None = None,
    fault_note: str = "",
) -> dict[str, Any]:
    """Convert raw `zvt call-record` JSON payload into the unified full-transcript & content diagnosis model."""
    status = str(raw.get("record_status") or "ready").lower()
    if status in ("calling", "generating", "failed"):
        err_obj = raw.get("error") or {}
        err_msg = err_obj.get("message") if isinstance(err_obj, dict) else str(err_obj or "")
        suffix = f"：{err_msg}" if err_msg else "，请等待 ready 后再生成复盘单。"
        raise ValueError(f"通话记录尚未就绪（record_status={status}）{suffix}")

    call_id = str(raw.get("call_id") or raw.get("callRecordId") or "—")
    bot_id = str(raw.get("bot_id") or raw.get("botId") or "")
    default_title = f"语音 Agent #{bot_id}" if bot_id else "单通通话复盘与内容诊断单"
    agent_name = agent_name_arg or raw.get("bot_name") or raw.get("agentName") or default_title
    call_result = str(raw.get("call_result") or "已接通")
    dur = raw.get("duration_sec")
    dur_str = f"{dur} 秒" if dur is not None else ""
    masked_phone = str(raw.get("masked_phone") or "")

    transcript = raw.get("transcript") or []
    dialogue: list[dict[str, Any]] = []
    turn_counter = 0
    for item in transcript:
        if isinstance(item, str):
            txt = item.strip()
            is_bot = txt.startswith(("Bot:", "Bot：", "AI:", "AI：", "客服:", "客服：", "机器人:", "机器人："))
            if ":" in txt or "：" in txt:
                sep = "：" if ("：" in txt and (":" not in txt or txt.index("：") < txt.index(":"))) else ":"
                txt = txt.split(sep, 1)[1].strip()
            if is_bot or turn_counter == 0:
                turn_counter += 1
            t_no = turn_counter or 1
            role_lbl = "Bot" if is_bot else "客户"
            entry: dict[str, Any] = {
                "speaker": "bot" if is_bot else "user",
                "turn": t_no,
                "meta": f"{role_lbl} · 第 {t_no} 轮",
                "text": txt,
            }
        elif isinstance(item, dict):
            role_raw = str(item.get("speaker") or item.get("role") or item.get("side") or "").lower()
            is_bot = role_raw in ("bot", "assistant", "agent", "ai", "system_bot")
            t_raw = item.get("turn") if item.get("turn") is not None else item.get("turn_index")
            if t_raw is None:
                if is_bot or turn_counter == 0:
                    turn_counter += 1
                t_no = turn_counter or 1
            else:
                t_no = max(1, int(t_raw))
                turn_counter = max(turn_counter, t_no)
            role_lbl = "Bot" if is_bot else "客户"
            meta_lbl = item.get("meta") or f"{role_lbl} · 第 {t_no} 轮"
            entry = {
                "speaker": "bot" if is_bot else "user",
                "turn": t_no,
                "meta": meta_lbl,
                "text": item.get("text") or item.get("content") or item.get("message") or "",
            }
            if item.get("faultNote"):
                entry["faultNote"] = item["faultNote"]
                entry["isFault"] = True
            if item.get("goodNote"):
                entry["goodNote"] = item["goodNote"]
        else:
            continue

        if fault_turn is not None and entry["speaker"] == "bot" and entry.get("turn") == fault_turn:
            entry["isFault"] = True
            if fault_note:
                entry["faultNote"] = fault_note
        dialogue.append(entry)

    total_turns = max(turn_counter, (len(dialogue) + 1) // 2)
    meta_segs = ["通话体验"]
    if call_result:
        meta_segs.append(call_result)
    if dur_str:
        dur_seg = f"{dur_str}（共 {total_turns} 轮）" if total_turns else dur_str
        meta_segs.append(dur_seg)
    if masked_phone:
        meta_segs.append(f"被叫 {masked_phone}")

    intent_val = str(raw.get("intent_result") or "未判定")
    extracted = raw.get("extracted_vars")
    result_audits: list[dict[str, Any]] = [
        {
            "name": "最终意向标签",
            "actualValue": intent_val,
            "status": "pass",
            "statusLabel": "已自动判定",
            "note": "通话挂机后按当前最新编辑版规则判定",
        }
    ]
    extracted_count = 0
    if isinstance(extracted, dict):
        for k, v in extracted.items():
            extracted_count += 1
            v_str = str(v) if (v is not None and str(v).strip() != "") else "未提及 / 空"
            result_audits.append(
                {
                    "name": str(k),
                    "actualValue": v_str,
                    "status": "pass",
                    "statusLabel": "已结构化提取",
                    "note": "基于本通完整对话自动提取",
                }
            )
    elif isinstance(extracted, list):
        for it in extracted:
            if isinstance(it, dict):
                extracted_count += 1
                k = str(it.get("name") or it.get("key") or f"字段{extracted_count}")
                v = it.get("value")
                v_str = str(v) if (v is not None and str(v).strip() != "") else "未提及 / 空"
                result_audits.append(
                    {
                        "name": k,
                        "actualValue": v_str,
                        "status": "pass",
                        "statusLabel": "已结构化提取",
                        "note": str(it.get("desc") or "基于本通完整对话自动提取"),
                    }
                )

    preset_vars_raw = raw.get("preset_vars") or raw.get("presetVars") or []
    preset_vars: list[dict[str, Any]] = []
    if isinstance(preset_vars_raw, dict):
        preset_vars = [{"name": str(k), "value": str(v)} for k, v in preset_vars_raw.items()]
    elif isinstance(preset_vars_raw, list):
        preset_vars = [p for p in preset_vars_raw if isinstance(p, dict)]

    diag_items: list[dict[str, Any]] = list(raw.get("diagnosisItems") or raw.get("findings") or [])
    if not diag_items:
        for d in dialogue:
            if d.get("faultNote"):
                t_no = d.get("turn") or 1
                diag_items.append(
                    {
                        "severity": "medium",
                        "category": f"第 {t_no} 轮应答待优化",
                        "title": str(d["faultNote"]),
                        "turnJump": f"#turn-{t_no}",
                        "turnLabel": f"定位对话 → 第 {t_no} 轮",
                        "observation": f"第 {t_no} 轮机器人回复「{d.get('text') or ''}」，存在待优化点：{d['faultNote']}。",
                        "suggestion": "建议结合该轮客户真实意图收紧对应场景的承接与推进口径。",
                    }
                )

    has_fault = len(diag_items) > 0
    dur_disp = f" · {dur_str}" if dur_str else ""
    call_summary = str(raw.get("summary") or "").strip()
    return {
        "docPill": "单通通话复盘与内容诊断单",
        "agentName": agent_name,
        "botId": bot_id,
        "callRecordId": call_id,
        "callMeta": " · ".join(meta_segs),
        "recordingUrl": raw.get("recording_url") or "",
        "verdictLabel": f"检出 {len(diag_items)} 项内容待优化" if has_fault else "试听记录已生成 · 流程核对正常",
        "readOnly": True,
        "metrics": [
            {
                "label": "接通状态与总轮次",
                "value": f"{call_result} · {total_turns} 轮" if total_turns else f"{call_result}{dur_disp}",
                "sub": f"通话时长 {dur_str}" if dur_str else (masked_phone or "体验专线直呼"),
                "tone": "brand",
            },
            {
                "label": "内容与规则诊断",
                "value": f"{len(diag_items)} 项待优化" if has_fault else "未检出异常",
                "sub": "已核对逐轮应答与合规基线",
                "tone": "warn" if has_fault else "pass",
            },
            {
                "label": "本通落库意向",
                "value": intent_val,
                "sub": "按当前最新编辑版规则判定",
                "tone": "pass",
            },
            {
                "label": "客户信息提取",
                "value": f"{extracted_count} 项已提取",
                "sub": "满 15 秒有效通话自动复核",
                "tone": "pass",
            },
        ],
        "summary": summary_arg
        or call_summary
        or "已完成本通通话完整逐句转写、内容表现诊断及意向与变量提取核对，请查阅下方完整对话记录。",
        "callSummary": call_summary,
        "diagnosisItems": diag_items,
        "presetVars": preset_vars,
        "dialogue": dialogue,
        "endNote": f"通话结束 · {call_result}" + (f" · 总时长 {dur_str}" if dur_str else ""),
        "resultAudits": result_audits,
        "comparisons": raw.get("comparisons") or ([] if not raw.get("abComparison") else [raw["abComparison"]]),
        "resultDiffs": raw.get("resultDiffs") or [],
    }


def _build_diagnosis_items(data: dict[str, Any], dialogue: list[dict[str, Any]], comparisons: list[dict[str, Any]]) -> list[dict[str, Any]]:
    explicit = data.get("diagnosisItems") or data.get("findings")
    if isinstance(explicit, list) and len(explicit) > 0:
        return explicit

    synthesized: list[dict[str, Any]] = []
    for idx, turn_item in enumerate(dialogue, 1):
        if turn_item.get("faultNote") or turn_item.get("isFault"):
            t_no = _extract_turn_no(turn_item, (idx + 1) // 2)
            note_txt = str(turn_item.get("faultNote") or data.get("problemLocationSub") or "该轮应答口径偏离预期")
            sug_txt = ""
            if comparisons and comparisons[0].get("changeSummary"):
                sug_txt = str(comparisons[0]["changeSummary"])
            else:
                sug_txt = "建议针对该轮客户诉求明确应答边界与承接话术，避免机械追问或偏离目标。"
            synthesized.append(
                {
                    "severity": "high" if not synthesized else "medium",
                    "category": str(data.get("rootCauseCategory") or f"第 {t_no} 轮应答诊断"),
                    "title": note_txt,
                    "turnJump": f"#turn-{t_no}",
                    "turnLabel": f"定位对话 → 第 {t_no} 轮",
                    "observation": f"第 {t_no} 轮机器人回复：「{turn_item.get('text') or ''}」。{note_txt}",
                    "suggestion": sug_txt,
                }
            )

    if not synthesized and (data.get("problemLocation") or data.get("rootCauseCategory")):
        sug_txt = (
            str(comparisons[0].get("changeSummary"))
            if (comparisons and comparisons[0].get("changeSummary"))
            else str(data.get("summary") or "建议按业务规范收紧对应话术或意向规则。")
        )
        synthesized.append(
            {
                "severity": "medium",
                "category": str(data.get("rootCauseCategory") or "话术规则诊断"),
                "title": str(data.get("problemLocationSub") or data.get("problemLocation") or "单通内容待优化项"),
                "turnJump": "#sec-transcript",
                "turnLabel": "查看完整对话 ↓",
                "observation": str(data.get("rootCauseSub") or data.get("summary") or "已结合本通对话上下文定位触发原因。"),
                "suggestion": sug_txt,
            }
        )

    for rc in data.get("resultChecks") or []:
        if rc.get("changed") and rc.get("beforeValue") and rc.get("afterValue"):
            name_str = str(rc.get("name") or "意向/提取项")
            reason_str = str(rc.get("beforeReason") or "原判定规则优先级或提取口径存在偏差")
            after_note = str(rc.get("afterNote") or f"优化规则使该项准确归入 {rc.get('afterValue')}")
            synthesized.append(
                {
                    "severity": "medium",
                    "category": f"{name_str}偏差",
                    "title": f"{name_str}本通结果为 {rc.get('beforeValue')}（预期应为 {rc.get('afterValue')}）",
                    "turnJump": "#sec-result",
                    "turnLabel": "查看意向与提取表 ↓",
                    "observation": reason_str,
                    "suggestion": after_note,
                }
            )
    return synthesized


def _build_result_audits(data: dict[str, Any]) -> list[dict[str, Any]]:
    audits = data.get("resultAudits") or data.get("singleModeResults")
    if isinstance(audits, list) and len(audits) > 0:
        out = []
        for a in audits:
            out.append(
                {
                    "name": a.get("name") or "—",
                    "actualValue": a.get("actualValue") if a.get("actualValue") is not None else (a.get("currentValue") or "—"),
                    "status": a.get("status") or "pass",
                    "statusLabel": a.get("statusLabel") or "核对正常",
                    "note": a.get("note") if a.get("note") is not None else (a.get("statusNote") or ""),
                }
            )
        return out

    from_checks: list[dict[str, Any]] = []
    for rc in data.get("resultChecks") or []:
        changed = bool(rc.get("changed"))
        actual_v = rc.get("actualValue") or rc.get("beforeValue") or rc.get("afterValue") or "—"
        if changed:
            exp_v = rc.get("afterValue")
            exp_hint = f"（预期：{exp_v}）" if exp_v else ""
            note_txt = f"{rc.get('beforeReason') or '与对话实际达成意向存在偏差'}{exp_hint}"
            from_checks.append(
                {
                    "name": rc.get("name") or "—",
                    "actualValue": actual_v,
                    "status": "medium",
                    "statusLabel": "存在偏差",
                    "note": note_txt,
                }
            )
        else:
            from_checks.append(
                {
                    "name": rc.get("name") or "—",
                    "actualValue": actual_v,
                    "status": "pass",
                    "statusLabel": "核对准确",
                    "note": rc.get("beforeReason") or rc.get("afterNote") or "与本通真实对话内容一致",
                }
            )
    return from_checks


def render(data: dict[str, Any]) -> str:
    doc_pill = str(data.get("docPill") or "单通通话复盘与内容诊断单")
    agent_name = str(data.get("agentName") or data.get("title") or doc_pill)
    bot_id = str(data.get("botId") or data.get("targetBotId") or data.get("bot_id") or "")
    call_id = str(data.get("callRecordId") or data.get("callId") or data.get("call_id") or "—")
    call_meta = str(data.get("callMeta") or "单通完整对话与内容诊断")
    read_only = bool(data.get("readOnly", False))
    recording_url = str(data.get("recordingUrl") or data.get("recording_url") or "").strip()

    bj_tz = datetime.timezone(datetime.timedelta(hours=8))
    generated_at = str(data.get("generatedAt") or datetime.datetime.now(bj_tz).strftime("%Y-%m-%d %H:%M（北京时间）"))

    raw_dialogue = data.get("dialogue") or data.get("transcript") or []
    dialogue: list[dict[str, Any]] = [d for d in raw_dialogue if isinstance(d, dict)]

    # Optional Tab 2 inputs (strictly non-mandatory)
    comparisons = list(data.get("comparisons") or ([] if not data.get("abComparison") else [data["abComparison"]]))
    result_diffs = list(data.get("resultDiffs") or [])
    if not result_diffs:
        for rc in data.get("resultChecks") or []:
            if rc.get("afterValue") is not None and (rc.get("beforeValue") is not None or rc.get("changed")):
                result_diffs.append(rc)
    has_compare = bool(comparisons or result_diffs)

    diagnosis_items = _build_diagnosis_items(data, dialogue, comparisons)
    result_audits = _build_result_audits(data)
    baseline_checks = data.get("baselineChecks")
    if not isinstance(baseline_checks, list):
        baseline_checks = DEFAULT_BASELINES

    # Assign stable turn anchors (#turn-1, #turn-2, ...) across full dialogue
    seen_turns: set[int] = set()
    auto_turn = 0
    max_turn = 0
    transcript_rows: list[str] = []
    for item in dialogue:
        is_bot = str(item.get("speaker") or item.get("role") or "").lower() in ("bot", "assistant", "agent", "ai")
        if item.get("turn") is not None or re.search(r"第\s*\d+\s*轮", str(item.get("meta") or "")):
            t_no = _extract_turn_no(item, max(1, auto_turn))
            auto_turn = max(auto_turn, t_no)
        else:
            if is_bot or auto_turn == 0:
                auto_turn += 1
            t_no = max(1, auto_turn)
        max_turn = max(max_turn, t_no)

        anchor_attr = ""
        anchor_cls = ""
        if t_no not in seen_turns:
            seen_turns.add(t_no)
            anchor_attr = f' id="turn-{t_no}"'
            anchor_cls = " anchor-target"

        is_fault = bool(item.get("isFault") or item.get("faultNote"))
        is_good = bool(item.get("goodNote")) and not is_fault
        row_cls = f"bubble-row is-bot{anchor_cls}" if is_bot else f"bubble-row{anchor_cls}"

        badge_text = str(item.get("turnBadge") or (f"第 {t_no} 轮 · 问题轮次" if is_fault else f"第 {t_no} 轮"))
        meta_raw = str(item.get("meta") or ("Bot" if is_bot else f"客户 · 第 {t_no} 轮"))
        if is_bot:
            speaker_html = f'<span class="speaker-meta"><span class="turn-badge">{esc(badge_text)}</span> {esc(meta_raw)}</span>'
        else:
            speaker_html = f'<span class="speaker-meta">{esc(meta_raw)}</span>'

        if is_bot:
            extra_bub = " is-fault" if is_fault else (" is-good" if is_good else "")
            bub_cls = f"bubble bot-bubble{extra_bub}"
        else:
            bub_cls = "bubble user-bubble"

        note_parts = []
        if item.get("faultNote"):
            note_parts.append(f'<span class="fault-note">⚠ {esc(item["faultNote"])}</span>')
        if item.get("goodNote"):
            note_parts.append(f'<span class="good-note">✓ {esc(item["goodNote"])}</span>')

        transcript_rows.append(
            f'<div{anchor_attr} class="{row_cls}">{speaker_html}'
            f'<div class="{bub_cls}">{esc(item.get("text") or "")}</div>{"".join(note_parts)}</div>'
        )

    if data.get("endNote"):
        transcript_rows.append(f'<div class="turn-divider">{esc(data["endNote"])}</div>')

    total_turns = int(data.get("totalTurns") or max_turn or ((len(dialogue) + 1) // 2))
    issue_count = len(diagnosis_items)

    # Verdict badge
    if data.get("verdictLabel"):
        verdict_label = str(data["verdictLabel"])
        verdict_is_pass = issue_count == 0
    elif issue_count == 0:
        verdict_label = "通话流程与结果核对正常"
        verdict_is_pass = True
    elif has_compare and not read_only:
        verdict_label = f"检出 {issue_count} 项待优化 · 已附优化对比"
        verdict_is_pass = False
    else:
        verdict_label = f"检出 {issue_count} 项内容待优化"
        verdict_is_pass = False
    verdict_cls = "verdict-badge is-pass" if verdict_is_pass else "verdict-badge"

    # Top 4 metrics
    custom_metrics = data.get("metrics")
    if isinstance(custom_metrics, list) and len(custom_metrics) >= 4:
        m_boxes = []
        for m in custom_metrics[:4]:
            tone = str(m.get("tone") or "default")
            tone_cls = (
                "metric-box is-brand"
                if tone == "brand"
                else ("metric-box is-warn" if tone == "warn" else ("metric-box is-pass" if tone == "pass" else "metric-box"))
            )
            m_boxes.append(
                f'<div class="{tone_cls}">'
                f'<span class="metric-label">{esc(m.get("label") or "")}</span>'
                f'<div class="metric-val-text">{esc(m.get("value") or "—")}</div>'
                f'<span class="metric-sub">{esc(m.get("sub") or "")}</span>'
                "</div>"
            )
        metrics_html = "".join(m_boxes)
    else:
        turn_val = f"共 {total_turns} 轮对话" if total_turns else "单通完整还原"
        turn_sub = str(data.get("sceneTurnRange") or f"共 {len(dialogue)} 条逐句记录")
        diag_val = f"{issue_count} 项待优化" if issue_count else "未检出异常"
        diag_sub = str(data.get("problemLocation") or data.get("rootCauseCategory") or "逐轮内容与规则核查")
        diag_cls = "metric-box is-warn" if issue_count else "metric-box is-pass"

        intent_disp = str(data.get("finalIntentSummary") or (result_audits[0]["actualValue"] if result_audits else "正常判定"))
        intent_has_warn = any(a.get("status") in ("warn", "medium", "danger", "high") for a in result_audits[:1])
        intent_cls = "metric-box is-warn" if intent_has_warn else "metric-box is-pass"
        intent_sub = str(data.get("finalIntentSub") or ("存在档位偏差" if intent_has_warn else "意向标签核对一致"))

        ext_val = str(data.get("extractionSummary") or (f"{max(0, len(result_audits) - 1)} 项提取核对" if len(result_audits) > 1 else "结果核对完成"))
        ext_sub = str(data.get("extractionSub") or ("已附优化前后对比 Tab" if has_compare else "挂机回传结果逐项核对"))
        metrics_html = (
            f'<div class="metric-box is-brand"><span class="metric-label">完整对话规模</span>'
            f'<div class="metric-val-text num">{esc(turn_val)}</div><span class="metric-sub">{esc(turn_sub)}</span></div>'
            f'<div class="{diag_cls}"><span class="metric-label">内容与规则诊断</span>'
            f'<div class="metric-val-text">{esc(diag_val)}</div><span class="metric-sub">{esc(diag_sub)}</span></div>'
            f'<div class="{intent_cls}"><span class="metric-label">本通落库意向</span>'
            f'<div class="metric-val-text">{esc(intent_disp)}</div><span class="metric-sub">{esc(intent_sub)}</span></div>'
            f'<div class="metric-box is-pass"><span class="metric-label">信息提取与复盘</span>'
            f'<div class="metric-val-text">{esc(ext_val)}</div><span class="metric-sub">{esc(ext_sub)}</span></div>'
        )

    summary_label = str(data.get("summaryLabel") or "本通整体诊断结论")
    summary_text = str(data.get("summary") or "已完成本通通话全轮次对话还原、内容应答诊断及挂机结果核对。")

    meta_parts = []
    if bot_id:
        meta_parts.append(f'<span>语音 Agent ID <span class="id-chip">{esc(bot_id)}</span></span>')
    meta_parts.append(f'<span>通话记录 ID <span class="id-chip">{esc(call_id)}</span></span>')
    if call_meta:
        meta_parts.append(f"<span><strong>通话信息：</strong>{esc(call_meta)}</span>")

    # Build Tab 1 TOC & sections
    diag_targets = ["sec-overview", "sec-diagnosis"]
    diag_sublinks_html = []
    diag_cards_html = []
    for idx, ditem in enumerate(diagnosis_items, 1):
        did = f"diag-{idx}"
        diag_targets.append(did)
        sev_raw = str(ditem.get("severity") or "medium").lower()
        is_high = sev_raw in ("high", "danger", "p0", "blocker")
        card_cls = "diag-card is-high anchor-target" if is_high else "diag-card is-medium anchor-target"
        pill_cls = "sev-pill high" if is_high else "sev-pill medium"
        dot_cls = "toc-dot high" if is_high else "toc-dot medium"
        cat_txt = str(ditem.get("category") or "内容待优化")
        title_txt = str(ditem.get("title") or f"待优化项 {idx}")
        jump_href = str(ditem.get("turnJump") or "#sec-transcript")
        jump_lbl = str(ditem.get("turnLabel") or "定位对应对话 ↓")
        obs_txt = str(ditem.get("observation") or ditem.get("problem") or "详见下方完整对话现场。")
        sug_txt = str(ditem.get("suggestion") or "建议结合业务目标优化该场景应答口径。")

        diag_sublinks_html.append(
            f'<a class="toc-sublink" href="#{did}" data-target="{did}">'
            f'<span class="{dot_cls}"></span>'
            f'<span class="toc-link-label">1.{idx} {esc(title_txt)}</span></a>'
        )
        diag_cards_html.append(
            f'<article id="{did}" class="{card_cls}">'
            '<div class="diag-card-head">'
            f'<div class="diag-title-wrap"><span class="{pill_cls}">待优化 {idx} · {esc(cat_txt)}</span>'
            f'<h3 class="diag-title">{esc(title_txt)}</h3></div>'
            f'<a class="jump-turn-link" href="{esc(jump_href)}">{esc(jump_lbl)}</a>'
            "</div>"
            '<div class="diag-cols">'
            f'<div class="diag-pane"><div class="diag-pane-label">对话现场表现与原因</div>{esc(obs_txt)}</div>'
            f'<div class="diag-pane suggest"><div class="diag-pane-label">建议优化方向</div>{esc(sug_txt)}</div>'
            "</div></article>"
        )

    if diag_cards_html:
        diag_body_html = f'<div class="diag-list">{"".join(diag_cards_html)}</div>'
    else:
        diag_body_html = (
            '<div class="pass-empty-banner">'
            "<strong>✓ 本通未检出明显话术应答或意向判定异常：</strong>各轮次客户诉求承接自然，业务信息传达与挂机收尾均符合规范。"
            "</div>"
        )

    base_items_html = []
    for b in baseline_checks:
        if isinstance(b, dict):
            base_items_html.append(
                '<div class="base-check-item"><span class="base-check-icon">✓</span>'
                f'<div><strong>{esc(b.get("title") or "")}</strong>{esc(b.get("desc") or "")}</div></div>'
            )
    baseline_grid_html = f'<div class="baseline-checks">{"".join(base_items_html)}</div>' if base_items_html else ""

    diag_heading_suffix = (
        f"（{issue_count} 项待优化 · {len(base_items_html)} 项基线达标）"
        if issue_count
        else f"（未检出异常 · {len(base_items_html)} 项基线达标）"
    )
    sec_diagnosis_html = (
        '<section id="sec-diagnosis" class="section-card anchor-target">'
        '<div class="section-head">'
        f'<h2 class="section-title"><span class="section-index">1</span>单通内容诊断与优化建议{esc(diag_heading_suffix)}</h2>'
        '<span class="section-hint">点击轮次定位按钮可直接跳转至下方完整对话对应位置</span>'
        f"</div>{diag_body_html}{baseline_grid_html}</section>"
    )

    # Tab 1 Section 2: Complete Call Transcript
    diag_targets.append("sec-transcript")
    audio_html = ""
    if recording_url:
        audio_html = (
            '<div class="audio-bar">'
            '<span class="audio-label">通话原声录音回放</span>'
            f'<audio controls preload="metadata" src="{esc(recording_url)}" style="height:34px;flex:1;min-width:220px;"></audio>'
            "</div>"
        )

    preset_vars = data.get("presetVars") or []
    preset_html = ""
    if isinstance(preset_vars, dict):
        preset_vars = [{"name": str(k), "value": str(v)} for k, v in preset_vars.items()]
    if preset_vars:
        chips = "".join(
            f'<span class="kv-chip">{esc(p.get("name") or "")}：<strong>{esc(p.get("value") or "-")}</strong></span>'
            for p in preset_vars
            if isinstance(p, dict)
        )
        preset_html = f'<div class="preset-strip"><strong>本通呼前预置名单信息：</strong>{chips}</div>'

    turn_suffix = f"（全 {total_turns} 轮逐句还原）" if total_turns else "（逐句完整还原）"
    if transcript_rows:
        dlg_html = f'<div class="dialogue-box"><div class="bubble-stream">{"".join(transcript_rows)}</div></div>'
    else:
        dlg_html = '<div class="preset-strip">暂无逐轮对话转写记录</div>'

    sec_transcript_html = (
        '<section id="sec-transcript" class="section-card anchor-target">'
        '<div class="section-head">'
        f'<h2 class="section-title"><span class="section-index">2</span>完整对话记录{esc(turn_suffix)}</h2>'
        '<span class="section-hint">按真实通话先后顺序全量呈现，问题与亮点轮次已就地标注</span>'
        f"</div>{audio_html}{preset_html}{dlg_html}</section>"
    )

    # Tab 1 Section 3: Call Summary, Intent & Extraction Audit
    call_summary_txt = str(data.get("callSummary") or "").strip()
    sec_result_html = ""
    if call_summary_txt or result_audits:
        diag_targets.append("sec-result")
        csum_box = (
            f'<div class="call-summary-box"><strong>系统生成通话小结：</strong>{esc(call_summary_txt)}</div>'
            if call_summary_txt
            else ""
        )
        audit_table = ""
        if result_audits:
            arows = []
            for ra in result_audits:
                st = str(ra.get("status") or "pass").lower()
                if st in ("danger", "high", "fail"):
                    sp_cls = "sev-pill high"
                elif st in ("warn", "medium"):
                    sp_cls = "sev-pill medium"
                else:
                    sp_cls = "sev-pill pass"
                arows.append(
                    f'<tr><td><strong>{esc(ra.get("name") or "-")}</strong></td>'
                    f'<td><strong>{esc(ra.get("actualValue") or "—")}</strong></td>'
                    f'<td><span class="{sp_cls}">{esc(ra.get("statusLabel") or "核对正常")}</span></td>'
                    f'<td>{esc(ra.get("note") or "—")}</td></tr>'
                )
            audit_table = (
                '<div class="table-wrap"><table><thead><tr>'
                '<th style="width:22%;">回传结果项</th><th style="width:26%;">本通实际生成结果</th>'
                '<th style="width:16%;">诊断评估</th><th style="width:36%;">核对依据与诊断说明</th>'
                f'</tr></thead><tbody>{"".join(arows)}</tbody></table></div>'
            )
        sec_result_html = (
            '<section id="sec-result" class="section-card anchor-target">'
            '<div class="section-head">'
            '<h2 class="section-title"><span class="section-index">3</span>通话小结、意向分级与信息提取诊断</h2>'
            '<span class="section-hint">核对挂机后自动生成的业务回传结果是否与完整对话事实一致</span>'
            f"</div>{csum_box}{audit_table}</section>"
        )

    diag_targets.append("sec-next")

    # Build Tab 1 TOC HTML
    sublist_block = f'<div class="toc-sublist">{"".join(diag_sublinks_html)}</div>' if diag_sublinks_html else ""
    diag_count_cls = "toc-count is-warn" if issue_count else "toc-count is-pass"
    diag_count_txt = str(issue_count) if issue_count else "通过"
    turn_badge_toc = f"{total_turns} 轮" if total_turns else str(len(dialogue))

    rail_diag_items = [
        '<a class="toc-link active" href="#sec-overview" data-target="sec-overview"><span class="toc-link-label">通话总览与诊断摘要</span></a>',
        f'<a class="toc-link" href="#sec-diagnosis" data-target="sec-diagnosis"><span class="toc-link-label">1. 内容诊断建议</span><span class="{diag_count_cls}">{esc(diag_count_txt)}</span></a>',
        sublist_block,
        f'<a class="toc-link" href="#sec-transcript" data-target="sec-transcript"><span class="toc-link-label">2. 完整对话记录</span><span class="toc-count">{esc(turn_badge_toc)}</span></a>',
    ]
    mob_diag_items = [
        '<a class="toc-pill-link active" href="#sec-overview" data-target="sec-overview">通话总览</a>',
        f'<a class="toc-pill-link" href="#sec-diagnosis" data-target="sec-diagnosis">1. 内容诊断 ({esc(diag_count_txt)})</a>',
        f'<a class="toc-pill-link" href="#sec-transcript" data-target="sec-transcript">2. 完整对话 ({esc(turn_badge_toc)})</a>',
    ]
    if sec_result_html:
        rail_diag_items.append(
            f'<a class="toc-link" href="#sec-result" data-target="sec-result"><span class="toc-link-label">3. 小结与意向提取</span><span class="toc-count">{len(result_audits)}</span></a>'
        )
        mob_diag_items.append('<a class="toc-pill-link" href="#sec-result" data-target="sec-result">3. 小结与意向提取</a>')
    rail_diag_items.append('<a class="toc-link" href="#sec-next" data-target="sec-next"><span class="toc-link-label">下一步操作指引</span></a>')
    mob_diag_items.append('<a class="toc-pill-link" href="#sec-next" data-target="sec-next">下一步指引</a>')

    # Build Optional Tab 2 (`优化前后对比`) ONLY when comparison data exists
    tabs_bar_html = ""
    panel_compare_html = ""
    rail_compare_html = ""
    mob_compare_html = ""
    comp_targets = ["sec-overview"]

    if has_compare:
        tab1_badge = f"完整 {total_turns} 轮 · {issue_count} 项诊断" if total_turns else f"{issue_count} 项内容诊断"
        tab2_badge = "选配 · 预期效果预览" if read_only else "选配 · 已附重放验证"
        tabs_bar_html = (
            '<div class="view-tabs-bar" role="tablist" aria-label="单通复盘视图切换">'
            '<button type="button" class="view-tab-btn is-active" role="tab" aria-selected="true" data-tab="diagnosis">'
            f'<span>通话内容与诊断</span><span class="tab-pill-badge">{esc(tab1_badge)}</span></button>'
            '<button type="button" class="view-tab-btn" role="tab" aria-selected="false" data-tab="compare">'
            f'<span>优化前后对比</span><span class="tab-pill-badge">{esc(tab2_badge)}</span></button>'
            "</div>"
        )

        comp_sec_no = 0
        ab_sec_html = ""
        if comparisons:
            comp_sec_no += 1
            comp_targets.append("sec-ab")
            blocks = []
            for cmp_item in comparisons:
                chg_banner = (
                    f'<div class="cause-banner"><strong>话术调整要点：</strong>{esc(cmp_item["changeSummary"])}</div>'
                    if cmp_item.get("changeSummary")
                    else ""
                )
                after_tag = "拟调整后 · 预期回复验证" if read_only else "修改后 · 现草稿重放回复"
                blocks.append(
                    f"{chg_banner}"
                    '<div class="ab-grid">'
                    '<div class="ab-card">'
                    '<div class="ab-card-head"><span class="ab-tag before">修改前 · 原通话回复</span>'
                    f'<span class="section-hint">{esc(cmp_item.get("beforeHint") or "")}</span></div>'
                    f'<p class="ab-reply">{esc(cmp_item.get("beforeReply") or "-")}</p>'
                    f'<div class="ab-note">{esc(cmp_item.get("beforeNote") or "")}</div>'
                    "</div>"
                    '<div class="ab-card after">'
                    f'<div class="ab-card-head"><span class="ab-tag after">{after_tag}</span>'
                    f'<span class="section-hint">{esc(cmp_item.get("afterHint") or "同上下文多轮验证一致通过")}</span></div>'
                    f'<p class="ab-reply">{esc(cmp_item.get("afterReply") or "-")}</p>'
                    f'<div class="ab-note">{esc(cmp_item.get("afterNote") or "")}</div>'
                    "</div></div>"
                )
            blocks_joined = '<div style="height:14px;"></div>'.join(blocks)
            ab_sec_html = (
                '<section id="sec-ab" class="section-card anchor-target">'
                '<div class="section-head">'
                f'<h2 class="section-title"><span class="section-index">{comp_sec_no}</span>问题轮次优化前后同现场重放对比</h2>'
                '<span class="section-hint">锁定原通话相同上下文前情，对比优化前后回复表现</span>'
                f"</div>{blocks_joined}</section>"
            )

        diff_sec_html = ""
        if result_diffs:
            comp_sec_no += 1
            comp_targets.append("sec-result-diff")
            drows = []
            for rc in result_diffs:
                changed = bool(rc.get("changed", rc.get("beforeValue") != rc.get("afterValue")))
                old_v = esc(rc.get("beforeValue") or "—")
                old_r = f" {esc(rc['beforeReason'])}" if rc.get("beforeReason") else ""
                new_v = esc(rc.get("afterValue") or "—")
                new_n = f" {esc(rc['afterNote'])}" if rc.get("afterNote") else ""
                old_cell = f'<span class="val-old">{old_v}</span>{old_r}' if changed else f"{old_v}{old_r}"
                new_cell = f'<span class="val-new">{new_v}</span>{new_n}' if changed else f"<strong>{new_v}</strong>{new_n}"
                drows.append(
                    f"<tr><td><strong>{esc(rc.get('name') or '-')}</strong></td>"
                    f"<td>{old_cell}</td><td>{new_cell}</td></tr>"
                )
            diff_sec_html = (
                '<section id="sec-result-diff" class="section-card anchor-target">'
                '<div class="section-head">'
                f'<h2 class="section-title"><span class="section-index">{comp_sec_no}</span>意向分级与提取结果重算对比</h2>'
                '<span class="section-hint">基于本通完整真实对话按优化后规则重新核算</span>'
                "</div>"
                '<div class="table-wrap"><table><thead><tr>'
                '<th style="width:22%;">结果项</th><th style="width:39%;">修改前结果与原因</th><th style="width:39%;">修改后重算结果</th>'
                f'</tr></thead><tbody>{"".join(drows)}</tbody></table></div></section>'
            )

        comp_targets.append("sec-next")
        opt_pill = "待确认写入草稿" if read_only else "最新编辑版草稿已验证通过"
        opt_pill_cls = "sev-pill medium" if read_only else "sev-pill pass"
        panel_compare_html = (
            '<div id="panel-compare" class="tab-panel" role="tabpanel" hidden>'
            '<div class="optional-banner">'
            "<span><strong>选配验证视图：</strong>用于核对本通检出问题在优化前后的同现场重放与结果重算差异；纯查看单通对话复盘时无需此环节。</span>"
            f'<span class="{opt_pill_cls}">{opt_pill}</span></div>'
            f"{ab_sec_html}{diff_sec_html}</div>"
        )

        rail_comp_links = [
            '<a class="toc-link active" href="#sec-overview" data-target="sec-overview"><span class="toc-link-label">通话总览与诊断摘要</span></a>'
        ]
        mob_comp_links = ['<a class="toc-pill-link active" href="#sec-overview" data-target="sec-overview">通话总览</a>']
        c_idx = 0
        if ab_sec_html:
            c_idx += 1
            st_lbl = "待确认" if read_only else "已验证"
            rail_comp_links.append(
                f'<a class="toc-link" href="#sec-ab" data-target="sec-ab"><span class="toc-link-label">{c_idx}. 话术改前 vs 改后</span><span class="toc-count is-pass">{st_lbl}</span></a>'
            )
            mob_comp_links.append(f'<a class="toc-pill-link" href="#sec-ab" data-target="sec-ab">{c_idx}. 话术改前 vs 改后</a>')
        if diff_sec_html:
            c_idx += 1
            rail_comp_links.append(
                f'<a class="toc-link" href="#sec-result-diff" data-target="sec-result-diff"><span class="toc-link-label">{c_idx}. 意向与提取重算</span><span class="toc-count">{len(result_diffs)}</span></a>'
            )
            mob_comp_links.append(f'<a class="toc-pill-link" href="#sec-result-diff" data-target="sec-result-diff">{c_idx}. 意向重算对比</a>')
        rail_comp_links.append('<a class="toc-link" href="#sec-next" data-target="sec-next"><span class="toc-link-label">下一步操作指引</span></a>')
        mob_comp_links.append('<a class="toc-pill-link" href="#sec-next" data-target="sec-next">下一步指引</a>')

        rail_compare_html = f'<nav id="rail-toc-compare" class="toc-nav" hidden>{"".join(rail_comp_links)}</nav>'
        mob_compare_html = f'<div id="mob-toc-compare" class="toc-mobile-group" hidden>{"".join(mob_comp_links)}</div>'

    if data.get("nextStepHint"):
        next_html = esc(data["nextStepHint"])
    elif issue_count == 0:
        next_html = (
            "本通对话流程、意向判定与信息提取表现正常。如试听体验符合预期，可继续拨打测试其他分支场景，或在对话中回复 "
            '<span class="reply-chip">提交发布审核</span> 推进正式上线。'
        )
    elif not has_compare or read_only:
        next_html = (
            "当前已完成单通完整对话还原与内容诊断（尚未修改您的话术草稿）。若认可上述优化方向，可在对话中直接回复 "
            '<span class="reply-chip">按复盘建议优化草稿</span>，由助手自动更新草稿并完成回归验证。'
        )
    else:
        bot_disp = f"（ID {esc(bot_id)}）" if bot_id else ""
        next_html = (
            f"优化方案已保存至 <strong>{esc(agent_name)}{bot_disp}</strong> 的编辑版本草稿（详见「优化前后对比」Tab，不影响线上正在运行的外呼任务）。"
            "您可以点击对话中的详情卡片前往 <strong>「文本测试 / 通话体验」</strong> 再次体验，或回复 "
            '<span class="reply-chip">跑一轮批量测试回归</span> 验证整体稳定性。'
        )

    rail_badge = f"#{esc(bot_id)}" if bot_id else f"#{esc(call_id)}"
    section_map = {f"diag-{i}": "sec-diagnosis" for i in range(1, len(diagnosis_items) + 1)}
    tab_targets_json = json.dumps({"diagnosis": diag_targets, "compare": comp_targets}, ensure_ascii=False)
    section_map_json = json.dumps(section_map, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(agent_name)} — {esc(doc_pill)}</title>
  <style>
    :root {{
      --font-sans: "Inter", "Plus Jakarta Sans", "Source Han Sans SC", -apple-system, BlinkMacSystemFont,
                   "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
      --font-num: "Geist", "Inter", -apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif;
      --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      --bg-page: #f6f7f9; --surface: #ffffff; --surface-subtle: #f8fafc; --surface-muted: #f1f5f9;
      --border: #e5e7eb; --border-subtle: #eef0f4; --border-strong: #cbd5e1;
      --ink: #0f172a; --ink-secondary: #475569; --ink-tertiary: #64748b; --ink-muted: #94a3b8;
      --brand: #0a4dfb; --brand-soft: #f2f6ff; --brand-tint: #f8fbff; --brand-border: #bfdbfe;
      --pass-text: #176b38; --pass-bg: #edf8f1; --pass-border: #b7e4c7;
      --warn-text: #8a5b00; --warn-bg: #fff7e8; --warn-border: #f3d495;
      --danger-text: #a61d24; --danger-bg: #fff1f0; --danger-border: #ffccc7;
      --radius-xl: 18px; --radius-lg: 14px; --radius-md: 10px; --radius-pill: 9999px;
      --shadow-card: 0 1px 2px rgba(15, 23, 42, 0.04), 0 8px 24px -12px rgba(15, 23, 42, 0.08);
      --shadow-subtle: 0 1px 2px rgba(15, 23, 42, 0.03);
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    html, body {{
      margin: 0; padding: 0; background-color: var(--bg-page);
      background-image: radial-gradient(ellipse 68% 360px at 50% 0%, rgba(10, 77, 251, 0.065), rgba(6, 182, 212, 0.025) 48%, transparent 78%);
      background-repeat: no-repeat; color: var(--ink); font-family: var(--font-sans); font-size: 14px; line-height: 1.65; -webkit-font-smoothing: antialiased;
    }}
    .num {{ font-family: var(--font-num); font-variant-numeric: tabular-nums; }}
    .mono {{ font-family: var(--font-mono); font-variant-numeric: tabular-nums; }}
    .page-wrap {{ max-width: 948px; margin: 0 auto; padding: 28px 20px 56px; transition: max-width 160ms ease; }}
    .page-wrap.is-toc-active {{ max-width: 1188px; }}
    .brand-topbar-outer {{ max-width: 912px; margin: 0 auto 14px; }}
    .page-wrap.is-toc-active .brand-topbar-outer {{ max-width: 1160px; }}
    .report-grid {{ display: grid; grid-template-columns: minmax(0, 912px); gap: 20px; align-items: start; justify-content: center; }}
    .page-wrap.is-toc-active .report-grid {{ grid-template-columns: minmax(0, 912px) 228px; }}
    .report-main {{ min-width: 0; }}
    .anchor-target {{ scroll-margin-top: 22px; }}
    .brand-topbar {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 0 4px; flex-wrap: wrap; }}
    .brand-lockup {{ display: inline-flex; align-items: center; gap: 10px; }}
    .brand-logo-svg {{ height: 19px; width: auto; display: block; }}
    .brand-divider {{ width: 1px; height: 14px; background: var(--border-strong); }}
    .brand-product {{ font-size: 13.5px; font-weight: 600; color: var(--ink); }}
    .doc-type-pill {{ display: inline-flex; align-items: center; font-size: 12px; font-weight: 600; color: var(--brand); background: var(--brand-soft); border: 1px solid var(--brand-border); padding: 3px 11px; border-radius: var(--radius-pill); }}
    .topbar-time {{ font-size: 12.5px; color: var(--ink-tertiary); }}
    .toc-rail {{
      display: none; position: sticky; top: 24px; max-height: calc(100vh - 48px); overflow-y: auto;
      background: rgba(255, 255, 255, 0.94); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
      border: 1px solid var(--border); border-radius: var(--radius-lg); padding: 14px 12px 12px; box-shadow: var(--shadow-card);
    }}
    .page-wrap.is-toc-active .toc-rail {{ display: block; }}
    .toc-head {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 0 6px 10px; margin-bottom: 8px; border-bottom: 1px solid var(--border-subtle); font-size: 12px; font-weight: 700; color: var(--ink-secondary); }}
    .toc-head-left {{ display: inline-flex; align-items: center; gap: 6px; }}
    .toc-nav {{ display: flex; flex-direction: column; gap: 2px; }}
    .toc-nav[hidden] {{ display: none !important; }}
    .toc-link {{ position: relative; display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 7px 9px 7px 12px; border-radius: 8px; font-size: 12.5px; line-height: 1.4; font-weight: 500; color: var(--ink-secondary); text-decoration: none; }}
    .toc-link::before {{ content: ""; position: absolute; left: 2px; top: 7px; bottom: 7px; width: 2.5px; border-radius: 2px; background: transparent; }}
    .toc-link:hover {{ background: var(--surface-muted); color: var(--ink); }}
    .toc-link.active {{ background: var(--brand-soft); color: var(--brand); font-weight: 600; }}
    .toc-link.active::before {{ background: var(--brand); }}
    .toc-link-label {{ min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
    .toc-count {{ font-family: var(--font-num); font-size: 11px; font-weight: 600; padding: 1px 6px; border-radius: var(--radius-pill); background: var(--surface-muted); color: var(--ink-tertiary); }}
    .toc-count.is-warn {{ background: var(--warn-bg); color: var(--warn-text); border: 1px solid var(--warn-border); }}
    .toc-count.is-pass {{ background: var(--pass-bg); color: var(--pass-text); border: 1px solid var(--pass-border); }}
    .toc-sublist {{ display: flex; flex-direction: column; gap: 1px; margin: 1px 0 4px 12px; padding-left: 8px; border-left: 1px solid var(--border-subtle); }}
    .toc-sublink {{ display: flex; align-items: center; gap: 6px; padding: 5px 8px; border-radius: 6px; font-size: 12px; color: var(--ink-tertiary); text-decoration: none; }}
    .toc-sublink:hover {{ color: var(--ink); background: var(--surface-subtle); }}
    .toc-sublink.active {{ color: var(--brand); background: var(--brand-tint); font-weight: 600; }}
    .toc-dot {{ width: 5px; height: 5px; flex: 0 0 5px; border-radius: 50%; background: var(--border-strong); }}
    .toc-dot.high {{ background: var(--danger-text); }}
    .toc-dot.medium {{ background: var(--warn-text); }}
    .toc-top-btn {{ margin-top: 8px; padding-top: 8px; border-top: 1px solid var(--border-subtle); display: flex; align-items: center; justify-content: center; gap: 5px; font-size: 12px; color: var(--ink-tertiary); text-decoration: none; padding-bottom: 4px; }}
    .toc-top-btn:hover {{ color: var(--brand); }}
    .toc-mobile-bar {{ display: none; }}
    .toc-mobile-group {{ display: contents; }}
    .toc-mobile-group[hidden] {{ display: none !important; }}
    .hero-card, .section-card {{ background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius-xl); padding: 24px 28px; box-shadow: var(--shadow-card); margin-bottom: 16px; position: relative; }}
    .hero-card {{ border-top: 3px solid var(--brand); }}
    .hero-head {{ display: flex; flex-wrap: wrap; align-items: flex-start; justify-content: space-between; gap: 14px; margin-bottom: 18px; }}
    .hero-title {{ margin: 0 0 8px; font-size: 22px; font-weight: 700; letter-spacing: -0.02em; }}
    .meta-strip {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px 16px; font-size: 13px; color: var(--ink-tertiary); }}
    .meta-strip strong {{ color: var(--ink-secondary); font-weight: 600; }}
    .id-chip {{ font-family: var(--font-mono); font-size: 12px; font-weight: 600; color: var(--ink-secondary); background: var(--surface-muted); border: 1px solid var(--border); padding: 1px 8px; border-radius: 6px; }}
    .verdict-badge {{ display: inline-flex; align-items: center; gap: 7px; font-size: 12.5px; font-weight: 600; padding: 6px 14px; border-radius: var(--radius-pill); white-space: nowrap; color: var(--warn-text); background: var(--warn-bg); border: 1px solid var(--warn-border); }}
    .verdict-badge.is-pass {{ color: var(--pass-text); background: var(--pass-bg); border: 1px solid var(--pass-border); }}
    .badge-dot {{ width: 7px; height: 7px; border-radius: 50%; background: currentColor; }}
    .metrics-grid {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin-bottom: 16px; }}
    .metric-box {{ background: var(--surface-subtle); border: 1px solid var(--border-subtle); border-radius: var(--radius-lg); padding: 14px 16px; }}
    .metric-box.is-brand {{ background: linear-gradient(180deg, #f4f8ff 0%, #ffffff 100%); border-color: var(--brand-border); }}
    .metric-box.is-warn {{ background: linear-gradient(180deg, #fffaf0 0%, #ffffff 100%); border-color: var(--warn-border); }}
    .metric-box.is-pass {{ background: linear-gradient(180deg, #f3faf6 0%, #ffffff 100%); border-color: var(--pass-border); }}
    .metric-label {{ font-size: 12px; font-weight: 500; color: var(--ink-tertiary); }}
    .metric-val-text {{ font-size: 16px; font-weight: 700; color: var(--ink); margin-top: 6px; line-height: 1.3; }}
    .metric-box.is-brand .metric-val-text {{ color: var(--brand); }}
    .metric-box.is-warn .metric-val-text {{ color: var(--warn-text); }}
    .metric-box.is-pass .metric-val-text {{ color: var(--pass-text); }}
    .metric-sub {{ display: block; margin-top: 3px; font-size: 12px; color: var(--ink-tertiary); }}
    .summary-banner {{ background: var(--brand-soft); border: 1px solid var(--brand-border); border-radius: var(--radius-lg); padding: 14px 18px; display: flex; align-items: flex-start; gap: 12px; }}
    .summary-icon {{ width: 28px; height: 28px; flex: 0 0 28px; border-radius: 8px; background: var(--brand); color: #ffffff; display: inline-flex; align-items: center; justify-content: center; margin-top: 1px; }}
    .summary-label {{ font-size: 12px; font-weight: 700; color: var(--brand); margin-bottom: 3px; }}
    .summary-text {{ margin: 0; font-size: 13.5px; color: var(--ink); line-height: 1.65; white-space: pre-wrap; }}
    .view-tabs-bar {{ background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius-lg); padding: 6px; margin-bottom: 16px; box-shadow: var(--shadow-subtle); display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }}
    .view-tab-btn {{ appearance: none; border: 1px solid transparent; background: transparent; color: var(--ink-secondary); border-radius: 10px; padding: 10px 16px; font-family: inherit; font-size: 13.5px; font-weight: 600; cursor: pointer; display: flex; align-items: center; justify-content: center; gap: 8px; transition: all 140ms ease; }}
    .view-tab-btn:hover {{ background: var(--surface-subtle); color: var(--ink); }}
    .view-tab-btn.is-active {{ background: var(--brand); color: #ffffff; box-shadow: 0 2px 8px rgba(10, 77, 251, 0.22); }}
    .tab-pill-badge {{ font-size: 11px; font-weight: 600; padding: 1px 8px; border-radius: var(--radius-pill); background: var(--surface-muted); color: var(--ink-tertiary); }}
    .view-tab-btn.is-active .tab-pill-badge {{ background: rgba(255, 255, 255, 0.2); color: #ffffff; }}
    .tab-panel[hidden] {{ display: none !important; }}
    .section-head {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; padding-bottom: 14px; margin-bottom: 18px; border-bottom: 1px solid var(--border-subtle); }}
    .section-title {{ margin: 0; font-size: 16px; font-weight: 700; display: flex; align-items: center; gap: 9px; }}
    .section-index {{ display: inline-flex; align-items: center; justify-content: center; width: 23px; height: 23px; border-radius: 7px; background: var(--brand-soft); border: 1px solid var(--brand-border); color: var(--brand); font-family: var(--font-num); font-size: 12.5px; font-weight: 700; }}
    .section-hint {{ font-size: 12.5px; color: var(--ink-tertiary); }}
    .diag-list {{ display: flex; flex-direction: column; gap: 14px; margin-bottom: 16px; }}
    .diag-card {{ border: 1px solid var(--border); border-radius: var(--radius-lg); background: var(--surface); overflow: hidden; }}
    .diag-card.is-high {{ border-color: var(--danger-border); }}
    .diag-card.is-medium {{ border-color: var(--warn-border); }}
    .diag-card-head {{ padding: 13px 16px; background: var(--surface-subtle); border-bottom: 1px solid var(--border-subtle); display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; }}
    .diag-card.is-high .diag-card-head {{ background: #fff9f8; border-bottom-color: var(--danger-border); }}
    .diag-card.is-medium .diag-card-head {{ background: #fffcf5; border-bottom-color: var(--warn-border); }}
    .diag-title-wrap {{ display: flex; align-items: center; flex-wrap: wrap; gap: 8px; }}
    .sev-pill {{ font-size: 11.5px; font-weight: 700; padding: 2px 9px; border-radius: var(--radius-pill); white-space: nowrap; }}
    .sev-pill.high {{ color: var(--danger-text); background: var(--danger-bg); border: 1px solid var(--danger-border); }}
    .sev-pill.medium {{ color: var(--warn-text); background: var(--warn-bg); border: 1px solid var(--warn-border); }}
    .sev-pill.pass {{ color: var(--pass-text); background: var(--pass-bg); border: 1px solid var(--pass-border); }}
    .diag-title {{ margin: 0; font-size: 14.5px; font-weight: 700; color: var(--ink); }}
    .jump-turn-link {{ font-size: 12px; font-weight: 600; color: var(--brand); background: var(--brand-soft); border: 1px solid var(--brand-border); padding: 2px 10px; border-radius: var(--radius-pill); text-decoration: none; white-space: nowrap; }}
    .jump-turn-link:hover {{ background: #e5edff; }}
    .diag-cols {{ display: grid; grid-template-columns: 1fr 1.12fr; gap: 12px; padding: 14px 16px 16px; }}
    .diag-pane {{ background: var(--surface-subtle); border: 1px solid var(--border-subtle); border-radius: var(--radius-md); padding: 11px 13px; font-size: 13.5px; color: var(--ink-secondary); line-height: 1.6; white-space: pre-wrap; }}
    .diag-pane.suggest {{ background: var(--brand-tint); border-color: var(--brand-border); color: #1e293b; }}
    .diag-pane-label {{ font-size: 12px; font-weight: 700; color: var(--ink-secondary); margin-bottom: 4px; }}
    .diag-pane.suggest .diag-pane-label {{ color: var(--brand); }}
    .pass-empty-banner {{ background: var(--pass-bg); border: 1px solid var(--pass-border); color: var(--pass-text); border-radius: var(--radius-md); padding: 12px 15px; margin-bottom: 14px; font-size: 13.5px; }}
    .baseline-checks {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }}
    .base-check-item {{ display: flex; align-items: flex-start; gap: 9px; padding: 10px 13px; border-radius: var(--radius-md); border: 1px solid var(--pass-border); background: linear-gradient(180deg, #f6fcf8 0%, #ffffff 100%); font-size: 12.5px; color: var(--ink-secondary); }}
    .base-check-icon {{ width: 18px; height: 18px; flex: 0 0 18px; border-radius: 50%; background: var(--pass-bg); border: 1px solid var(--pass-border); color: var(--pass-text); display: inline-flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 700; margin-top: 1px; }}
    .base-check-item strong {{ color: var(--ink); display: block; font-size: 13px; margin-bottom: 1px; }}
    .audio-bar {{ display: flex; flex-wrap: wrap; align-items: center; gap: 12px; padding: 10px 14px; background: var(--brand-tint); border: 1px solid var(--brand-border); border-radius: var(--radius-md); margin-bottom: 12px; }}
    .audio-label {{ font-size: 12.5px; font-weight: 700; color: var(--brand); white-space: nowrap; }}
    .preset-strip {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; padding: 10px 14px; background: var(--surface-subtle); border: 1px solid var(--border-subtle); border-radius: var(--radius-md); margin-bottom: 14px; font-size: 12.5px; color: var(--ink-secondary); }}
    .kv-chip {{ background: #ffffff; border: 1px solid var(--border); border-radius: 6px; padding: 2px 9px; font-size: 12px; color: var(--ink); }}
    .dialogue-box {{ background: #f8fafd; border: 1px solid var(--border-subtle); border-radius: var(--radius-lg); padding: 16px 18px; }}
    .bubble-stream {{ display: flex; flex-direction: column; gap: 12px; }}
    .turn-divider {{ text-align: center; font-size: 11.5px; color: var(--ink-tertiary); background: var(--surface-muted); border: 1px solid var(--border-subtle); padding: 3px 12px; border-radius: var(--radius-pill); align-self: center; margin: 2px 0; }}
    .bubble-row {{ display: flex; flex-direction: column; align-items: flex-start; }}
    .bubble-row.is-bot {{ align-items: flex-end; }}
    .speaker-meta {{ font-size: 11.5px; color: var(--ink-tertiary); margin-bottom: 4px; padding: 0 4px; display: inline-flex; align-items: center; gap: 6px; }}
    .turn-badge {{ font-family: var(--font-mono); font-size: 10.5px; font-weight: 600; color: var(--ink-secondary); background: #ffffff; border: 1px solid var(--border); padding: 0 6px; border-radius: 4px; }}
    .bubble {{ width: fit-content; max-width: 78%; padding: 10px 14px; border-radius: 12px; font-size: 13.5px; line-height: 1.6; white-space: pre-wrap; }}
    .bubble.user-bubble {{ background: #ffffff; border: 1px solid var(--border); color: var(--ink); border-top-left-radius: 4px; box-shadow: var(--shadow-subtle); }}
    .bubble.bot-bubble {{ background: var(--brand-soft); border: 1px solid var(--brand-border); color: #1e293b; border-top-right-radius: 4px; }}
    .bubble.bot-bubble.is-fault {{ background: #fff8f7; border: 1.5px solid var(--danger-border); color: #7f1d1d; }}
    .bubble.bot-bubble.is-good {{ border-color: var(--pass-border); background: #f3faf6; }}
    .fault-note {{ margin-top: 5px; max-width: 78%; font-size: 12px; font-weight: 600; color: var(--danger-text); background: #fff1f0; border: 1px solid var(--danger-border); padding: 4px 10px; border-radius: 8px; }}
    .good-note {{ margin-top: 5px; max-width: 78%; font-size: 12px; font-weight: 500; color: var(--pass-text); }}
    .call-summary-box {{ background: var(--surface-subtle); border: 1px solid var(--border); border-radius: var(--radius-md); padding: 12px 15px; margin-bottom: 14px; font-size: 13.5px; color: var(--ink-secondary); white-space: pre-wrap; }}
    .call-summary-box strong {{ color: var(--ink); }}
    .table-wrap {{ width: 100%; overflow-x: auto; border: 1px solid var(--border); border-radius: var(--radius-md); }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; background: var(--surface); }}
    th {{ text-align: left; background: var(--surface-subtle); color: var(--ink-secondary); font-weight: 600; padding: 11px 13px; border-bottom: 1px solid var(--border); white-space: nowrap; }}
    td {{ padding: 11px 13px; border-bottom: 1px solid var(--border-subtle); vertical-align: top; color: var(--ink-secondary); }}
    tr:last-child td {{ border-bottom: none; }}
    .optional-banner {{ background: var(--surface-subtle); border: 1px dashed var(--border-strong); border-radius: var(--radius-md); padding: 11px 15px; margin-bottom: 16px; font-size: 12.5px; color: var(--ink-tertiary); display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; }}
    .cause-banner {{ background: var(--surface-subtle); border: 1px solid var(--border); border-radius: var(--radius-md); padding: 13px 16px; margin-bottom: 14px; font-size: 13.5px; color: var(--ink-secondary); white-space: pre-wrap; }}
    .cause-banner strong {{ color: var(--ink); }}
    .ab-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
    .ab-card {{ border-radius: var(--radius-lg); padding: 16px 18px; border: 1px solid var(--border); background: var(--surface-subtle); display: flex; flex-direction: column; gap: 10px; }}
    .ab-card.after {{ background: linear-gradient(180deg, #f3faf6 0%, #ffffff 100%); border-color: var(--pass-border); }}
    .ab-card-head {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; }}
    .ab-tag {{ font-size: 12px; font-weight: 700; padding: 2px 10px; border-radius: var(--radius-pill); }}
    .ab-tag.before {{ color: var(--danger-text); background: var(--danger-bg); border: 1px solid var(--danger-border); }}
    .ab-tag.after {{ color: var(--pass-text); background: var(--pass-bg); border: 1px solid var(--pass-border); }}
    .ab-reply {{ margin: 0; padding: 11px 13px; border-radius: 10px; background: #ffffff; border: 1px solid var(--border-subtle); font-size: 13.5px; color: var(--ink); line-height: 1.6; white-space: pre-wrap; }}
    .ab-card.after .ab-reply {{ border-color: var(--pass-border); }}
    .ab-note {{ font-size: 12.5px; color: var(--ink-tertiary); }}
    .ab-card.after .ab-note {{ color: var(--pass-text); font-weight: 500; }}
    .val-old {{ color: var(--danger-text); text-decoration: line-through; margin-right: 6px; }}
    .val-new {{ color: var(--pass-text); font-weight: 700; }}
    .action-footer {{ background: var(--surface); border: 1px solid var(--brand-border); border-radius: var(--radius-xl); padding: 20px 24px; box-shadow: var(--shadow-card); }}
    .action-title {{ margin: 0 0 6px; font-size: 15px; font-weight: 700; display: flex; align-items: center; gap: 8px; }}
    .action-desc {{ margin: 0; font-size: 13.5px; color: var(--ink-secondary); line-height: 1.65; }}
    .reply-chip {{ display: inline-block; font-size: 12.5px; font-weight: 600; color: var(--brand); background: var(--brand-soft); border: 1px solid var(--brand-border); padding: 1px 9px; border-radius: 6px; margin: 0 2px; }}
    .brand-foot-note {{ text-align: center; font-size: 12px; color: var(--ink-muted); margin-top: 20px; }}
    @media (max-height: 559px) {{
      .page-wrap.is-toc-active {{ max-width: 948px; }}
      .page-wrap.is-toc-active .report-grid {{ grid-template-columns: minmax(0, 912px); }}
      .page-wrap.is-toc-active .toc-rail, .page-wrap.is-toc-active .toc-mobile-bar {{ display: none !important; }}
    }}
    @media (max-width: 1120px) {{
      .page-wrap, .page-wrap.is-toc-active {{ max-width: 940px; }}
      .report-grid, .page-wrap.is-toc-active .report-grid {{ grid-template-columns: minmax(0, 1fr); }}
      .toc-rail, .page-wrap.is-toc-active .toc-rail {{ display: none; }}
      .page-wrap.is-toc-active .toc-mobile-bar {{
        position: sticky; top: 0; z-index: 30; display: flex; align-items: center; gap: 6px;
        overflow-x: auto; padding: 9px 12px; margin-bottom: 14px; background: rgba(255, 255, 255, 0.94);
        backdrop-filter: blur(10px); border: 1px solid var(--border); border-radius: var(--radius-md);
        box-shadow: var(--shadow-subtle); scrollbar-width: none;
      }}
      .toc-mobile-bar::-webkit-scrollbar {{ display: none; }}
      .toc-pill-link {{ display: inline-flex; align-items: center; padding: 4px 11px; border-radius: var(--radius-pill); font-size: 12.5px; font-weight: 500; color: var(--ink-secondary); background: var(--surface-subtle); border: 1px solid var(--border-subtle); text-decoration: none; white-space: nowrap; }}
      .toc-pill-link.active {{ color: var(--brand); background: var(--brand-soft); border-color: var(--brand-border); font-weight: 600; }}
      .anchor-target {{ scroll-margin-top: 66px; }}
    }}
    @media (max-width: 720px) {{
      .metrics-grid, .diag-cols, .baseline-checks, .ab-grid, .view-tabs-bar {{ grid-template-columns: 1fr; }}
      .bubble, .fault-note, .good-note {{ max-width: 92%; }}
      .hero-card, .section-card {{ padding: 18px 16px; }}
    }}
  </style>
</head>
<body id="page-top">
  <div id="page-wrap" class="page-wrap is-toc-active">
    <div class="brand-topbar brand-topbar-outer">
      <div class="brand-lockup">
        {ZHIVITA_LOGO_SVG}
        <span class="brand-divider"></span>
        <span class="brand-product">Voice Agent</span>
        <span class="doc-type-pill">{esc(doc_pill)}</span>
      </div>
      <div class="topbar-time num">复盘时间：{esc(generated_at)}</div>
    </div>

    <nav class="toc-mobile-bar" aria-label="报告模块快捷导航">
      <div id="mob-toc-diagnosis" class="toc-mobile-group">{"".join(mob_diag_items)}</div>
      {mob_compare_html}
    </nav>

    <div class="report-grid">
      <main id="report-main" class="report-main">
        <header id="sec-overview" class="hero-card anchor-target">
          <div class="hero-head">
            <div>
              <h1 class="hero-title">{esc(agent_name)}</h1>
              <div class="meta-strip">{"".join(meta_parts)}</div>
            </div>
            <span class="{verdict_cls}"><span class="badge-dot"></span>{esc(verdict_label)}</span>
          </div>

          <div class="metrics-grid">{metrics_html}</div>

          <div class="summary-banner">
            <div class="summary-icon" aria-hidden="true">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                <polyline points="14 2 14 8 20 8"></polyline>
                <line x1="16" y1="13" x2="8" y2="13"></line>
                <line x1="16" y1="17" x2="8" y2="17"></line>
              </svg>
            </div>
            <div>
              <div class="summary-label">{esc(summary_label)}</div>
              <p class="summary-text">{esc(summary_text)}</p>
            </div>
          </div>
        </header>

        {tabs_bar_html}
        <div id="panel-diagnosis" class="tab-panel" role="tabpanel">
          {sec_diagnosis_html}
          {sec_transcript_html}
          {sec_result_html}
        </div>
        {panel_compare_html}

        <footer id="sec-next" class="action-footer anchor-target">
          <h3 class="action-title">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#0a4dfb" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
              <polyline points="9 11 12 14 22 4"></polyline>
              <path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"></path>
            </svg>
            下一步操作指引
          </h3>
          <p class="action-desc">{next_html}</p>
        </footer>
        <div class="brand-foot-note">ZhiVita Voice Agent · 单通通话完整还原与内容诊断报告</div>
      </main>

      <aside class="toc-rail" aria-label="报告模块导航">
        <div class="toc-head">
          <span class="toc-head-left">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#0a4dfb" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">
              <line x1="8" y1="6" x2="21" y2="6"></line><line x1="8" y1="12" x2="21" y2="12"></line><line x1="8" y1="18" x2="21" y2="18"></line>
              <line x1="3" y1="6" x2="3.01" y2="6"></line><line x1="3" y1="12" x2="3.01" y2="12"></line><line x1="3" y1="18" x2="3.01" y2="18"></line>
            </svg>
            <span>模块导航</span>
          </span>
          <span class="mono" style="font-size:11px;color:var(--ink-muted);font-weight:500;">{rail_badge}</span>
        </div>
        <nav id="rail-toc-diagnosis" class="toc-nav">{"".join(rail_diag_items)}</nav>
        {rail_compare_html}
        <a class="toc-top-btn" href="#page-top">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
            <polyline points="18 15 12 9 6 15"></polyline>
          </svg>
          <span>回到顶部</span>
        </a>
      </aside>
    </div>
  </div>

  <script>
    (function () {{
      var wrap = document.getElementById("page-wrap");
      var mainEl = document.getElementById("report-main");
      var tabButtons = Array.prototype.slice.call(document.querySelectorAll(".view-tab-btn[data-tab]"));
      var panelDiag = document.getElementById("panel-diagnosis");
      var panelComp = document.getElementById("panel-compare");
      var railDiag = document.getElementById("rail-toc-diagnosis");
      var railComp = document.getElementById("rail-toc-compare");
      var mobDiag = document.getElementById("mob-toc-diagnosis");
      var mobComp = document.getElementById("mob-toc-compare");

      var activeTab = "diagnosis";
      var tabTargets = {tab_targets_json};
      var sectionMap = {section_map_json};

      function syncTocVisibility() {{
        if (!wrap || !mainEl) return;
        var vh = window.innerHeight || document.documentElement.clientHeight || 800;
        var contentHeight = mainEl.offsetHeight || 0;
        wrap.classList.toggle("is-toc-active", vh >= 560 && contentHeight >= 860);
      }}

      function getActiveLinks() {{
        var scopes = (activeTab === "compare" && railComp) ? [railComp, mobComp] : [railDiag, mobDiag];
        var out = [];
        scopes.forEach(function (sc) {{
          if (sc) out = out.concat(Array.prototype.slice.call(sc.querySelectorAll("[data-target]")));
        }});
        return out;
      }}

      function setActiveAnchor(id) {{
        var parentSection = sectionMap[id] || id;
        getActiveLinks().forEach(function (el) {{
          var t = el.getAttribute("data-target");
          var isSub = el.classList.contains("toc-sublink");
          el.classList.toggle("active", isSub ? t === id : (t === id || t === parentSection));
        }});
      }}

      function switchTab(nextTab) {{
        if (!panelComp) return;
        activeTab = nextTab === "compare" ? "compare" : "diagnosis";
        var isComp = activeTab === "compare";
        tabButtons.forEach(function (btn) {{
          var hit = btn.getAttribute("data-tab") === activeTab;
          btn.classList.toggle("is-active", hit);
          btn.setAttribute("aria-selected", hit ? "true" : "false");
        }});
        if (panelDiag) panelDiag.hidden = isComp;
        panelComp.hidden = !isComp;
        if (railDiag) railDiag.hidden = isComp;
        if (railComp) railComp.hidden = !isComp;
        if (mobDiag) mobDiag.hidden = isComp;
        if (mobComp) mobComp.hidden = !isComp;
        syncTocVisibility();
        onScroll();
      }}

      tabButtons.forEach(function (btn) {{
        btn.addEventListener("click", function () {{
          switchTab(btn.getAttribute("data-tab"));
        }});
      }});

      if (panelComp && (location.hash === "#tab-compare" || /[?&]tab=compare\\b/.test(location.search || ""))) {{
        switchTab("compare");
      }}

      Array.prototype.slice.call(document.querySelectorAll("[data-target]")).forEach(function (el) {{
        el.addEventListener("click", function () {{
          setActiveAnchor(el.getAttribute("data-target"));
        }});
      }});

      var ticking = false;
      function onScroll() {{
        if (ticking) return;
        ticking = true;
        window.requestAnimationFrame(function () {{
          var ids = tabTargets[activeTab] || tabTargets.diagnosis;
          var current = ids[0];
          for (var i = 0; i < ids.length; i++) {{
            var node = document.getElementById(ids[i]);
            if (node && node.getBoundingClientRect().top <= 120) current = ids[i];
          }}
          if ((window.innerHeight + window.scrollY) >= (document.documentElement.scrollHeight - 24)) {{
            current = ids[ids.length - 1];
          }}
          setActiveAnchor(current);
          ticking = false;
        }});
      }}

      window.addEventListener("scroll", onScroll, {{ passive: true }});
      window.addEventListener("resize", syncTocVisibility, {{ passive: true }});
      if (window.ResizeObserver && mainEl) new ResizeObserver(syncTocVisibility).observe(mainEl);
      syncTocVisibility();
      onScroll();
    }})();
  </script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render single-call full transcript & content diagnosis JSON (or raw zvt call-record JSON) into a static HTML report."
    )
    parser.add_argument("input_json", nargs="?", help="Path to call_diagnosis.json or call_record.json")
    parser.add_argument("--input", dest="input_opt", help="Path to input JSON")
    parser.add_argument("--output", "--out", dest="output", required=True, help="Output HTML file path")
    parser.add_argument("--agent-name", default="", help="Optional Voice Agent display name override")
    parser.add_argument("--summary", default="", help="Optional review summary override")
    parser.add_argument("--fault-turn", type=int, default=None, help="Optional turn index to highlight as fault in raw zvt call-record")
    parser.add_argument("--fault-note", default="", help="Optional fault note attached to --fault-turn")
    args = parser.parse_args()

    in_path = args.input_opt or args.input_json
    if not in_path:
        parser.error("必须提供输入 JSON 路径（--input 或位置参数）")

    raw = json.loads(Path(in_path).read_text(encoding="utf-8"))
    try:
        if _is_raw_zvt_call_record(raw):
            model = normalize_zvt_call_record(
                raw,
                agent_name_arg=args.agent_name,
                summary_arg=args.summary,
                fault_turn=args.fault_turn,
                fault_note=args.fault_note,
            )
        else:
            model = dict(raw)
            if args.agent_name:
                model["agentName"] = args.agent_name
            if args.summary:
                model["summary"] = args.summary
    except ValueError as exc:
        print(json.dumps({"status": "not_ready", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2

    out_html = render(model)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(out_html, encoding="utf-8")
    print(json.dumps({"status": "ok", "output": os.path.abspath(str(out_path))}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
