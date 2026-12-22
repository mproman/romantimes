# Writing the daily edition

A scheduled Claude task follows these steps each morning. Run them by hand the same way.

## 1. Set up

- Work on `main` and pull first: `git checkout main && git pull --ff-only origin main`.
- Today's date is the edition date, in Eastern time (`TZ=America/New_York date +%F`).
- If `editions/<today>.json` already exists, refresh it: keep its stories, add new ones and update changed ones. Do not start over.

## 2. Gather stories

Search the web for news published or updated since the last edition (normally the past 24 hours; back to the previous edition's date after a gap). Off hours may reach back about a week.

| Section | Covers | Aim for |
|---|---|---|
| `cyber` | Breaches, ransomware, vulnerabilities, CISA and vendor advisories | 5–8 |
| `ai-security` | Attacks on and by AI systems, AI red-teaming, model security, agent security | 4–6 |
| `ai` | AI labs, models, products, research, funding | 4–6 |
| `policy` | Laws, regulation and government action on tech, AI and cyber | 3–6 |
| `national-security` | Defense, intelligence, state-backed hacking, the tech and security side of conflicts | 4–6 |
| `quantum` | Quantum computing and post-quantum cryptography | 3–6 |
| `off-hours` | Groups in this order: Soccer, NFL, NCAA football (Wake Forest), Cars, Whisky, Books, Extreme sports | 2–3 per group |

Rules:

- Use only stories you found and opened. Every `url` must be the `https://` link to that report. Never invent or guess a URL, a date or a time.
- Prefer the original reporter or the primary source (agency advisories, company posts) over aggregators.
- One story per event. If several outlets cover it, link the best one.
- Leave out stories already in the previous edition unless there is real news; then mark the new one `"updated": true`.

## 3. Write each headline

- One plain sentence that says what happened, in the past or present tense, ending with a period.
- Name who did what, with the key number if there is one. No hype, no questions, no "could" or "might" unless the source says so.
- About 12–25 words. Write it yourself from the report; do not copy the source's headline.

## 4. Build the file

Write `editions/<today>.json`:

```json
{
"date": "YYYY-MM-DD",
"updated": "6:05 AM ET",
"window": "Stories published or updated December 21 and 22, 2026. Off hours reaches back about a week.",
"stories": [
{"section": "cyber", "top": 1, "text": "…", "source": "Publisher", "url": "https://…", "date": "YYYY-MM-DD", "time": "10:37 AM"}
]
}
```

- `updated` is the Eastern time you finish.
- `window` names the days the stories come from.
- Give `top` ranks 1, 2, 3… to the 12–15 most important stories across all sections except off hours. 1 is the lead story.
- `time` is the Eastern publish time, only when the source shows it.
- Order stories by section as in the table, and off hours by group in the order listed.
- For field details see the table in `README.md`.

Then add the edition to the top of `editions/index.json` with a one-line `lead`: the top story, as a short sentence. If today's entry is already there, update its lead instead of adding a second one.

## 5. Check and publish

```
python3 scripts/check_edition.py
```

Fix every error it reports. Then commit and push to `main`:

```
git add editions
git commit -m "Edition for YYYY-MM-DD"
git push origin main
```

Vercel redeploys from `main` when the push lands. If the push is rejected because `main` moved, pull with `--rebase` and push again. Never force-push.
