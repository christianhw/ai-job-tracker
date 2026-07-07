# AI Job Application Tracker — What I Built & Why

*Started: June 2026. Maintained by Chris Wijaya.*
*Purpose: Interview artifact demonstrating AI-native capability. Update this file whenever a new module is built or meaningfully improved.*

---

## How to Resume This Project (Fresh Session)

**In Cowork:** Start a new session and say:
> "Read CAREER_CONTEXT.md in the 2210 3rd job hunting folder, and WHAT_I_BUILT.md in the ai-job-tracker folder. We're building an AI-powered job application tracker. Continue from where we left off."

**In Claude Code:** Navigate to the project folder and run `claude`. The code files persist. Brief Claude Code with:
> "We're building a job application tracker. The JD scorer (app.py) is complete. We're about to build Module 2 — the pipeline tracker. Read WHAT_I_BUILT.md for full context."

**GitHub repo:** https://github.com/christianhw/ai-job-tracker — `main` branch is stable. Active development on `feature/module-2`.

**Venv location:** `~/.venvs/ai-job-tracker` (moved out of Google Drive to avoid slow syncing). To activate: `source ~/.venvs/ai-job-tracker/bin/activate`. To run the app: `cd` to the project folder then `streamlit run app.py`.

**Current status (as of July 2026):**
- Module 1 (JD Scorer): Complete. Streamlit app with structured inputs, company research via web search, editable research box, and structured verdict output.
- Module 2 (Pipeline Tracker & Follow-up Alerts): **Complete — shipped 6 Jul 2026 as v1.0 on n8n Cloud, running daily 8am Jakarta.** See the Module 2 section below and Iteration 5.
- Module 3 (CV Tailoring): Planned. Requires CV_context.md first.

---

## Why I Built This

I'm a former McKinsey consultant and Grab strategy operator, currently job hunting for Chief of Staff and Strategy & Operations roles. A recurring theme in rejections and chemistry calls was that hiring managers wanted candidates who were genuinely "AI-native" — not just ChatGPT users, but people who had built systems, automated workflows, and created real operational leverage with AI tools.

One company's public definition of what they wanted crystallised this:
> *"We mean people who've built systems, automated end-to-end workflows, created internal tooling, integrated platforms, and engineered real operational leverage with modern AI tools — and who rebuild it all when the tools get better."*

I decided to close that gap by building something I actually needed: an automated system to manage my own job search.

---

## My Job Hunting Process (What This System Is Automating)

The full workflow has 6 steps. This tool currently automates Step 3, with Step 5–6 planned for future modules.

1. **LinkedIn shortlisting (manual, stays manual):** LinkedIn sends 300+ job notifications per week across saved criteria (Manager Strategy Operations, Growth Manager, Chief of Staff, etc.). Chris manually reviews and saves the ~20 roles worth evaluating. This step cannot be delegated to Claude — feeding 300 JDs would exhaust token limits every session.

2. **Pre-screening (manual):** Before feeding to the scorer, Chris checks his NGTA log (currently an Excel file) to see if he's evaluated this company/role before. If yes, he skips it. This prevents re-evaluating the same postings that recur on LinkedIn.

3. **JD evaluation (this tool — automated):** The 20 shortlisted JDs are fed into the scorer one by one. Each returns a structured Apply / Maybe / NGTA verdict with criterion-by-criterion reasoning. Chris reviews and approves or overrides each verdict.

4. **Pipeline recording (semi-automated, planned):** Approved "Apply" and "Maybe" roles get added to the job tracker in `CAREER_CONTEXT.md`. Currently manual. NGTA verdicts are logged to an external file (currently Excel) for future reference.

5. **Application execution (Cowork + Claude):** For Apply/Maybe roles, Chris uses Claude for CV tailoring (`CV_context.md`), cover letter creation (`COVER_LETTER_GUIDE.md`), and ad hoc application form advice (salary expectations, notice period, non-compete questions). These context files are planned — not yet built.

6. **Interview prep (Cowork + Claude):** When called for interview, Claude generates a company/role cheatsheet using `INTERVIEW_PROTOCOL.md`. This file is planned — not yet built.

---

## The Problem I Was Solving

Managing 40+ active applications across multiple stages manually. Specific pain points:

1. **Input friction** — Copy-pasting job descriptions into a chat window every time was tedious. Alternatives (bulk Word docs, LinkedIn links) were slow to process and token-heavy.

2. **Inconsistent evaluation quality** — Each JD evaluation was ad-hoc: different prompts, different levels of care. I was spending time re-checking outputs because the process wasn't systematised.

3. **No proactive tracking** — Follow-up reminders (e.g., ping a hiring manager after 2 weeks, move a stalled application to backlog after no response) required manual intervention every time. Nothing ran automatically.

---

## What I Built

### Module 1: JD Scorer
*Status: Complete — see Iterations 1–4 for full change history*

**What it does:** Streamlit app that takes a job description and scores it against my personal evaluation criteria. Outputs a structured verdict: Apply / Maybe / NGTA, with criterion-by-criterion reasoning.

**Input fields:** Company, Role, Location, Job link, Salary (if stated), Additional context (optional free text for ad hoc instructions), JD text

**Two-step scoring flow:**
1. **Research Company** button — if company is not a household name, calls Claude Haiku with web search tool (`web_search_20260209`, max_uses=2) to surface funding stage, founding team, growth signals, and red flags. Results populate an editable text area so I can correct or add context before scoring.
2. **Score JD** button — sends criteria.md as system prompt + company research + structured fields + JD text to Claude Sonnet. Returns structured verdict.

**Model split:** Research step uses `claude-haiku-4-5-20251001` (fast, cheap, sufficient for factual lookup). Scoring step uses `claude-sonnet-4-6` (full reasoning against criteria.md).

**Household name logic:** If company matches a predefined list (global + SEA: Google, Meta, Netflix, Stripe, Grab, McKinsey, Bain, Goldman Sachs, Visa, Mastercard, JPMorgan, Shopee, Sea, GoTo, Lazada, Tokopedia, DBS, OCBC, UOB, HSBC, Airwallex, ByteDance, TikTok, and similar), Research step is skipped.

**Token limits:** Research step: max_tokens=600 output. Scoring step: max_tokens=2000 output.

**Tools/libraries used:** Python, Streamlit, Anthropic API (Claude Haiku for research, Claude Sonnet for scoring), web_search_20260209

**Files:**
- `app.py` — Streamlit app
- `criteria.md` — evaluation criteria and scoring rules
- `requirements.txt` — dependencies

---

### Module 2: Pipeline Tracker & Follow-up Alerts
*Status: Complete — shipped 6 Jul 2026 as v1.0 on n8n Cloud. Built on n8n + Claude instead of standalone Python (see Scope revision + Iteration 5).*

**Scope revision (Jul 2026):** The alert layer was built on **n8n + Claude** rather than the originally-scoped standalone Python script — because Module 1 already demonstrated Python/Streamlit, whereas n8n + Claude is a widely-used automation stack that several target roles run on — so building here broadens the demonstrated toolset. Same function, delivered on a more relevant stack.

**Live architecture (7 nodes, n8n Cloud, daily 8am Asia/Jakarta):**
`Schedule Trigger` → `Google Drive` (download the live pipeline.csv) → `Extract from File` (CSV → rows) → `Code (JavaScript)` (deterministic engine: computes today as an integer day-number, applies the 16 alert rules below, assigns a priority tier from Stage/Status, computes day-counts, builds the prompt) → `HTTP Request` (Claude Messages API — Haiku, temperature 0 — triages: keeps the pre-assigned tier order and flags context the rules can't read, e.g. "already emailed them 9 days ago" or "promised date has passed") → `Telegram` (sends the digest to Chris's phone).

**Division of labour (the core design principle):** deterministic logic — date math, which alerts are due, priority ranking — lives in the Code node; the LLM only does judgment over the free-text Notes (prioritising *within* a tier, flagging when a nudge looks premature or overdue). LLMs are unreliable at arithmetic and ranking, so those stay in code (Iteration 5 records where this bit and how it was fixed).

**Data source & privacy:** n8n reads the *live* `pipeline.csv` from Google Drive (private), not from the public GitHub repo. The repo holds only `pipeline.example.csv` (dummy data); the real `pipeline.csv` is gitignored.

**What it does:** Reads `pipeline.csv`, works out which applications are due for action today, and pushes a prioritised follow-up brief to Telegram every morning — without me needing to ask.

**Why this matters:** Several applications were delayed because I had no automated trigger. A loop that runs on a schedule and flags due follow-ups is genuinely operationally useful — and it runs autonomously on n8n's servers, laptop or not.

**Tools/libraries used:** n8n Cloud (Schedule, Google Drive, Extract from File, Code, HTTP Request, Telegram nodes); Claude Messages API (Haiku); Telegram Bot API; Google Drive.

**Architecture: Pipeline CSV**

File: `pipeline.csv`
Columns: `Section, #, Company, Role, Location, Job link, Applied, Stage, Status, Milestone, LastContact, FollowUpDate, Notes`

Section values:
- `a. In progress` — active applications
- `b. To apply first` — priority roles to apply next
- `c. Backlog` — decided to apply, not yet applied
- `d. Rejected/Closed` — rejected, closed, or withdrawn

Stage/Status vocabulary:

| Stage | Valid Statuses |
|---|---|
| Application | Awaiting response, CV viewed, Messaged, On hold, Rejected, No news >1m, Withdrawn |
| Screening | To schedule, Scheduled, Awaiting response, On hold, Rejected, Withdrawn |
| Round 1 | To schedule, Scheduled, Awaiting response, On hold, Rejected, Warm exchange, Withdrawn |
| Round 2 | To schedule, Scheduled, Awaiting response, On hold, Rejected, Warm exchange, Withdrawn |
| Final Round | To schedule, Scheduled, Awaiting response, On hold, Rejected, Warm exchange, Withdrawn |
| Offered | To respond, Negotiation, Accepted, Rejected |

Automation alert rules (Python constants):

| Stage | Status | Alert logic | Alert message |
|---|---|---|---|
| Application | Awaiting response | Applied + 30D | 30 days since application, no response. Update status to 'No news >1m'? |
| Application | CV viewed | Milestone + 14D | CV viewed 14 days ago, no contact. Consider updating status. |
| Application | Messaged | LastContact + 30D | Follow up with [Company] [Role] hiring team |
| Application | On hold | LastContact + 60D | Check in with [Company] [Role] |
| Screening | To schedule | Milestone + 1D | Schedule [Company] [Role] interview! |
| Screening | Scheduled | Milestone − 2D | Prepare for [Company] [Role] Screening! |
| Screening | Awaiting response | Milestone + 14D | Follow up on [Company] [Role] Screening result |
| Screening | On hold | LastContact + 60D | Check in with [Company] [Role] |
| Round 1–Final Round | To schedule | Milestone + 1D | Schedule [Company] [Role] interview! |
| Round 1–Final Round | Scheduled | Milestone − 2D | Prepare for [Company] [Role] [Stage]! |
| Round 1–Final Round | Awaiting response | Milestone + 14D | Follow up on [Company] [Role] [Stage] result |
| Round 1–Final Round | Rejected | Milestone + 1D | Thank [Company] [Role] Hiring Manager |
| Round 1–Final Round | Warm exchange | LastContact + 42D | Follow up with [Company] [Role] Hiring Manager |
| Round 1–Final Round | On hold | LastContact + 60D | Check in with [Company] [Role] |
| Offered | To respond | Milestone + 1D | Acknowledge [Company] [Role] offer! |
| Offered | Negotiation | Milestone + 5D (or manual) | Respond to [Company] [Role] offer |

No alert fires for: Screening/Rejected, any Withdrawn, No news >1m, Accepted, Offered/Rejected, Offered/Accepted.

Note: The alert layer reads the CSV and surfaces alerts only. Edits to existing rows remain manual (Chris only) — this is deliberate, so a bug can never silently corrupt live tracker data.

**Future work for this module** — append-to-pipeline button, CSV→Google Sheet migration, `FollowUpDate` override, `LastContact`-aware rules, deterministic urgency escalation, outreach-drafting from cheatsheets, error-notification, and the Tier B Apify scraper — is tracked in the consolidated **Roadmap & Backlog** section near the end of this doc.

---

### Module 3: CV Tailoring Assistant
*Status: Planned*

**What it does:** Takes a scored JD and generates a tailored CV draft — highlighting the most relevant experiences from my background against the specific role requirements.

---

## Lessons & Iterations

### Iteration 5 — Module 2 rebuilt on n8n + Claude; the deterministic-vs-LLM line (July 2026)

Module 2's alert layer was built on **n8n Cloud + Claude**, not the originally-scoped standalone Python script. Reason: Module 1 already proved Python/Streamlit; n8n + Claude is a widely-used automation stack that several target roles run on, so building here broadens the demonstrated toolset while delivering the same function. Shipped 6 Jul 2026 as v1.0, running daily at 8am Jakarta. What the build taught:

1. **Deterministic vs LLM — the core lesson, learned twice the hard way.** Put math and ranking in code; put judgment over free-text in the LLM. Violated it twice and fixed both: (a) let Claude compute "days since contact" → it said 5, actual was 9 → moved the day-count into the Code node and forbade the LLM from doing date arithmetic; (b) let Claude rank priority → it promoted a low-stakes 30-day "mark stale" item to the top → moved priority tiers into the Code node (derived from Stage/Status), leaving the LLM only to phrase and flag *within* a fixed order.

2. **Don't add AI where it adds no value.** The first draft used Claude just to reword a formatted list into a "warm" message — pure AI theater, since the Code node's rule text was already clear. Repurposed Claude to genuine triage: read the free-text Notes and flag what the rules can't see (a nudge that's premature, a promised date that has passed). The honest signal to a technical founder is: the LLM only where judgment actually lives.

3. **LLMs are non-deterministic.** The same input produced different triage between runs until `temperature: 0` was set. For a tool you rely on daily, pin it.

4. **Windowed vs exact-day alert semantics.** Exact-day matching is fragile — one missed run loses the alert forever. Used "before" rules that fire across a window up to the event day, and "after" rules that fire once due and stay due until the row is updated. Robust to a missed run.

5. **CSV is fragile.** An unescaped comma in a Notes field split a row from 13 to 14 columns. n8n's CSV parser catches this loudly (it errors on a column-count mismatch), not silently — but it motivated backlog items to quote fields / migrate to a Google Sheet.

6. **Understand what a tool already does before adding guards.** Briefly built a column-count validator in the Code node before realising the CSV parser already does exactly that, and better (it halts before bad data spreads). The real residual gap is different: a failed run looks identical to a quiet day (no message either way) — hence an error-notification is backlogged.

7. **Timezone hygiene.** Read the calendar date in the instance-local timezone and do date math on integer day-numbers so it's timezone-independent. The Code node's `new Date()` turned out to resolve to UTC, not Jakarta — switched to n8n's `$now` (workflow timezone) to fix an off-by-one that showed up just after midnight.

8. **Privacy vs a public showcase repo.** The repo is public (Chris links it in applications), so real pipeline data can't live in it — n8n reads the live file from Google Drive, and only a dummy `pipeline.example.csv` is committed; the real `pipeline.csv` is gitignored.

9. **n8n mechanics worth internalising.** Data travels between nodes as `{ json, binary }` items; `$json` (n8n's incoming data) is not `JSON` (the JavaScript built-in); `{{ }}` marks an expression; the Code node is JavaScript because n8n runs on Node; and the HTTP Request node is a hand-built API call (method + URL + headers + auth + body) — exactly what the Python SDK hid in Module 1.

### Iteration 4 — Criteria framing-blindness fix and research quality fix (June 2026)

Re-tested the JD scorer on a small-startup Chief of Staff JD. The scorer returned MAYBE; the correct verdict was NGTA.

**Root cause 1 — Stale criteria.md (Streamlit app not restarted):** Iteration 2 had already added the correct instruction: "If the JD uses percentage breakdowns, use those directly and classify each bucket." That instruction, if read, would have caught the 40% Founder Operating System bucket and NGTA'd. The scorer returned MAYBE because the Streamlit app was never restarted after Iteration 2 — it kept reading the pre-Iteration 2 criteria.md with no threshold or bucket instruction.

**Lesson: always restart the Streamlit app after updating criteria.md.** Streamlit loads criteria.md once at startup; changes to the file are not picked up until the app is restarted.

**Fix applied anyway (belt-and-suspenders):** Added explicit anti-framing instruction to criteria.md Criterion 5: "Calendar management, inbox triage, travel logistics, and event management are always coordination-as-deliverable regardless of how the JD labels them. If a bucket contains calendar + inbox + travel + events, count it as coordination-as-deliverable at its stated percentage." This makes the instruction more robust even if the stale-file issue recurs.

**Root cause 2 — Research summarised marketing copy:** The research step returned the company's own website language as verified fact. For an obscure company with no Crunchbase/press presence, all search results pointed back to company-owned materials.

**Fix:** Updated research system prompt to (a) prioritise independent sources over company website, (b) explicitly flag claims as "unverified — company-stated only" when no independent source is found, (c) state when results are dominated by company-owned content.

**Residual limitation acknowledged:** For low-profile companies, max_uses=2 with Haiku will sometimes hit a wall — not enough public footprint to surface founder location, team composition, or workforce geography. The fix is to flag this explicitly (which the updated prompt does) rather than manufacture confidence. When research comes back thin, Chris should do a 30-second manual Google check before scoring.

**After fix:** Scorer correctly returned NGTA, with Criterion 5 explicitly naming the "Founder Operating System" reframe and counting it as 40% coordination-as-deliverable.

---

### Iteration 3 — Research Company step performance fix (June 2026)

Discovered the Research Company step was consuming ~400k tokens, costing ~$1.20/run, and taking >20 minutes (had to manually kill it). Root cause: 8 iterative web searches, each returning ~50k tokens of full page content.

**Key insight on web search mechanics:** The `web_search_20260209` tool returns full page content (~50k tokens per search), not just title+snippet excerpts. The model choice (Haiku vs Sonnet) does not affect what the tool returns — it only affects how cheaply the returned content is processed. Both levers (search count and model) drive the savings multiplicatively:
- Reducing searches 8→2 via `max_uses=2`: 4x cost reduction
- Switching Sonnet→Haiku ($3/MTok→$0.80/MTok): ~3.75x cost reduction
- Combined: ~15x total cost reduction ($1.20→~$0.08)

**Why `max_uses` over prompt instructions:** A system prompt saying "do 1 search" is advisory — Claude can override it if it decides more searches are needed. `max_uses=2` in the tool definition is a hard API-level cap.

**Why accuracy isn't materially hurt:** The research step only needs to answer "is this company legit, what stage, credible founders?" — not perform due diligence. A single well-formed query (e.g., "[Company] funding stage founders") returns Crunchbase, LinkedIn, and TechCrunch snippets simultaneously. The 3rd–8th searches were Claude drilling down on gaps it could have resolved from the first batch. The JD scorer (Sonnet + criteria.md) does the actual heavy lifting.

**Fixes applied:**
- Switch research step to `claude-haiku-4-5-20251001` (Sonnet retained for scoring only)
- Set `max_uses=2` on the web search tool definition — hard API cap
- Replace criteria.md in research system prompt with lightweight 3-sentence version
- Set `max_tokens=600` on research output, `max_tokens=2000` on scoring output

**Expected outcome after fix:** ~100k input tokens, ~$0.08/run, <60 seconds.

---

### Iteration 2 — Cowork outperformed JD Scorer on unknown company (June 2026)

Tested both tools on the same small-startup Chief of Staff JD. The JD Scorer returned MAYBE. Cowork returned NGTA.

Cowork was more correct. The difference: Cowork researched the company and found it was a bootstrapped services BPO with an offshore workforce, a first-time founder, and no institutional backing — none of which appeared in the JD. The JD Scorer took the JD's "fast-growing AI-augmented services" framing at face value.

**Additional gaps identified:**
- Scorer didn't flag 40% coordination-as-deliverable strongly enough — criteria.md lacked an explicit threshold
- Scorer treated "Do Not Apply if you don't vibe code" as a soft flag rather than a hard disqualifier

**Fixes applied:**
- Added web search capability to the scorer (two-step flow: Research Company → Score JD)
- Updated criteria.md: coordination-as-deliverable threshold (flag 20–25%, NGTA above 25%)
- Updated criteria.md: "Do Not Apply if..." language now treated as hard NGTA trigger, with carve-out for skills actively being closed (AI building)

### Iteration 1 — JD Scorer outperformed ad-hoc Cowork evaluation (June 2026)

Tested both tools on the same JD (a large-enterprise Director, GTM Strategy & Transformation, APAC). The Cowork session (Sonnet 4.6, evaluating 9 roles simultaneously) returned APPLY. The JD Scorer returned NGTA.

The JD Scorer was more correct. The Cowork verdict got anchored on surface signals — "Director" title step-up and salary clearing the floor — and missed that every responsibility bullet used advisory language ("support," "collaborate," "provide," "monitor and report," "act as trusted advisor"). The principal was a VP of Strategy Planning (staff function), not a commercial owner. Correct classification: Tier 4, NGTA.

**Why the scorer was better:** Fixed, systematic prompt forces evaluation of every criterion in order. Ad-hoc Cowork evaluation creates pressure to find positives, especially when evaluating multiple roles at once.

**What this confirmed:** The criteria.md prompt is working. The scorer should stay lean — loading full CAREER_CONTEXT.md risks the same over-optimism as Cowork.

---

## Key Design Decisions & Honest Limitations

- **The underlying model is the same** whether I use Claude Code or a chat interface. What changed is *systematisation*: fixed prompts, consistent structure, automated execution.
- **Input friction is partially solved**, not fully. JD text still needs to be obtained manually — the improvement is in what happens after that.
- **The real value** is that once built, this runs without a chat interface, without reloading context, and without my active involvement for the tracking/reminder module.

---

## Tools Used

| Tool | Purpose |
|---|---|
| Claude Code | Built the scripts and automation |
| Python 3.14 | Primary language for Module 1 (the n8n Code node is JavaScript) |
| Anthropic API | Claude calls — via the Python SDK in Module 1, and the Messages API (HTTP) in the Module 2 n8n loop |
| n8n Cloud | Workflow automation for Module 2 — Schedule, Google Drive, Extract from File, Code, HTTP Request, Telegram nodes; runs daily 8am Jakarta |
| Telegram Bot API | Delivers the daily follow-up brief to Chris's phone |
| Google Drive | Storage for criteria, pipeline, and per-role docs; read live by the n8n loop |
| Git + GitHub | Version control — https://github.com/christianhw/ai-job-tracker |

---

## Roadmap & Backlog

Single source of truth for future work. Roughly priority-ordered within each group.

### Module 2 — near-term backlog
- **`FollowUpDate` as a manual override.** Make the currently-unused `FollowUpDate` column override the rule-computed trigger for a row (suppress the generic cadence, fire on the hand-set date) — for cases the 16 rules can't express (e.g. a recruiter promised to revert ~10 Jul).
- **Make follow-up rules respect `LastContact`.** Count the chase interval from the *later* of (`Milestone`, `LastContact`), so it never nudges right after Chris already followed up (real case: the rule would fire only 5 days after an outbound email). Prerequisite: define `LastContact` as most-recent *outbound* contact.
- **Deterministic urgency escalation (Option B).** Escalate an item's priority tier *in code* when a promised/`FollowUpDate` date has passed — instead of letting the LLM do it (during the build it unreliably bumped a lower-tier item to 🔴). Ties into the `FollowUpDate` override.
- **Error-notification.** A failed run currently looks identical to a quiet day (no Telegram either way). Add an n8n error workflow so failed runs announce themselves. (This is the "Set up error notifications" item n8n's own Production Checklist flagged.)
- **Migrate pipeline CSV → Google Sheet.** Kills the comma-escaping fragility entirely (cells are cells), edited in a friendly UI, read natively by n8n's Sheets node. Enables the append button and the context-doc column below.
- **"Add to pipeline" button (append-only).** In app.py: after an "Apply" verdict, one click appends the role as a *new* row — never edits existing rows. Residual risks: duplicate rows, CSV-escaping — both eased by the Sheet migration.
- **Draft actual outreach from per-role context docs.** Link each row to its private cheatsheet doc (stored in the career folder, outside this repo), fetch it, and feed the full history to **Sonnet** so Claude drafts a genuinely informed message (not just triage). Needs a context-doc column + fetch plumbing; handle `.md`/`.docx`. **Sensitivity: cheatsheets hold comp/negotiation/candid notes — keep the flow private (Drive → Claude API); never in the public repo or logs.**

### Module 2 — Tier B (stretch, not yet started)
- **Apify JD-scraping → Claude score → Obsidian/notify.** Scrape a job-board search with Apify, score each JD against `criteria.md` with Claude, log APPLY/MAYBE to an Obsidian note. This also subsumes the old "direct LinkedIn JD extraction" idea — scraping the JD text *is* the extraction. It's the deal-sourcing analog (scrape → AI-qualify → log) and exercises the rest of the target automation stack (Apify, Obsidian). Deferred — one solid loop beats five half-built ones.

### Cross-cutting / future (if tools improve)
- Automatic CV file generation, not just draft text (see Module 3).
- Pattern analysis across rejections to identify repositioning signals.

---

## Interview Talking Points

*Use this section to prep for the "what have you built with AI?" question.*

- **Problem:** 40+ application pipeline, manually managed, inconsistent evaluation quality, no automated follow-ups
- **Solution:** Built a modular Python-based system integrating the Claude API: JD scorer, pipeline tracker, CV tailoring assistant
- **Real leverage created:** Evaluation time per JD reduced from ~15 minutes (chat session) to ~2 minutes (script). Follow-up reminders now automated.
- **Rebuilt when tools improved:** [Update this as you iterate — e.g., "Switched from Sonnet 3.5 to Sonnet 4 when it launched; rewrote the scoring prompt to take advantage of improved instruction-following."]
