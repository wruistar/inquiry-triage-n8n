#!/usr/bin/env python3
"""Render the reviewer notification recorded by the demo outbox as a Slack-style HTML page (for screenshots).

Usage: python3 render_review_message.py http://127.0.0.1:8091/outbox review_message.html
"""
import html
import json
import sys
import urllib.request

src, dst = sys.argv[1], sys.argv[2]
data = json.loads(urllib.request.urlopen(src).read())
n = data["slack"][-1]
q = n["inquiry"]
e = html.escape

def badge(text, color):
    return f'<span style="background:{color};color:white;border-radius:6px;padding:2px 8px;font-size:13px;font-weight:600">{e(text)}</span>'

urg_color = {"high": "#dc2626", "medium": "#d97706", "low": "#16a34a"}.get(q["urgency"], "#475569")
page = f"""<!doctype html><html><head><meta charset="utf-8"><title>Reviewer notification</title>
<style>
body{{margin:0;background:#f8f8f8;font-family:"Lato","Segoe UI",system-ui,sans-serif;color:#1d1c1d}}
.wrap{{max-width:860px;margin:30px auto;background:white;border:1px solid #ddd;border-radius:8px}}
.top{{padding:12px 20px;border-bottom:1px solid #eee;font-weight:700}}
.msg{{display:flex;gap:12px;padding:18px 20px}}
.bot{{width:40px;height:40px;border-radius:8px;background:#4a154b;color:white;display:grid;place-items:center;font-weight:700}}
.box{{border-left:4px solid #ddd;padding:6px 12px;background:#fafafa;white-space:pre-wrap}}
.draft{{border:1px solid #cbd5e1;background:#f8fafc;border-radius:8px;padding:12px;white-space:pre-wrap;margin-top:6px}}
.btn{{display:inline-block;border-radius:6px;padding:8px 14px;font-weight:700;margin-right:8px;border:1px solid #ccc;text-decoration:none}}
.approve{{background:#007a5a;color:white;border-color:#007a5a}} .decline{{background:white;color:#1d1c1d}}
.k{{color:#616061}}
</style></head><body><div class="wrap">
<div class="top"># inquiries</div>
<div class="msg"><div class="bot">n8n</div><div style="flex:1">
<div><strong>Inquiry Triage Bot</strong> <span class="k" style="font-size:12px">APP · demo notification</span></div>
<p>📥 <strong>New inquiry {e(q['inquiry_id'])}</strong> &nbsp; {badge('urgency: ' + q['urgency'].upper(), urg_color)} &nbsp; {badge('intent: ' + q['intent'], '#2563eb')}
{'&nbsp; ' + badge('⚠ needs careful review', '#b45309') if q.get('needs_human_review') else ''}</p>
<p><span class="k">From:</span> {e(q['name'] or '(no name)')} &lt;{e(q['email'])}&gt;{' · ' + e(q['company']) if q.get('company') else ''} · via {e(q['source'])}<br>
<span class="k">Subject:</span> {e(q['subject'])}<br>
<span class="k">Summary:</span> {e(q['summary'])}<br>
<span class="k">Confidence:</span> {q['confidence']}</p>
<p><span class="k">Original message:</span></p><div class="box">{e(q['message'])}</div>
<p><span class="k">Draft reply (sent only if you approve):</span></p><div class="draft">{e(q['draft_reply'])}</div>
<p style="margin-top:16px"><a class="btn approve" href="{e(n['approve_url'])}">✅ Approve &amp; send reply</a>
<a class="btn decline" href="{e(n['decline_url'])}">✋ Decline</a></p>
<p class="k" style="font-size:13px">Nothing is sent to the customer until a reviewer clicks Approve.</p>
</div></div></div></body></html>"""
open(dst, "w", encoding="utf-8").write(page)
print("wrote", dst)
