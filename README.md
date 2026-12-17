# Outreach log

A public log of cold mail to AI startups: today's five drafts with the funding and hiring sources behind them, a reading list of new AI startups doing unusual things, and a running count of what has gone out.

Live page: https://akshhkaushik.github.io/outreach-log/

## What is on the page

- **Drafts.** Five startups a day, each one either hiring or freshly funded. Every draft names its branch: written from a posted role, or written around the work the product needs. Each carries its funding source and its hiring source.
- **News.** New AI startups doing unusual things, each read at the source.
- **Counts.** How many mails have gone out, how many came back, how many bounced. Numbers only.

## What is deliberately not on the page

The record of who was written to, which companies replied, what they said, and any attachment. That stays in a private log. `data.json` in this repository holds counts, not rows, so the published source cannot leak it. `build.py` refuses to build if the owner's address appears in the output.

## How it is built

`index.html` is generated, never hand-edited. `build.py` reads `data.json` and writes the page.

    python3 build.py --check   # validate data.json, write nothing
    python3 build.py           # rewrite index.html

The daily job rewrites `data.json` and commits it. The `rebuild` workflow runs `build.py` on every push and commits the regenerated `index.html`; GitHub Pages serves the repository root.

## data.json

| key | what it holds |
| --- | --- |
| `updated` | ISO date the page was last rebuilt from new data |
| `batchDate` | ISO date of the batch the drafts belong to |
| `sentAsOf` | ISO date the counts are current to |
| `counts` | `sent`, `replied`, `noreply`, `bounced`, all integers |
| `sendRule.configured` | one sentence on when the batch sends |
| `drafts[]` | `name`, `where`, `status` (`sent` or `held`), `statusLine`, `funding`, `fundingUrl`, `fundingSource`, `branch` (`hiring` or `skills`), `hiringLine`, `hiringUrl`, `route`, `subject`, `body`, `fit`, optional `caveat` |
| `news[]` | `name`, `what`, `why`, `source`, `sourceUrl`, `on` |

Run `python3 build.py` after editing. It validates every required field and stops on anything missing.
