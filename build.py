#!/usr/bin/env python3
"""Build the outreach page from data.json.

    python3 build.py            # writes index.html
    python3 build.py --check    # validates data.json, writes nothing

The page is one self-contained HTML file: no fonts to fetch, no framework, no
build step beyond this script. Update data.json, run this, commit both.

What the page may carry: the running counts as numbers, today's five drafts,
and the reading list. Never the record of who was written to, which companies
replied, or the text of any reply. data.json is public, so it holds no such
record either; it is the only place these numbers come from.
"""

import argparse
import html
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data.json")
OUT = os.path.join(HERE, "index.html")

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
SHORT = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep",
         "Oct", "Nov", "Dec"]

# Anything matching these must never reach the built page.
FORBIDDEN = ["akshhkaushik@gmail.com", "aksh.heisenberg@gmail.com", "rurradvisors@gmail.com",
             "96677 60192", "9667760192"]

e = html.escape

# The signature line with his phone number is dropped from everything published.
# The drafts that actually send keep it; this page does not.
PHONE_LINES = ("+91 96677 60192", "+919667760192", "+91 9667760192")


def public_body(text):
    keep = []
    for line in text.splitlines():
        bare = line.replace(" ", "").replace("-", "")
        if any(bare.startswith(p.replace(" ", "")) and len(bare) <= len(p.replace(" ", "")) + 2
               for p in PHONE_LINES):
            continue
        keep.append(line)
    return "\n".join(keep)



def long_day(iso):
    y, m, d = (int(p) for p in iso.split("-"))
    return "%d %s %d" % (d, MONTHS[m - 1], y)


CSS = """
:root{
  --paper:#faf8f4; --ink:#16130f; --ink-2:#5f584d; --ink-3:#8b8377;
  --rule:#e3dbcd; --accent:#1d4d3f; --rust:#8f3b1e;
  --serif:"Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",Georgia,serif;
  --sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
  --mono:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);
  font:400 16px/1.6 var(--sans);
  -webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
a{color:inherit;text-decoration-color:var(--ink-3);text-underline-offset:3px;
  text-decoration-thickness:1px}
a:hover{color:var(--accent);text-decoration-color:var(--accent)}
a:focus-visible,button:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
.wrap{max-width:920px;margin:0 auto;padding:0 26px}

/* masthead */
.masthead{padding:64px 0 0}
.eyebrow{font:500 11px/1 var(--mono);letter-spacing:.16em;text-transform:uppercase;
  color:var(--ink-3);margin:0}
h1{font-family:var(--serif);font-weight:400;font-size:clamp(46px,7.5vw,80px);
  line-height:.92;letter-spacing:-.03em;margin:16px 0 0}
.dek{max-width:54ch;margin:20px 0 0;font-size:17px;line-height:1.55;color:var(--ink-2)}
.stats{display:grid;grid-template-columns:repeat(5,1fr);margin:40px 0 0;
  padding:0;border-top:1px solid var(--rule)}
.stats>div{padding:15px 14px 0 0}
.stats>div+div{padding-left:14px;border-left:1px solid var(--rule)}
.stats dt{font:500 10px/1.4 var(--mono);letter-spacing:.12em;text-transform:uppercase;
  color:var(--ink-3)}
.stats dd{margin:7px 0 0;font-family:var(--serif);font-size:27px;line-height:1;
  font-variant-numeric:tabular-nums}
.privacy{max-width:62ch;margin:22px 0 0;font-size:13px;line-height:1.6;color:var(--ink-3)}

/* tabs */
.tabs{position:sticky;top:0;z-index:9;display:flex;gap:26px;margin:34px 0 0;
  background:var(--paper);border-bottom:1px solid var(--rule);overflow-x:auto}
.tab{appearance:none;background:none;border:0;border-bottom:2px solid transparent;
  margin-bottom:-1px;padding:15px 0 13px;cursor:pointer;
  font:500 11.5px/1 var(--mono);letter-spacing:.12em;text-transform:uppercase;
  color:var(--ink-3);white-space:nowrap}
.tab:hover{color:var(--ink)}
.tab[aria-selected="true"]{color:var(--ink);border-bottom-color:var(--accent)}
.tab span{color:var(--ink-3);margin-left:6px;letter-spacing:0}

/* sections */
main{padding:0 0 90px}
section{padding-top:44px}
h2{font:500 11px/1 var(--mono);letter-spacing:.16em;text-transform:uppercase;
  color:var(--ink-3);margin:0 0 20px;padding-bottom:13px;border-bottom:1px solid var(--rule)}
.lede{max-width:66ch;margin:0 0 22px;font-size:15.5px;line-height:1.62;color:var(--ink-2)}
.lede strong{color:var(--ink);font-weight:600}
.note{max-width:66ch;margin:0 0 26px;font-size:14px;line-height:1.6;color:var(--ink-2);
  padding-left:18px;border-left:2px solid var(--rule)}
.note b{font:500 10.5px/1 var(--mono);letter-spacing:.12em;text-transform:uppercase;
  color:var(--ink-3);display:block;margin-bottom:7px}

/* drafts */
.draft{padding:34px 0;border-bottom:1px solid var(--rule)}
.draft:last-child{border-bottom:0;padding-bottom:0}
.draft-head{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 13px}
.draft-n{font:500 10.5px/1 var(--mono);color:var(--ink-3);letter-spacing:.1em}
.draft h3{font-family:var(--serif);font-weight:400;font-size:29px;line-height:1.1;
  letter-spacing:-.015em;margin:0}
.where{font:400 11.5px/1.5 var(--mono);color:var(--ink-3)}
.meta{display:grid;grid-template-columns:104px minmax(0,1fr);gap:11px 20px;
  margin:20px 0 0;font-size:14px;max-width:70ch}
.meta dt{font:500 10px/1.7 var(--mono);letter-spacing:.12em;text-transform:uppercase;
  color:var(--ink-3);padding-top:2px}
.meta dd{margin:0;line-height:1.5}
.src{display:block;margin-top:3px;font:400 11.5px/1.5 var(--mono)}
.src a{color:var(--ink-3)}
.src a:hover{color:var(--accent)}
.branch{margin:18px 0 0;font-size:13px;line-height:1.55;color:var(--ink-3);
  font-style:italic;max-width:70ch}
.branch b{font:500 10px/1 var(--mono);font-style:normal;letter-spacing:.12em;
  text-transform:uppercase;color:var(--ink-2);margin-right:8px}
.letter{margin:22px 0 0;padding:2px 0 2px 20px;border-left:2px solid var(--rule);
  max-width:66ch}
.letter .subject{margin:0 0 12px;font-size:13.5px;font-weight:600}
.letter pre{margin:0;white-space:pre-wrap;overflow-wrap:anywhere;
  font-family:var(--serif);font-size:15.5px;line-height:1.62;color:var(--ink)}
.fit{max-width:66ch;margin:16px 0 0;font-size:13.5px;line-height:1.6;color:var(--ink-2)}
.caveat{max-width:66ch;margin:16px 0 0;padding:13px 16px;border:1px solid var(--rule);
  border-radius:2px;font-size:13px;line-height:1.6;color:var(--ink-2)}
.caveat b{display:block;font:500 10px/1 var(--mono);letter-spacing:.12em;
  text-transform:uppercase;color:var(--ink-3);margin-bottom:7px}

/* news */
.news{padding:26px 0;border-bottom:1px solid var(--rule)}
.news:last-child{border-bottom:0;padding-bottom:0}
.news h3{font-family:var(--serif);font-weight:400;font-size:23px;line-height:1.2;
  letter-spacing:-.01em;margin:0 0 10px}
.news p{margin:0 0 9px;font-size:14.5px;line-height:1.62;color:var(--ink-2);max-width:68ch}
.news .src{margin-top:2px}

/* footer */
.foot{border-top:1px solid var(--rule);padding:28px 0 70px;
  font:400 11.5px/1.9 var(--mono);color:var(--ink-3)}
.foot p{margin:0}
.foot a{color:var(--ink-2)}

@media (max-width:720px){
  .wrap{padding:0 18px}
  .masthead{padding-top:44px}
  .dek{font-size:16px}
  .stats{grid-template-columns:repeat(2,1fr);margin-top:32px}
  .stats>div{padding:13px 10px 0 0}
  .stats>div+div{padding-left:10px}
  .stats>div:nth-child(3){border-left:0;padding-left:0}
  .stats>div:nth-child(n+3){border-top:1px solid var(--rule);margin-top:14px}
  .stats dd{font-size:23px}
  .tabs{gap:20px}
  .meta{grid-template-columns:1fr;gap:2px}
  .meta dt{padding-top:12px}
  .draft h3{font-size:26px}
  .letter pre{font-size:15px}
}
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>Outreach \u2014 Aksh Kaushik</title>
<meta name="description" content="Today's five cold emails to AI startups, the sources behind them, and a reading list of new AI startups doing unusual things.">
<meta property="og:title" content="Outreach \u2014 Aksh Kaushik">
<meta property="og:description" content="Today's five cold emails to AI startups, the sources behind them, and a reading list.">
<meta property="og:type" content="website">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><rect width='32' height='32' fill='%2316130f'/><text x='16' y='22' font-family='Georgia,serif' font-size='17' fill='%23faf8f4' text-anchor='middle'>a</text></svg>">
<style>__CSS__</style>
</head>
<body>
<div class="wrap">
"""

SCRIPT = """<script>
(function(){
  var tabs = [].slice.call(document.querySelectorAll('.tab'));
  var panels = [].slice.call(document.querySelectorAll('[role="tabpanel"]'));
  function show(id, push){
    if (!document.getElementById(id)) id = 'drafts';
    panels.forEach(function(p){ p.hidden = p.id !== id; });
    tabs.forEach(function(t){ t.setAttribute('aria-selected', t.dataset.panel === id ? 'true' : 'false'); });
    if (push) history.replaceState(null, '', '#' + id);
  }
  tabs.forEach(function(t){
    t.addEventListener('click', function(){ show(t.dataset.panel, true); });
  });
  show((location.hash || '').replace('#',''), false);
})();
</script>
"""


def stats(items):
    out = []
    for label, value in items:
        out.append('<div><dt>%s</dt><dd>%s</dd></div>' % (e(label), e(str(value))))
    return '<dl class="stats">%s</dl>' % "".join(out)


def draft_articles(drafts):
    out = []
    for i, d in enumerate(drafts, 1):
        status = {"sent": "Sent", "ready": "Ready", "held": "Held"}[d["status"]]
        branch_label = "Branch: hiring" if d["branch"] == "hiring" else "Branch: no posted role"
        branch_text = (
            "The first line names the role and where it was seen."
            if d["branch"] == "hiring"
            else "No posted role, so it is written around the work their product needs."
        )
        caveat = (
            '<p class="caveat"><b>Worth knowing</b>%s</p>' % e(d["caveat"])
            if d.get("caveat") else ""
        )
        out.append(
            '<article class="draft">'
            '<div class="draft-head"><span class="draft-n">%02d</span>'
            '<h3>%s</h3><span class="where">%s</span></div>'
            '<dl class="meta">'
            '<dt>Status</dt><dd>%s. %s</dd>'
            '<dt>Funding</dt><dd>%s<span class="src"><a href="%s">%s</a></span></dd>'
            '<dt>%s</dt><dd>%s<span class="src"><a href="%s">%s</a></span></dd>'
            '<dt>Goes to</dt><dd>%s</dd>'
            '</dl>'
            '<p class="branch"><b>%s</b>%s</p>'
            '<div class="letter"><p class="subject">Subject: %s</p><pre>%s</pre></div>'
            '<p class="fit">%s</p>%s'
            '</article>'
            % (i, e(d["name"]), e(d["where"]), status, e(d["statusLine"]),
               e(d["funding"]), e(d["fundingUrl"]), e(d["fundingSource"]),
               "Hiring" if d["branch"] == "hiring" else "Roles",
               e(d["hiringLine"]), e(d["hiringUrl"]),
               "Hiring source" if d["branch"] == "hiring" else "Their page",
               e(d["route"]), branch_label, branch_text,
               e(d["subject"]), e(public_body(d["body"])), e(d["fit"]), caveat)
        )
    return "".join(out)


def count_word(n):
    """The number of news items, spelled out, so the lede cannot say five and list six."""
    words = {0: "No", 1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six",
             7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten"}
    return words.get(n, str(n))


def short_day(iso):
    y, m, d = (int(x) for x in iso.split("-"))
    return "%d %s" % (d, SHORT[m - 1])


def not_cold_note(data):
    """Mail that is not cold outreach gets its own line: counted, never hidden,
    never named. Ids make the record complete without publishing who was written to."""
    rows = data.get("notCold") or []
    if not rows:
        return ""
    threads = sum(1 for r in rows if r.get("kind") == "thread")
    keepers = sum(1 for r in rows if r.get("kind") == "maintainer")
    parts = []
    if threads:
        parts.append("%d repl%s in threads that were already open" % (threads, "y" if threads == 1 else "ies"))
    if keepers:
        parts.append("%d note%s to maintainers of projects he contributes to" % (keepers, "" if keepers == 1 else "s"))
    items = "; ".join(
        "%s \u00b7 %s \u00b7 %s" % (short_day(r["on"]),
                                     "a note to a maintainer" if r.get("kind") == "maintainer" else "a reply in an open thread",
                                     r["id"])
        for r in rows)
    return ('<p class="privacy">Not counted above: %d mail%s that %s not cold outreach, %s. '
            'Each one, newest first, with its message id: %s.</p>'
            % (len(rows), "" if len(rows) == 1 else "s", "is" if len(rows) == 1 else "are",
               " and ".join(parts), items))


def news_items(news):
    out = []
    for n in news:
        out.append(
            '<article class="news"><h3>%s</h3>'
            '<p>%s</p><p>%s</p>'
            '<span class="src"><a href="%s">%s</a></span></article>'
            % (e(n["name"]), e(n["what"]), e(n["why"]), e(n["sourceUrl"]), e(n["source"]))
        )
    return "".join(out)


def validate(data):
    problems = []
    for key in ("updated", "batchDate", "sentAsOf", "counts", "sendRule", "drafts", "news"):
        if key not in data:
            problems.append("missing key: %s" % key)
    if "counts" in data:
        for key in ("sent", "replied", "noreply", "bounced"):
            if not isinstance(data["counts"].get(key), int):
                problems.append("counts.%s must be an integer" % key)
    for key in ("mails", "replies", "replyFrom", "replyOn"):
        if key in data:
            problems.append("%s must not be in data.json: the public repo carries counts only" % key)
    for d in data.get("drafts", []):
        for key in ("name", "where", "status", "statusLine", "funding", "fundingUrl",
                    "fundingSource", "branch", "hiringLine", "hiringUrl", "route",
                    "subject", "body", "fit"):
            if not d.get(key):
                problems.append("draft %r missing %s" % (d.get("name"), key))
        if d.get("branch") not in ("hiring", "skills"):
            problems.append("draft %r has unknown branch" % d.get("name"))
        if d.get("status") not in ("sent", "held", "ready"):
            problems.append("draft %r has unknown status" % d.get("name"))
    for r in data.get("notCold", []):
        for key in ("on", "kind", "id"):
            if not r.get(key):
                problems.append("notCold row missing %s" % key)
        if r.get("kind") not in ("thread", "maintainer"):
            problems.append("notCold row has unknown kind %r" % r.get("kind"))
    for n in data.get("news", []):
        for key in ("name", "what", "why", "source", "sourceUrl"):
            if not n.get(key):
                problems.append("news item %r missing %s" % (n.get("name"), key))
    return problems


def build(data):
    drafts = data["drafts"]
    news = data["news"]
    counts = data["counts"]

    sent = sum(1 for d in drafts if d["status"] == "sent")
    ready = sum(1 for d in drafts if d["status"] == "ready")
    held = sum(1 for d in drafts if d["status"] == "held")
    if sent:
        status_sentence = "%d of today\u2019s five went out" % sent
    else:
        status_sentence = "None of today\u2019s five has gone out yet"
    if ready:
        status_sentence += "; %d %s ready to go out" % (ready, "is" if ready == 1 else "are")
    if held:
        status_sentence += "; %d %s held" % (held, "is" if held == 1 else "are")
    status_sentence += "."

    body = []
    body.append(HEAD.replace("__CSS__", CSS))
    body.append(
        '<header class="masthead">'
        '<p class="eyebrow">Aksh Kaushik</p>'
        '<h1>Outreach</h1>'
        '<p class="dek">Cold mail to AI startups, kept in the open: today\u2019s five, the news behind '
        'them, and a running count of what has gone out.</p>'
        + stats([("Mails sent", counts["sent"]), ("Came back", counts["replied"]),
                 ("Replies overall", counts.get("repliedAny", counts["replied"])),
                 ("Bounced", counts["bounced"]), ("Drafts today", len(drafts))])
        + '<p class="privacy">Counts only, no names: who was written to, which companies answered '
        'and what they said stay in a private log. What is here is today\u2019s batch and the '
        'reading list.</p>'
        + '</header>'
        '<nav class="tabs" role="tablist" aria-label="Sections">'
        '<button class="tab" role="tab" data-panel="drafts" aria-selected="true" aria-controls="drafts">'
        'Drafts<span>%d</span></button>'
        '<button class="tab" role="tab" data-panel="news" aria-selected="false" aria-controls="news">'
        'News<span>%d</span></button>'
        '</nav><main>' % (len(drafts), len(news))
    )

    # Drafts
    body.append(
        '<section id="drafts" role="tabpanel" aria-label="Drafts">'
        '<h2>Today\u2019s five</h2>'
        '<p class="lede">Five AI startups a day, each one either hiring or freshly funded. '
        'Every draft is written from one of two branches: a posted role, or the work the product '
        'needs. %s</p>'
        '<p class="note"><b>How they get sent</b>%s Every draft goes from Aksh’s personal Gmail with '
        'the CV attached, subject line <em>I would love to contribute to &lt;Company&gt;</em>, and '
        'only to an address the company publishes.</p>'
        '%s</section>'
        % (status_sentence, e(data["sendRule"]["configured"]), draft_articles(drafts))
    )

    # News
    body.append(
        '<section id="news" role="tabpanel" aria-label="News" hidden>'
        '<h2>New AI startups doing unusual things</h2>'
        '<p class="lede">%s thing%s worth knowing about, each read at the source on %s. This is the '
        'reading list, not a hiring list.</p>%s</section>'
        % (count_word(len(news)), "" if len(news) == 1 else "s",
           e(long_day(data["updated"])), news_items(news))
    )

    body.append(
        '</main>'
        + not_cold_note(data)
        + '<footer class="foot">'
        '<p>Updated %s. Built from <code>data.json</code> by <code>build.py</code>; '
        'the daily job rewrites the data and the page is rebuilt from it.</p>'
        '<p><a href="https://github.com/akshhkaushik/outreach-log">Repository</a> \u00b7 '
        '<a href="https://github.com/akshhkaushik">GitHub</a> \u00b7 '
        '<a href="https://www.linkedin.com/in/aksh-kaushik-047187317/">LinkedIn</a></p>'
        '</footer></div>' % e(long_day(data["updated"]))
    )
    body.append(SCRIPT)
    body.append("</body>\n</html>\n")
    return "".join(body)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    with open(DATA, encoding="utf-8") as fh:
        data = json.load(fh)

    problems = validate(data)
    if problems:
        print("data.json has %d problem(s):" % len(problems), file=sys.stderr)
        for p in problems:
            print("  - " + p, file=sys.stderr)
        return 1

    page = build(data)
    for bad in FORBIDDEN:
        if bad in page:
            print("refusing to build: the page contains %s" % bad, file=sys.stderr)
            return 1
    if args.check:
        print("data.json is valid: counts %s, %d drafts, %d news items"
              % (data["counts"], len(data["drafts"]), len(data["news"])))
        return 0

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(page)
    print("wrote %s (%d KB): counts %s, %d drafts, %d news"
          % (OUT, len(page.encode("utf-8")) // 1024, data["counts"],
             len(data["drafts"]), len(data["news"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())

