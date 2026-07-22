# Session Memory — Roast skill & Oak Bridge "What We Could Build You"

**Date:** 2026-07-22
**Owner:** jacob.mcgaha1204@gmail.com
**Repo/branch:** tec-demos @ `claude/remote-control-mz5j62`
**Purpose:** Durable context so a future session can pick up where this one left off. Committed as a file (not a claude.ai artifact) on purpose — the cloud session cannot read cross-session artifacts (see Blocker below), but it can always read the repo.

---

## TL;DR
Session was about the `roast` skill: finding it, understanding what it does, and trying to run it on the **Oak Bridge · "What We Could Build You"** artifact. The roast/revise must happen **locally in the desktop app** (or by pasting the page content into chat) because this cloud session is blocked from reading that artifact. No repo code was changed other than this memory file.

---

## The `roast` skill
- **Location:** `C:\Users\jacob\.claude\skills\roast\SKILL.md` — installed at **user scope on the local Windows desktop app**. It is **NOT** installed in the cloud/web Claude Code session.
- **What it does:** convenes 5 persona agents in parallel — **Contrarian, Expansionist, Logician, Researcher, Buyer** — then Claude acts as **Judge** and returns a single **GO / RESHAPE / KILL** verdict plus the cheapest **48-hour test** to de-risk the idea.
- **Confirmed working** locally in the desktop app after starting a fresh session (skills load at session start).
- Sibling skill also installed locally: **`session-handoff`** (chat-only structured summary before `/clear`).

## Environment gotcha (root of most confusion this session)
"Claude Code" runs in multiple environments that **do not share files**:
- **Cloud/web session** (this one): Linux container, works against the GitHub repo `tec-demos`. No local terminal; `/exit` is a no-op. Start fresh = **New session** button.
- **Local desktop app** (Windows): has its own `C:\Users\jacob\.claude\` — this is where `roast` and `session-handoff` live. Start fresh = **+ New session** button (no terminal needed).
- A skill installed on one does not appear on the other.

## Target artifact
- **Title:** Oak Bridge · What We Could Build You
- **URL:** https://claude.ai/code/artifact/ce5290fd-98a8-4520-8a9d-5ff3e0476f4e
- **Last updated:** 2026-07-21 · **Owner:** jacob.mcgaha1204@gmail.com
- Related (do NOT confuse): "Oak Bridge Restoration · Website Proposal" (07-17) and the main "Oak Bridge Restoration & Construction · 24/7 …" site (07-17).

## ⚠️ Blocker
The cloud session **cannot read** the Oak Bridge artifact — `WebFetch` returns **HTTP 403** because it was created in a different session (params like `?org=…&open_in_browser=1` don't change this; proxy is healthy — verified). Consequences:
- Roasting/revising it must be done **locally** in the desktop app (where both the skill and the artifact live), **or**
- Paste the page's HTML/visible text into chat and the cloud session can roast + revise, then redeploy to the **same artifact URL** so the link doesn't change.

## State
- No code changes to the demo sites. Working branch untouched except for this `docs/memory/` file.
- Repo contains 6 local-business demo sites (greystone-cleaners, kays-flowers, peach-auto, liberty-cleaners, tire-outlet, daily-edition) — earlier informal "roast" noted: recurring placeholders, one phone number repeated 10× on Greystone, and `daily-edition` is the only site loading external Google Fonts.

## Next steps / open questions
1. Run `/roast the "What We Could Build You" page for Oak Bridge — apply the revisions the verdict calls for` **in the desktop app** (open the artifact's conversation first so it's in context), OR paste the page content here.
2. Give the roast a **target audience/goal** (e.g. "Oak Bridge's owner deciding whether to pay for this build" / "book a discovery call") — personas cut sharper with a goal attached.
3. If verdict = RESHAPE, review the proposed change list before auto-applying; redeploy to the **existing** artifact URL, not a new one.
4. Decide deliverable: view on laptop vs. shareable client link (needs the artifact's **Share** toggle turned on).

## How to pull this context later
- Future cloud session: this file is in the repo — just read `docs/memory/2026-07-22-roast-oak-bridge.md`.
- Local desktop: run `/session-handoff` before `/clear` for the local-side summary.
