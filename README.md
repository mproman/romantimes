# Roman Times

A daily news front page. One plain sentence per story, with its source and time, linked to the original report.

It is a static site with no build step: one HTML page that reads each day's edition from a JSON file.

## Files

- `index.html`: the page, with its styles and script
- `editions/index.json`: the list of editions, newest first
- `editions/YYYY-MM-DD.json`: one file per day
- `vercel.json`, `.vercelignore`: Vercel hosting settings
- `EDITION.md`: how the daily edition is written
- `scripts/check_edition.py`: checks the editions before they are published

## Preview

The page loads its data with `fetch`, so open it through a local server, not as a file:

```
python3 -m http.server 8000
```

Then go to http://localhost:8000.

## Deploy on Vercel

Import the repository in Vercel and deploy. `vercel.json` sets the project up as a static site: no framework, no install or build step, files served from the repository root. Edition files are served with `Cache-Control: max-age=0, must-revalidate`, so a new edition shows as soon as its deploy finishes. `.vercelignore` keeps this README off the site.

From the command line: `npx vercel` for a preview, `npx vercel --prod` for production.

## Daily updates

A scheduled Claude task writes a new edition every morning at 5:37 AM Eastern by following `EDITION.md`, checks it with `scripts/check_edition.py` and pushes it to `main`. Vercel then redeploys. A page left open reloads the edition when you come back to its tab after 10 minutes or more.

## Add an edition

1. Create `editions/YYYY-MM-DD.json` in the same shape as an existing one.
2. Add the date and a one-line lead to the top of `editions/index.json`. The first entry is the one the page opens on.

Each story has these fields:

| Field | Required | Use |
|---|---|---|
| `section` | Yes | `cyber`, `ai-security`, `ai`, `policy`, `national-security`, `quantum` or `off-hours` |
| `text` | Yes | The headline, as one sentence |
| `source`, `url` | Yes | Publisher name and an `https://` link to the report |
| `date` | Yes | Publish date, as `YYYY-MM-DD` |
| `time` | No | Eastern time, such as `10:37 AM`. Leave it out if unknown |
| `top` | No | Rank on the Top tab. Stories without it stay in their section |
| `group` | No | Subheading, used in Off hours |
| `updated` | No | `true` shows "Updated" before the date |

Off hours groups, in order: Soccer, NFL, NCAA football (Wake Forest), Cars, Whisky, Books, Extreme sports.

To add or rename a section, edit the `S` list at the top of the script in `index.html`.

## Credits

Headlines are written by Claude (AI) from each source's own report. The format follows [Morning Meds](https://news.medgold.co) by Med Gold.
