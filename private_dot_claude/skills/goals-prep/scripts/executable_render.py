#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# ///
"""Render analysis.json (+ github.json, meetings.json) from a run dir into one self-contained index.html."""

from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

GRADES = {'done': 'Done', 'partial': 'Partial', 'missed': 'Missed', 'unknown': 'No evidence', 'none': 'No goal set'}
GOAL_ROLES = {'product_eng', 'leadership'}


def e(value: object) -> str:
    return html.escape(str(value or ''), quote=True)


def links(items: list[dict]) -> str:
    return ' · '.join(f'<a href="{e(i["url"])}">{e(i["label"])}</a>' for i in items or [] if i.get('url'))


def chip(grade: str) -> str:
    return f'<span class="chip g-{e(grade)}">{e(GRADES.get(grade, grade))}</span>'


def spark(goals: list[dict]) -> str:
    cells = ''.join(f'<i class="g-{e(g["grade"])}" title="{e(GRADES[g["grade"]])}: {e(g["goal"])}"></i>' for g in goals)
    return f'<span class="spark">{cells or "<i class=g-none title=\"No goal set\"></i>"}</span>'


def display_name(p: dict) -> str:
    return p['name'] + (' (P)' if p.get('oncall') == 'primary' else '')


def bullets(items: list[str]) -> str:
    return '<ul>' + ''.join(f'<li>{e(x)}</li>' for x in items) + '</ul>' if items else ''


def goal_list(goals: list[dict], empty: str) -> str:
    rows = ''.join(
        f'<li>{chip(g["grade"])} <span>{e(g["goal"])}</span>'
        f'<div class="ev">{e(g.get("evidence"))} {links(g.get("links", []))}</div></li>'
        for g in goals
    )
    return f'<ul class="goals">{rows or "<li>" + chip("none") + " " + e(empty) + "</li>"}</ul>'


def gh_line(gh: dict | None) -> str:
    if not gh:
        return ''
    med = gh.get('median_hours_to_first_review')
    stale = sum(1 for p in gh.get('open', []) if p.get('age_days', 0) > 7)
    return (
        f'<p class="meta">GitHub this week: {len(gh.get("merged", []))} merged, {len(gh.get("open", []))} open ({stale} older than 7 days), '
        f'{gh.get("reviews_given", 0)} reviews given' + (f', median {med}h to first review' if med is not None else '')
        + (f', {len(gh["reviews_owed"])} review requests waiting on them' if gh.get('reviews_owed') else '') + '</p>'
    )


def meeting_items(p: dict, run: dict) -> str:
    first = p['name'].split()[0].lower()
    items = [i for i in run.get('meetings', {}).get('action_items', []) if str(i.get('person', '')).split(' ')[0].lower() == first]
    if not items:
        return ''
    return '<h3>Action items from meetings</h3><ul>' + ''.join(
        f'<li>{e(i["text"])} <span class="meta">{e(i.get("meeting"))}{", due " + e(i["due"]) if i.get("due") else ""}</span> '
        f'{links([{"label": "clip", "url": i.get("url")}])}</li>'
        for i in items) + '</ul>'


def rewrite_dm(p: dict) -> str:
    r = p['rewrite']
    return f'Hey {p["name"].split()[0]}, one idea for next week\'s goal so it\'s easy to call done on Friday: "{r["better"]}". Change it however fits.'


def draft_goals(p: dict) -> str:
    d = p.get('draft_goals')
    if not d:
        return ''
    restart = f'<h3>First week back</h3>{bullets(d["restart"])}' if d.get('restart') else ''
    return f'<section class="dm"><h3>Draft goals for your Linear update</h3><pre id="dg-{p["slug"]}">{e(d["markdown"])}</pre><button data-copy="dg-{p["slug"]}">Copy</button>{restart}</section>'


def handoff(p: dict) -> str:
    lines = [f'# Goals handoff for {p["name"]}', '', 'Walk me through closing out or acting on each item. Ask before anything outward-facing.', '']
    for g in p.get('goals', []):
        lines.append(f'- [{GRADES[g["grade"]]}] {g["goal"]}: {g.get("evidence", "")} ' + ' '.join(l['url'] for l in g.get('links', []) if l.get('url')))
    for key, title in (('open_items', 'Open items'), ('kao_lens', 'What Kao would push on'), ('next_week', 'Proposed goals for next week')):
        if p.get(key):
            lines += ['', f'## {title}'] + [f'- {x}' for x in p[key]]
    return '\n'.join(lines)


def person_page(p: dict, gh: dict | None, run: dict) -> str:
    slug = e(p['slug'])
    oncall = p.get('oncall_goals')
    rewrite = p.get('rewrite')
    sections = ''.join(
        f'<h3>{title}</h3>{bullets(p.get(key, []))}'
        for key, title in (('open_items', 'Open asks'), ('kao_lens', 'What Kao would push on'), ('next_week', 'Goal shape for Monday'))
        if p.get(key)
    )
    return f'''
<article id="{slug}" class="person">
  <header><h2>{e(display_name(p))}</h2><p class="role">{e(p.get("role"))}{" · " + e(p["role_note"]) if p.get("role_note") else ""}</p></header>
  <div class="ask"><b>Ask</b><p>{e(p.get("ask"))}</p></div>
  {f'<p class="praise"><b>Credit:</b> {e(p["praise"])}</p>' if p.get("praise") else ''}
  {goal_list(p.get("goals", []), p.get("no_goal_note", "No weekly goal on record."))}
  {f'<h3>On-call (primary)</h3>{goal_list(oncall, "")}' if oncall else ''}
  {sections}
  {f'<section class="dm"><h3>Private goal suggestion</h3><p class="meta">As said: {e(rewrite["original"])}</p><pre id="rw-{slug}">{e(rewrite_dm(p))}</pre><button data-copy="rw-{slug}">Copy DM</button></section>' if rewrite else ''}
  {f'<section class="dm"><h3>DM before the meeting</h3><p class="meta">{e(p["dm"].get("reason"))}</p><pre id="dm-{slug}">{e(p["dm"]["text"])}</pre><button data-copy="dm-{slug}">Copy</button></section>' if p.get("dm") else ''}
  {draft_goals(p)}
  {f'<section class="dm"><h3>Handoff for an AI session</h3><pre id="ho-{slug}" class="small">{e(handoff(p))}</pre><button data-copy="ho-{slug}">Copy handoff</button></section>' if p.get("handoff") else ''}
  <details><summary>Prep detail</summary>{gh_line(gh)}{meeting_items(p, run)}{bullets(p.get("followups", []))}<p class="meta">{links(p.get("sources", []))}</p></details>
</article>'''


def summary_page(a: dict) -> str:
    s = a['summary']
    graded = [p for p in a['people'] if p.get('goals') or p.get('role_kind') in GOAL_ROLES]
    checkins = [p for p in a['people'] if p not in graded]
    rows = ''.join(
        f'<a class="row" href="#{e(p["slug"])}"><span class="nm">{e(display_name(p))}</span>{spark(p.get("goals", []))}'
        f'<span class="nt">{e(p.get("summary_note"))}</span></a>'
        for p in graded
    )
    chips = ' '.join(f'<a class="ci" href="#{e(p["slug"])}">{e(p["name"])}</a>' for p in checkins)
    legend = ''.join(f'<span><i class="g-{k}"></i>{v}</span>' for k, v in GRADES.items())
    return f'''
<article id="summary" class="person">
  <h2>{e(a["meeting"]["title"])}</h2><p class="role">{e(a["meeting"]["when"])}</p>
  <div class="legend">{legend}</div>
  <nav class="roster">{rows}</nav>
  <p class="meta">Check-ins without goals: {chips}</p>
  <h3>Before the meeting</h3>{bullets(s.get("before", []))}
  <h3>For the room</h3>{bullets(s.get("themes", []))}
  <h3>Parking lot</h3>{bullets(s.get("parking_lot", []))}
  <details><summary>Caveats</summary>{bullets(s.get("caveats", []))}</details>
</article>'''


CSS = '''
:root{color-scheme:light dark;--bg:light-dark(#fff,#0b0b0b);--ink:light-dark(#111,#eee);--mute:light-dark(#555,#aaa);--line:light-dark(#ddd,#333);--fld:light-dark(#b8f5d0,#0d2b1b);--fink:light-dark(#000,#b8f5d0)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Inter,system-ui,sans-serif;overflow-x:clip}
h2,h3{font-family:"Space Grotesk",Inter,sans-serif;line-height:1.1;margin:.2em 0 .3em}h2{font-size:28px}h3{font-size:17px;margin-top:1.1em}
a{color:inherit}
.top{position:sticky;top:0;z-index:2;background:var(--bg);border-bottom:1px solid var(--line)}
.tabs{display:flex;gap:4px;overflow-x:auto;padding:6px max(12px,2vw)}
.tabs a{flex:none;padding:6px 9px;border-radius:6px;text-decoration:none;font-size:14px}.tabs a.on{background:var(--fld);color:var(--fink);font-weight:600}
.clock{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;padding:6px max(12px,2vw);border-top:1px solid var(--line);font-size:14px}
main{max-width:860px;margin:0 auto;padding:12px max(12px,2vw) 64px}
.person{display:none}.person.show{display:block}
.legend{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:13px;color:var(--mute)}.legend i{display:inline-block;width:10px;height:10px;margin-right:4px;vertical-align:-1px}
.roster{display:grid;margin-top:8px}
.row{display:grid;grid-template-columns:minmax(0,11em) auto minmax(0,1fr);gap:4px 12px;align-items:center;padding:7px 2px;border-bottom:1px solid var(--line);text-decoration:none}
@media(max-width:560px){.row{grid-template-columns:minmax(0,1fr) auto}.row .nt{grid-column:1/-1}}
.nm{font-weight:600}.nt{color:var(--mute);font-size:14px}
.spark{display:inline-flex;gap:2px}.spark i{display:block;width:14px;height:14px;border-radius:2px}
.g-done{background:#1f9d55;color:#fff}.g-partial{background:#e0a100;color:#000}.g-missed{background:#d64545;color:#fff}
.g-unknown{background:#7c8cff;color:#fff}.g-none{background:transparent;color:var(--ink);outline:1px dashed var(--mute);outline-offset:-1px}
.ci{display:inline-block;padding:2px 8px;border:1px solid var(--line);border-radius:10px;text-decoration:none;margin:2px 0}
.chip{display:inline-block;font-size:13px;padding:0 8px;border-radius:10px;margin-right:4px;white-space:nowrap}
.role{color:var(--mute);margin:0}
.ask{display:flex;gap:10px;background:var(--fld);color:var(--fink);padding:10px 14px;margin:10px 0;border-radius:4px}.ask p{margin:0;font-size:17px}
.praise{margin:6px 0}
.goals{list-style:none;padding:0;margin:6px 0}.goals li{padding:6px 0;border-bottom:1px solid var(--line)}.ev{color:var(--mute);font-size:14px}
.dm{border:1px solid var(--line);padding:10px 12px;margin:12px 0}.dm pre{white-space:pre-wrap;font:15px/1.45 Inter,sans-serif;margin:6px 0}.dm pre.small{font-size:13px}
button{font:inherit;min-height:36px;padding:0 12px;border:1px solid var(--ink);background:none;color:inherit;border-radius:4px;cursor:pointer}
details{margin-top:12px}summary{cursor:pointer;font-weight:600;min-height:32px}.meta{color:var(--mute);font-size:14px}
'''

JS = '''
{
const $=s=>document.querySelector(s),tabs=[...document.querySelectorAll('.tabs a')];
const show=()=>{const id=(location.hash||'#summary').slice(1),el=document.getElementById(id)?id:'summary';
document.querySelectorAll('.person').forEach(a=>a.classList.toggle('show',a.id===el));
tabs.forEach(a=>a.classList.toggle('on',a.getAttribute('href')==='#'+el));scrollTo(0,0)};
addEventListener('hashchange',show);show();
document.addEventListener('click',ev=>{const b=ev.target.closest('[data-copy]');if(!b)return;
navigator.clipboard.writeText(document.getElementById(b.dataset.copy).textContent).then(()=>{b.textContent='Copied'},()=>{b.textContent='Select and copy'})});
addEventListener('keydown',ev=>{if(ev.target.closest('input,textarea'))return;const i=tabs.findIndex(a=>a.classList.contains('on'));
if(ev.key==='ArrowRight'&&i<tabs.length-1)location.hash=tabs[i+1].getAttribute('href');if(ev.key==='ArrowLeft'&&i>0)location.hash=tabs[i-1].getAttribute('href')});
}
'''


def render(a: dict, gh: dict, run: dict) -> str:
    people = a['people']
    tabs = '<a href="#summary">Summary</a>' + ''.join(
        f'<a href="#{e(p["slug"])}">{e(p["name"].split()[0])}{" (P)" if p.get("oncall") == "primary" else ""}</a>' for p in people)
    clock = '<div class="clock"><a href="https://kyleking.me/meeting-tools/" target="_blank" rel="noopener">Meeting clock</a></div>'
    pages = summary_page(a) + ''.join(person_page(p, gh.get('people', {}).get(p.get('github', '')), run) for p in people)
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(a["title"])}</title>
<meta name="claude:search" content="Weekly engineering goals review prep. A roster of goal results as small colored squares per person, then one page per person with the question to ask, goal grades with evidence, and message drafts.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap">
<style>{CSS}</style></head><body>
<div class="top"><nav class="tabs">{tabs}</nav>{clock}</div><main>{pages}</main>
<script>{JS}</script></body></html>'''


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run_dir', type=Path)
    args = parser.parse_args()
    load = lambda name: json.loads((args.run_dir / name).read_text()) if (args.run_dir / name).exists() else {}  # noqa: E731
    out = args.run_dir / 'index.html'
    out.write_text(render(load('analysis.json'), load('github.json'), {'meetings': load('meetings.json')}))
    print(out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
