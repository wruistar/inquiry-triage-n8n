# Inquiry Triage & Human-in-the-Loop Approval Agent (n8n)

**Turn chaotic inbound website forms and shared inboxes into prioritized, draft-ready Slack approvals—without ever risking an unapproved AI email reaching a customer.**

https://github.com/user-attachments/assets/f1d1ac00-582c-4d78-972e-cb065536d9dc

![Architecture](docs/flow.png)

| Deliverable | Details |
|---|---|
| **Production Workflow** | [`workflow/inquiry-triage.json`](workflow/inquiry-triage.json) (Web Form + optional IMAP disabled by default → LLM → Google Sheets → Slack Send & Wait → SMTP) |
| **Local Sandbox Workflow** | [`workflow/inquiry-triage-local-demo.json`](workflow/inquiry-triage-local-demo.json) (n8n Data Table + Interactive Console UI) |
| **Interactive Demo Console** | [`demo/mock_services.py`](demo/mock_services.py) + [`demo/console.html`](demo/console.html) (runs standalone or alongside n8n) |
| **LLM Support** | Any OpenAI-compatible `/chat/completions` endpoint (`gpt-4o-mini`, `gpt-4o`, Gemini, Claude proxies, etc.) |
| **Tested On** | n8n **2.49.9** (self-hosted) + Python 3.10+ automated test suite |

---

## Business Value

Small B2B service teams and agencies lose deals when urgent leads sit in a shared inbox—but full AI auto-reply is too risky when an LLM might invent pricing, promise availability, or fall for spam/prompt injections.

This workflow solves both problems:
1. **Instant Triage**: Every web form submission or inbound email is classified by **intent** (`sales`, `support`, `billing`, `partnership`, `job_application`, `spam`, `other`) and **urgency** (`high`, `medium`, `low`) within seconds.
2. **Draft-Ready Replies**: Prepares a polite, concise, language-matched reply with strict guardrails against inventing prices, discounts, or dates.
3. **Zero Unapproved Sends**: Execution pauses in **Slack** (up to 48 hours) with **Approve & Send** / **Decline** buttons. Declined, timed-out, or invalid-email inquiries are logged safely and never sent.
4. **Full Audit Trail**: Every inquiry, AI confidence score, reviewer decision, and UTC timestamp is synced to **Google Sheets**.

---

## Try It in 15 Seconds (No n8n or Paid Accounts Required)

Launch the bundled **Interactive Human-in-the-Loop Console** to submit realistic leads (urgent outage, B2B quote, billing dispute, prompt-injection spam), inspect AI guardrails, edit drafts, and click **Approve & Send** or **Decline** live in your browser:

```bash
# Offline deterministic mode (zero API key needed)
./demo/run_local_demo.sh mock

# Or connect your own OpenAI-compatible LLM via .env
cp .env.example .env   # add LLM_BASE_URL, LLM_MODEL, LLM_API_KEY
./demo/run_local_demo.sh openai

# Open http://127.0.0.1:8091/
```

![Interactive Console](screenshots/demo-console-overview.png)

---

## Production Setup in n8n

1. **Import Workflow**: In n8n, go to **Workflows → Import from File** and select [`workflow/inquiry-triage.json`](workflow/inquiry-triage.json).
2. **Configure `Settings` Node**: Set `llm_base_url` (e.g. `https://api.openai.com/v1`), `llm_model` (e.g. `gpt-4o-mini`), and `reply_from_email`.
3. **Add LLM Credential**: In `LLM Classify & Draft`, select *Authentication → Generic Credential Type → Header Auth* and add header `Authorization: Bearer <YOUR_API_KEY>`. Keys are stored encrypted in n8n—never inside the workflow JSON.
4. **Connect Google Sheets**: Create a spreadsheet with tab `Inquiries` using the exact header row in [`samples/google_sheet_template_header.csv`](samples/google_sheet_template_header.csv), then bind your Google credential in both Sheets nodes (`Log to Google Sheets` and `Update Status in Google Sheets`).
5. **Connect Slack**: Bind your Slack credential in `Slack: Review & Approve`, pick your `#inquiries` channel, and enable Slack App *Interactivity* pointing to your n8n webhook URL.
6. **Connect Email (SMTP & Optional IMAP)**: Add SMTP credentials to `Send Approved Reply (Email)`. Optionally enable `Inbound Email (IMAP)` with IMAP credentials to triage inbox emails alongside the web form.
7. **Activate**: Toggle the workflow active and embed/share the n8n Form URL.

> **n8n Licensing & Client Delivery**: n8n is distributed under the *Sustainable Use License*. For commercial engagements, this workflow JSON and setup documentation are delivered directly to the client to run on **their own n8n Cloud account or self-hosted server**, ensuring clean license compliance and full client data ownership.

---

## Built-In Safety Guardrails

- **Prompt-Injection Defence**: Inbound text is explicitly framed as untrusted data and truncated to 4,000 characters to prevent context bloat and injection overrides.
- **Deterministic Post-Parse Validator**: Rejects unknown enum values, clamps confidence to `[0, 1]`, and flags `needs_human_review = true` whenever `confidence < 0.60`, JSON parsing fails, or `intent == spam`.
- **Resilient LLM Fallback**: Retries transient API errors once and falls back to a neutral acknowledgement draft if the LLM is unavailable—still requiring human approval before anything leaves the system.
- **Strict Email Verification**: Even if a reviewer clicks Approve, an inquiry with a malformed sender address is blocked (`status = approved_no_valid_email`).

---

## Screenshots & Demo Video

- **Demo Walkthrough Video (1080p, interactive console)**: [`media/demo-inquiry-triage.mp4`](media/demo-inquiry-triage.mp4)
- **Interactive Review Console**: [`screenshots/demo-console-overview.png`](screenshots/demo-console-overview.png)
- **Production n8n Canvas**: [`screenshots/n8n-canvas-production.png`](screenshots/n8n-canvas-production.png) *(red triangles indicate unconfigured credentials on a fresh template)*
- **Slack Approval Card Preview**: [`screenshots/demo-reviewer-notification.png`](screenshots/demo-reviewer-notification.png)
- **Audited Inquiry Log Table**: [`screenshots/demo-inquiry-log-table.png`](screenshots/demo-inquiry-log-table.png)

![Audited Inquiry Log](screenshots/demo-inquiry-log-table.png)

---

## Verification & Automated Tests

```bash
python3 tests/test_workflow.py
```

Automated tests validate workflow JSON integrity, absence of leaked secrets, `status`/`decision`/`decided_at` write-back columns, safe webhook URL query handling, prompt-injection flagging, and full Approve/Decline/Invalid-Email end-to-end delivery rules.

> **Verification scope**: The workflow JSON imports cleanly into n8n 2.49.9 and passes full end-to-end testing via the local demo workflow and real OpenAI-compatible LLM calls. Live third-party Google Sheets, Slack workspace interactivity, SMTP, and IMAP bindings are connected directly to the client's accounts during deployment handover.

## Common Client Customizations

- Swap Google Sheets for **HubSpot, Pipedrive, Airtable, or Notion CRM**.
- Route `sales`, `support`, and `billing` intents to separate Slack channels or account owners.
- Add a **Slack Modal** to allow inline draft edits directly inside Slack before sending (already supported in the included local console).

---

## Related Portfolio Projects

Part of **[AI Automation & Agent Engineering — Portfolio Demos](https://github.com/wruistar/ai-automation-agent-portfolio)**:
- **A. Inquiry Triage & Approval Agent (n8n)** *(this repo)*
- **B. [Support & Booking Agent](https://github.com/wruistar/support-booking-agent)** — FAQ-grounded Web Chat & Telegram receptionist with Basic-Auth Staff Ops dashboard
- **C. [Invoice & Receipt Extraction Pipeline](https://github.com/wruistar/invoice-extraction)** — Vision LLM extraction with deterministic financial audit checks & HTML review dashboard
