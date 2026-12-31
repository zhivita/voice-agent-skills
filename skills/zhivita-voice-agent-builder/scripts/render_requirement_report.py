#!/usr/bin/env python3
"""Render agent_requirement_spec.json (v1.0 official schema, with legacy fallback) into a self-contained ZhiVita Voice Agent HTML confirmation report with height-gated module anchor navigation."""

from __future__ import annotations

import argparse
import datetime
import html
import json
import os
import re
import sys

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


def esc(val: object) -> str:
    if val is None:
        return ""
    return html.escape(str(val).replace("\\n", "\n"))


def _format_lead_item(raw: str) -> str:
    text = str(raw).strip()
    for sep in ("：", ":"):
        idx = text.find(sep)
        if 0 < idx <= 18:
            head = esc(text[: idx + 1])
            rest = esc(text[idx + 1 :].lstrip())
            return f"<strong>{head}</strong>{rest}"
    return esc(text)


def render_multiline_or_list(val, tag: str = "ul", css: str = "bullet-list") -> str:
    if not val:
        return '<div class="empty-hint">暂无条目</div>'
    if isinstance(val, str):
        lines = [ln.strip() for ln in val.replace("\\n", "\n").splitlines() if ln.strip()]
        if not lines:
            return '<div class="empty-hint">暂无条目</div>'
        if tag == "ol" and all(re.match(rf"^{i}[.、]\s+", line) for i, line in enumerate(lines, 1)):
            lines = [re.sub(r"^\d+[.、]\s*", "", line) for line in lines]
        if len(lines) == 1:
            return f'<div class="kv-value" style="background:#ffffff;">{esc(lines[0])}</div>'
        lis = [f"<li>{_format_lead_item(ln)}</li>" for ln in lines]
        return f'<{tag} class="{css}">' + "".join(lis) + f"</{tag}>"
    lis = []
    for item in val:
        if isinstance(item, dict):
            title = esc(item.get("title") or item.get("name") or "")
            detail = esc(item.get("detail") or item.get("desc") or item.get("content") or "")
            lis.append(
                f"<li><strong>{title}：</strong>{detail}</li>"
                if (title and detail)
                else f"<li>{title or detail}</li>"
            )
        else:
            lis.append(f"<li>{_format_lead_item(str(item))}</li>")
    return f'<{tag} class="{css}">' + "".join(lis) + f"</{tag}>"


def render_preset_vars(rows) -> str:
    if not rows:
        return '<div class="empty-hint" style="padding:12px;">当前未配置呼前预置变量（仅使用系统必有联系电话）。</div>'
    trs = [
        "<tr>"
        f'<td><span class="code-tag">{esc(r.get("name", ""))}</span></td>'
        f'<td>{esc(r.get("desc") or r.get("description") or "")}</td>'
        f'<td>{esc(r.get("example") or "-")}</td>'
        "</tr>"
        for r in rows
    ]
    return (
        "<table><thead><tr>"
        '<th style="width:24%;">变量名</th><th style="width:50%;">说明</th><th style="width:26%;">示例值</th>'
        "</tr></thead><tbody>" + "".join(trs) + "</tbody></table>"
    )


def render_extract_vars(rows) -> str:
    if not rows:
        return '<div class="empty-hint" style="padding:12px;">当前未配置通话提取变量。</div>'
    trs = [
        "<tr>"
        f'<td><span class="code-tag">{esc(r.get("name", ""))}</span></td>'
        f'<td>{esc(r.get("desc") or r.get("description") or "")}</td>'
        "</tr>"
        for r in rows
    ]
    return (
        "<table><thead><tr>"
        '<th style="width:28%;">变量名</th><th style="width:72%;">提取说明</th>'
        "</tr></thead><tbody>" + "".join(trs) + "</tbody></table>"
    )


def render_intent_tags(rows) -> str:
    if not rows:
        return '<div class="empty-hint" style="padding:12px;">采用系统默认意向标签分级体系（含明确拒绝与通信状态兜底）。</div>'
    builtin_keywords = ("未接通", "停机", "空号", "号码异常", "语音助手", "待筛选", "浅层接通", "一般/浅层")
    trs = []
    for idx, r in enumerate(rows):
        label = r.get("label") or r.get("name") or f"{chr(65 + idx)}"
        cond = r.get("condition") or r.get("desc") or r.get("criteria") or ""
        is_builtin = bool(
            r.get("builtin")
            or r.get("source") == "builtin"
            or any(k in str(label) for k in builtin_keywords)
        )
        pill = (
            '<span class="pill pill-builtin">系统内置</span>'
            if is_builtin
            else '<span class="pill pill-custom">业务意向</span>'
        )
        trs.append(f"<tr><td><strong>{esc(label)}</strong></td><td>{pill}</td><td>{esc(cond)}</td></tr>")
    return (
        "<table><thead><tr>"
        '<th style="width:28%;">意向标签</th><th style="width:16%;">类型</th><th style="width:56%;">判定条件</th>'
        "</tr></thead><tbody>" + "".join(trs) + "</tbody></table>"
    )


def render_attachments(rows) -> str:
    if not rows:
        return '<div class="empty-hint">未关联独立消息附件。</div>'
    chips = []
    for r in rows:
        name = r if isinstance(r, str) else (r.get("name") or "")
        ext = (
            os.path.splitext(name)[1].lstrip(".")
            if isinstance(r, str)
            else (r.get("format") or os.path.splitext(name)[1].lstrip("."))
        ).upper() or "FILE"
        chips.append(
            f'<div class="file-chip"><span class="file-ext">{esc(ext)}</span><span>{esc(name)}</span></div>'
        )
    return '<div class="file-list">' + "".join(chips) + "</div>"


def render_html(spec: dict, agent_name_arg: str = "", cli_gaps=None, cli_attachments=None) -> str:
    basic = spec.get("basicInfo") or {}
    biz = spec.get("businessRequirements") or {}
    cb = spec.get("callbackRequirements") or {}
    expr = biz.get("expression") or {}

    industry = basic.get("industry") or ""
    scene = basic.get("sceneType") or basic.get("scene") or ""
    industry_scene = " · ".join([x for x in [industry, scene] if x]) or "待确认"
    agent_name = (
        agent_name_arg
        or basic.get("agentName")
        or spec.get("name")
        or (f"{industry}{scene}语音助手" if (industry or scene) else "语音 Agent 需求确认单")
    )
    background = basic.get("background") or basic.get("roleSummary") or "待补充"
    goal = basic.get("goal") or biz.get("goal") or spec.get("goal") or "待补充"

    flow_val = biz.get("flow") or biz.get("processSteps") or []
    rules_val = biz.get("rulesAndSpecial") or biz.get("rulesAndRedlines") or []
    special_legacy = biz.get("specialScenarios")
    knowledge = biz.get("knowledge") if "knowledge" in biz else (biz.get("businessKnowledge") or "")

    gaps = list(cli_gaps or []) + list(spec.get("assumptionsAndGaps") or [])
    atts = list(cli_attachments or []) + list(spec.get("referenceAttachments") or [])

    bj_tz = datetime.timezone(datetime.timedelta(hours=8))
    now_str = spec.get("generatedAt") or datetime.datetime.now(bj_tz).strftime("%Y-%m-%d %H:%M（北京时间）")

    target_ids = ["sec-overview"]
    mobile_links = ['<a class="toc-pill-link active" href="#sec-overview" data-target="sec-overview">核心目标</a>']
    rail_links = [
        '<a class="toc-link active" href="#sec-overview" data-target="sec-overview">'
        '<span class="toc-link-label">核心业务目标</span></a>'
    ]

    gaps_html = ""
    if gaps:
        target_ids.append("sec-gaps")
        gap_cnt = len(gaps)
        mobile_links.append(
            f'<a class="toc-pill-link" href="#sec-gaps" data-target="sec-gaps">待确认项 ({gap_cnt})</a>'
        )
        rail_links.append(
            '<a class="toc-link" href="#sec-gaps" data-target="sec-gaps">'
            f'<span class="toc-link-label">待确认项</span><span class="toc-count is-warn">{gap_cnt}</span></a>'
        )
        gaps_html = (
            '<section id="sec-gaps" class="callout-warn anchor-target">'
            f'<h2 class="callout-title">请核对以下 {gap_cnt} 个问题</h2>'
            + render_multiline_or_list(gaps, tag="ol", css="callout-list")
            + "</section>"
        )

    for sec_id, pill_lbl, rail_lbl, badge in [
        ("sec-basic", "1. 基础信息", "1. 基础信息", ""),
        ("sec-biz", "2. 业务要求", "2. 业务要求", ""),
        ("sec-callback", "3. 回传需求", "3. 回传需求", ""),
        ("sec-files", "4. 参考附件", "4. 参考附件", f'<span class="toc-count">{len(atts)}</span>' if atts else ""),
        ("sec-next", "下一步确认", "下一步操作指引", ""),
    ]:
        target_ids.append(sec_id)
        mobile_links.append(f'<a class="toc-pill-link" href="#{sec_id}" data-target="{sec_id}">{pill_lbl}</a>')
        rail_links.append(
            f'<a class="toc-link" href="#{sec_id}" data-target="{sec_id}">'
            f'<span class="toc-link-label">{rail_lbl}</span>{badge}</a>'
        )

    expr_html = ""
    if expr:
        tone = expr.get("personaTone") or "-"
        level = expr.get("proactiveLevel") or "-"
        extra = expr.get("extraTone") or "无特殊补充"
        expr_html = (
            '<div class="block-item">'
            '<div class="block-label">对话表达要求</div>'
            f'<div style="color:var(--ink-secondary);font-size:13.5px;">沟通风格：<strong>{esc(tone)}</strong> ｜ '
            f'推进力度：<strong>{esc(level)}</strong> ｜ 补充要求：{esc(extra)}</div>'
            "</div>"
        )

    special_html = ""
    if special_legacy:
        special_html = (
            f'<div class="block-item"><div class="block-label">特殊场景处理</div>'
            f"{render_multiline_or_list(special_legacy)}</div>"
        )

    if str(knowledge).strip():
        knowledge_html = f'<div class="kv-value" style="background:#ffffff;white-space:pre-wrap;">{esc(knowledge)}</div>'
    elif atts:
        att_names = "、".join(
            f"《{esc(r if isinstance(r, str) else (r.get('name') or '附件'))}》" for r in atts
        )
        knowledge_html = (
            f'<div class="empty-hint">业务知识请参阅 {att_names}。</div>'
        )
    else:
        knowledge_html = (
            '<div class="empty-hint">暂未在文本中提供额外业务知识。构建时不会编造未经确认的价格与政策细节，'
            '后续您可在语音 Agent 详情页「知识库」随时上传业务资料。</div>'
        )

    reply = (
        "请在对话中按编号答复待确认项，并指出需要修改的内容。"
        if gaps else
        '请核对以上内容。确认无误后，在对话中回复 <span class="reply-chip">确认需求</span>，或直接说明修改意见。'
    )
    target_ids_json = json.dumps(target_ids, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(agent_name)} — 语音 Agent 需求确认单</title>
  <style>
    :root {{
      --font-sans: "Inter", "Plus Jakarta Sans", "Source Han Sans SC", -apple-system, BlinkMacSystemFont,
                   "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
      --font-num: "Geist", "Inter", -apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif;
      --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      --bg-page: #f6f7f9;
      --surface: #ffffff;
      --surface-subtle: #f8fafc;
      --surface-muted: #f1f5f9;
      --border: #e5e7eb;
      --border-subtle: #eef0f4;
      --border-strong: #cbd5e1;
      --ink: #0f172a;
      --ink-secondary: #475569;
      --ink-tertiary: #64748b;
      --ink-muted: #94a3b8;
      --brand: #0a4dfb;
      --brand-soft: #f2f6ff;
      --brand-tint: #f8fbff;
      --brand-border: #bfdbfe;
      --pass-text: #176b38;
      --pass-bg: #edf8f1;
      --pass-border: #b7e4c7;
      --warn-text: #8a5b00;
      --warn-bg: #fff7e8;
      --warn-border: #f3d495;
      --danger-text: #a61d24;
      --danger-bg: #fff1f0;
      --danger-border: #ffccc7;
      --radius-xl: 18px;
      --radius-lg: 14px;
      --radius-md: 10px;
      --radius-pill: 9999px;
      --shadow-card: 0 1px 2px rgba(15, 23, 42, 0.04), 0 8px 24px -12px rgba(15, 23, 42, 0.08);
      --shadow-subtle: 0 1px 2px rgba(15, 23, 42, 0.03);
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    html, body {{
      margin: 0;
      padding: 0;
      background-color: var(--bg-page);
      background-image: radial-gradient(ellipse 68% 360px at 50% 0%, rgba(10, 77, 251, 0.065), rgba(6, 182, 212, 0.025) 48%, transparent 78%);
      background-repeat: no-repeat;
      color: var(--ink);
      font-family: var(--font-sans);
      font-size: 14px;
      line-height: 1.65;
      -webkit-font-smoothing: antialiased;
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
      display: none;
      position: sticky;
      top: 24px;
      max-height: calc(100vh - 48px);
      overflow-y: auto;
      background: rgba(255, 255, 255, 0.94);
      backdrop-filter: blur(10px);
      -webkit-backdrop-filter: blur(10px);
      border: 1px solid var(--border);
      border-radius: var(--radius-lg);
      padding: 14px 12px 12px;
      box-shadow: var(--shadow-card);
    }}
    .page-wrap.is-toc-active .toc-rail {{ display: block; }}
    .toc-head {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 0 6px 10px; margin-bottom: 8px; border-bottom: 1px solid var(--border-subtle); font-size: 12px; font-weight: 700; color: var(--ink-secondary); }}
    .toc-head-left {{ display: inline-flex; align-items: center; gap: 6px; }}
    .toc-nav {{ display: flex; flex-direction: column; gap: 2px; }}
    .toc-link {{ position: relative; display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 7px 9px 7px 12px; border-radius: 8px; font-size: 12.5px; line-height: 1.4; font-weight: 500; color: var(--ink-secondary); text-decoration: none; transition: background-color 140ms ease, color 140ms ease; }}
    .toc-link::before {{ content: ""; position: absolute; left: 2px; top: 7px; bottom: 7px; width: 2.5px; border-radius: 2px; background: transparent; }}
    .toc-link:hover {{ background: var(--surface-muted); color: var(--ink); }}
    .toc-link.active {{ background: var(--brand-soft); color: var(--brand); font-weight: 600; }}
    .toc-link.active::before {{ background: var(--brand); }}
    .toc-link-label {{ min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
    .toc-count {{ font-family: var(--font-num); font-size: 11px; font-weight: 600; padding: 1px 6px; border-radius: var(--radius-pill); background: var(--surface-muted); color: var(--ink-tertiary); }}
    .toc-count.is-warn {{ background: var(--warn-bg); color: var(--warn-text); border: 1px solid var(--warn-border); }}
    .toc-top-btn {{ margin-top: 8px; padding-top: 8px; border-top: 1px solid var(--border-subtle); display: flex; align-items: center; justify-content: center; gap: 5px; font-size: 12px; color: var(--ink-tertiary); text-decoration: none; padding-bottom: 4px; }}
    .toc-top-btn:hover {{ color: var(--brand); }}
    .toc-mobile-bar {{ display: none; }}
    .hero-card, .section-card {{ background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius-xl); padding: 24px 28px; box-shadow: var(--shadow-card); margin-bottom: 16px; position: relative; }}
    .hero-card {{ border-top: 3px solid var(--brand); }}
    .hero-head {{ display: flex; flex-wrap: wrap; align-items: flex-start; justify-content: space-between; gap: 14px; margin-bottom: 16px; }}
    .hero-title {{ margin: 0 0 8px; font-size: 22px; font-weight: 700; letter-spacing: -0.02em; }}
    .meta-strip {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px 18px; font-size: 13px; color: var(--ink-tertiary); }}
    .meta-strip strong {{ color: var(--ink-secondary); font-weight: 600; }}
    .status-badge {{ display: inline-flex; align-items: center; gap: 7px; font-size: 12.5px; font-weight: 600; color: var(--warn-text); background: var(--warn-bg); border: 1px solid var(--warn-border); padding: 6px 14px; border-radius: var(--radius-pill); white-space: nowrap; }}
    .status-dot {{ width: 7px; height: 7px; border-radius: 50%; background: currentColor; }}
    .goal-banner {{ background: linear-gradient(135deg, #f2f6ff 0%, #f8fbff 100%); border: 1px solid var(--brand-border); border-left: 4px solid var(--brand); border-radius: var(--radius-md); padding: 13px 16px; }}
    .goal-label {{ font-size: 12px; font-weight: 700; color: var(--brand); margin-bottom: 4px; letter-spacing: 0.02em; }}
    .goal-text {{ margin: 0; font-size: 14.5px; font-weight: 600; color: #1e293b; }}
    .callout-warn {{ background: var(--warn-bg); border: 1px solid var(--warn-border); border-radius: var(--radius-xl); padding: 18px 22px; margin-bottom: 16px; }}
    .callout-title {{ margin: 0 0 8px; font-size: 14.5px; font-weight: 700; color: var(--warn-text); display: flex; align-items: center; gap: 8px; }}
    .callout-list {{ margin: 0; padding-left: 20px; color: #78350f; display: flex; flex-direction: column; gap: 5px; }}
    .section-head {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; padding-bottom: 14px; margin-bottom: 18px; border-bottom: 1px solid var(--border-subtle); }}
    .section-title {{ margin: 0; font-size: 16px; font-weight: 700; display: flex; align-items: center; gap: 9px; }}
    .section-index {{ display: inline-flex; align-items: center; justify-content: center; width: 23px; height: 23px; border-radius: 7px; background: var(--brand-soft); border: 1px solid var(--brand-border); color: var(--brand); font-family: var(--font-num); font-size: 12.5px; font-weight: 700; }}
    .section-sub {{ font-size: 12.5px; color: var(--ink-tertiary); }}
    .kv-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px 20px; }}
    .kv-item.full {{ grid-column: 1 / -1; }}
    .kv-label {{ font-size: 12px; font-weight: 600; color: var(--ink-tertiary); margin-bottom: 5px; }}
    .kv-value {{ font-size: 13.5px; background: var(--surface-subtle); border: 1px solid var(--border); border-radius: var(--radius-md); padding: 10px 13px; color: var(--ink); white-space: pre-wrap; }}
    .block-group {{ display: flex; flex-direction: column; gap: 14px; }}
    .block-item {{ border: 1px solid var(--border); border-radius: var(--radius-md); padding: 14px 16px; background: var(--surface-subtle); }}
    .block-item.redline {{ background: var(--danger-bg); border-color: var(--danger-border); }}
    .block-label {{ font-size: 13px; font-weight: 700; margin-bottom: 6px; color: var(--ink); }}
    .block-item.redline .block-label {{ color: var(--danger-text); }}
    .step-list, .bullet-list {{ margin: 0; padding-left: 20px; color: var(--ink-secondary); display: flex; flex-direction: column; gap: 4px; }}
    .block-item.redline .bullet-list {{ color: #7f1d1d; }}
    .empty-hint {{ color: var(--ink-tertiary); font-size: 13px; }}
    .sub-title {{ margin: 18px 0 8px; font-size: 14px; font-weight: 700; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 6px; }}
    .sub-title:first-of-type {{ margin-top: 0; }}
    .table-wrap {{ width: 100%; overflow-x: auto; border: 1px solid var(--border); border-radius: var(--radius-md); }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; background: var(--surface); }}
    th {{ text-align: left; background: var(--surface-subtle); color: var(--ink-secondary); font-weight: 600; padding: 10px 12px; border-bottom: 1px solid var(--border); white-space: nowrap; }}
    td {{ padding: 10px 12px; border-bottom: 1px solid var(--border-subtle); vertical-align: top; color: var(--ink-secondary); }}
    tr:last-child td {{ border-bottom: none; }}
    .code-tag {{ font-family: var(--font-mono); font-size: 12.5px; color: var(--ink); background: var(--surface-muted); padding: 2px 7px; border-radius: 5px; }}
    .pill {{ display: inline-block; font-size: 11.5px; font-weight: 600; padding: 2px 8px; border-radius: var(--radius-pill); border: 1px solid transparent; white-space: nowrap; }}
    .pill-builtin {{ background: var(--surface-muted); color: var(--ink-secondary); border-color: var(--border-strong); }}
    .pill-custom {{ background: var(--brand-soft); color: var(--brand); border-color: var(--brand-border); }}
    .file-list {{ display: flex; flex-wrap: wrap; gap: 10px; }}
    .file-chip {{ display: inline-flex; align-items: center; gap: 8px; padding: 8px 13px; background: var(--surface-subtle); border: 1px solid var(--border); border-radius: var(--radius-md); font-size: 13px; color: var(--ink); }}
    .file-ext {{ font-size: 11px; font-weight: 700; color: var(--brand); background: var(--brand-soft); border: 1px solid var(--brand-border); padding: 1px 6px; border-radius: 5px; }}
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
      .kv-grid {{ grid-template-columns: 1fr; }}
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
        <span class="doc-type-pill">需求确认单</span>
      </div>
      <div class="topbar-time num">生成时间：{esc(now_str)}</div>
    </div>

    <nav class="toc-mobile-bar" aria-label="报告模块快捷导航">
      {"".join(mobile_links)}
    </nav>

    <div class="report-grid">
      <main id="report-main" class="report-main">
        <header id="sec-overview" class="hero-card anchor-target">
          <div class="hero-head">
            <div>
              <h1 class="hero-title">{esc(agent_name)}</h1>
              <div class="meta-strip">
                <span><strong>所属行业 / 业务场景：</strong>{esc(industry_scene)}</span>
                <span><strong>当前阶段：</strong>搭建前需求细节对齐</span>
              </div>
            </div>
            <span class="status-badge"><span class="status-dot"></span>待客户确认</span>
          </div>
          <div class="goal-banner">
            <div class="goal-label">核心业务目标</div>
            <p class="goal-text">{esc(goal)}</p>
          </div>
        </header>

        {gaps_html}

        <section id="sec-basic" class="section-card anchor-target">
          <div class="section-head">
            <h2 class="section-title"><span class="section-index">1</span>基础信息</h2>
            <span class="section-sub">对应语音 Agent 基础设定</span>
          </div>
          <div class="kv-grid">
            <div class="kv-item"><div class="kv-label">所属行业</div><div class="kv-value">{esc(industry or "待确认")}</div></div>
            <div class="kv-item"><div class="kv-label">业务场景</div><div class="kv-value">{esc(scene or "待确认")}</div></div>
            <div class="kv-item full"><div class="kv-label">业务背景与外呼身份</div><div class="kv-value">{esc(background)}</div></div>
          </div>
        </section>

        <section id="sec-biz" class="section-card anchor-target">
          <div class="section-head">
            <h2 class="section-title"><span class="section-index">2</span>业务要求</h2>
            <span class="section-sub">沟通主流程、合规红线与表达风格</span>
          </div>
          <div class="block-group">
            <div class="block-item"><div class="block-label">核心业务流程</div>{render_multiline_or_list(flow_val, tag="ol", css="step-list")}</div>
            <div class="block-item redline"><div class="block-label">业务规则、合规红线与特殊场景</div>{render_multiline_or_list(rules_val)}</div>
            {special_html}
            {expr_html}
            <div class="block-item"><div class="block-label">业务知识与参考资料（选填）</div>{knowledge_html}</div>
          </div>
        </section>

        <section id="sec-callback" class="section-card anchor-target">
          <div class="section-head">
            <h2 class="section-title"><span class="section-index">3</span>回传需求</h2>
            <span class="section-sub">意向分级、呼前预置信息与通话后提取信息</span>
          </div>
          <h3 class="sub-title"><span>意向判定需求</span><span class="section-sub">按优先级顺序命中，含明确拒绝负向档与通信状态兜底</span></h3>
          <div class="table-wrap">{render_intent_tags(cb.get("intentTags") or [])}</div>
          <h3 class="sub-title"><span>预置变量（呼前客户名单传入）</span><span class="section-sub">文本/语音测试弹窗默认填入示例值</span></h3>
          <div class="table-wrap">{render_preset_vars(cb.get("presetVariables") or [])}</div>
          <h3 class="sub-title"><span>提取变量（满 15 秒以上有效通话自动复核回传）</span><span class="section-sub">由系统自动匹配最优提取策略</span></h3>
          <div class="table-wrap">{render_extract_vars(cb.get("extractVariables") or [])}</div>
        </section>

        <section id="sec-files" class="section-card anchor-target">
          <div class="section-head">
            <h2 class="section-title"><span class="section-index">4</span>参考附件</h2>
            <span class="section-sub">随对话并列上传的业务参考资料</span>
          </div>
          {render_attachments(atts)}
        </section>

        <footer id="sec-next" class="action-footer anchor-target">
          <h3 class="action-title">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#0a4dfb" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
              <polyline points="9 11 12 14 22 4"></polyline>
              <path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"></path>
            </svg>
            下一步操作指引
          </h3>
          <p class="action-desc">
            {reply}
          </p>
        </footer>

        <div class="brand-foot-note">ZhiVita Voice Agent · 语音智能体需求确认单</div>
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
          <span style="font-size:11px;color:var(--warn-text);font-weight:600;">待确认</span>
        </div>
        <nav class="toc-nav">
          {"".join(rail_links)}
        </nav>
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
      var targetIds = {target_ids_json};
      var links = Array.prototype.slice.call(document.querySelectorAll("[data-target]"));

      function syncTocVisibility() {{
        if (!wrap || !mainEl) return;
        var vh = window.innerHeight || document.documentElement.clientHeight || 800;
        var contentHeight = mainEl.offsetHeight || 0;
        wrap.classList.toggle("is-toc-active", vh >= 560 && contentHeight >= 860);
      }}

      function setActive(id) {{
        links.forEach(function (el) {{
          el.classList.toggle("active", el.getAttribute("data-target") === id);
        }});
      }}

      links.forEach(function (el) {{
        el.addEventListener("click", function () {{ setActive(el.getAttribute("data-target")); }});
      }});

      var ticking = false;
      function onScroll() {{
        if (ticking) return;
        ticking = true;
        window.requestAnimationFrame(function () {{
          var current = targetIds[0];
          for (var i = 0; i < targetIds.length; i++) {{
            var node = document.getElementById(targetIds[i]);
            if (node && node.getBoundingClientRect().top <= 120) current = targetIds[i];
          }}
          if ((window.innerHeight + window.scrollY) >= (document.documentElement.scrollHeight - 24)) {{
            current = targetIds[targetIds.length - 1];
          }}
          setActive(current);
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
    parser = argparse.ArgumentParser(description="Render agent_requirement_spec.json (v1.0) to static HTML report.")
    parser.add_argument("--spec", required=True, help="Path to agent_requirement_spec.json")
    parser.add_argument("--output", "--out", dest="output", required=True, help="Output HTML file path")
    parser.add_argument("--agent-name", default="", help="Optional proposed Voice Agent name")
    parser.add_argument("--gap", action="append", default=[], help="Pending confirmation / assumption item (repeatable)")
    parser.add_argument("--attachment", action="append", default=[], help="Parallel uploaded attachment filename (repeatable)")
    args = parser.parse_args()

    with open(args.spec, "r", encoding="utf-8") as f:
        spec = json.load(f)

    out_html = render_html(spec, agent_name_arg=args.agent_name, cli_gaps=args.gap, cli_attachments=args.attachment)
    out_dir = os.path.dirname(os.path.abspath(args.output))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(out_html)

    print(json.dumps({"status": "ok", "output": os.path.abspath(args.output)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
