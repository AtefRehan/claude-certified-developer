"""Builds index.html and assets/pop/d<n>.js from data/lessons.json + data/struct.json.
Run from inside this folder:  python src/build.py
Same structure as the CCAR-F Field Guide: one page (the study plan), with each lesson's text, key concepts and
checkpoint questions in a pop-up loaded per domain."""
import json, re, html, os, shutil, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
POP = os.path.join(ROOT, 'assets', 'pop')
shutil.rmtree(POP, ignore_errors=True)
os.makedirs(POP)

SITE = {'name': 'CCDV-F Field Guide', 'exam': 'Anthropic Claude Certified Developer – Foundations'}
TEST = 'https://www.certsafari.com/anthropic/quiz/claude-developer-foundations'
SRC = 'https://www.certsafari.com/anthropic/claude-developer-foundations/learn'

esc = lambda s: html.escape(str(s or ''), quote=True)


AR = re.compile('[\u0600-\u06FF]')
AR_LETTER = re.compile('[\u0621-\u064A]')


def md(s):
    s = esc(s)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)
    if AR.search(s):
        s = re.sub(r'\(([^()<>]*[A-Za-z][^()<>]*)\)', lambda m: m.group(0) if AR_LETTER.search(m.group(1)) else f'<bdi class="iso">({m.group(1)})</bdi>', s)
    return s


P = {
    'x': '<path d="M18 6 6 18M6 6l12 12"/>',
    'network': '<circle cx="12" cy="5" r="2.5"/><circle cx="5" cy="19" r="2.5"/><circle cx="19" cy="19" r="2.5"/><path d="M12 7.5V12m0 0-5.2 5.2M12 12l5.2 5.2"/>',
    'target': '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    'alert': '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4M12 17h.01"/>',
    'bookopen': '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2zM22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>',
    'book': '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/>',
    'bulb': '<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6M10 22h4"/>',
    'info': '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>',
    'moon': '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
    'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>',
    'arrowRight': '<path d="M5 12h14M12 5l7 7-7 7"/>',
    'arrowLeft': '<path d="M19 12H5M12 19l-7-7 7-7"/>',
    'arrowUp': '<path d="M12 19V5M5 12l7-7 7 7"/>',
    'chevronDown': '<path d="m6 9 6 6 6-6"/>',
    'bookmark': '<path d="m19 21-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/>',
    'external': '<path d="M15 3h6v6M10 14 21 3M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
    'quiz': '<rect x="8" y="2" width="8" height="4" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="m9 14 2 2 4-4"/>',
    'search': '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    'check': '<path d="M20 6 9 17l-5-5"/>',
    'checks': '<path d="M18 6 7 17l-5-5"/><path d="m22 10-7.5 7.5L13 16"/>',
    'party': '<path d="M5.8 11.3 2 22l10.7-3.79"/><path d="M4 3h.01M22 8h.01M15 2h.01M22 20h.01"/><path d="m22 2-2.24.75a2.9 2.9 0 0 0-1.96 3.12c.1.86-.57 1.63-1.45 1.63h-.38c-.86 0-1.6.6-1.76 1.44L14 10"/><path d="m22 13-.82-.33c-.86-.34-1.82.2-1.98 1.11-.11.7-.72 1.22-1.43 1.22H17"/><path d="m11 2 .33.82c.34.86-.2 1.82-1.11 1.98C9.52 4.9 9 5.52 9 6.23V7"/><path d="M11 13c1.93 1.93 2.83 4.17 2 5-.83.83-3.07-.07-5-2-1.93-1.93-2.83-4.17-2-5 .83-.83 3.07.07 5 2Z"/>',
}


def icon(name, cls=''):
    c = f' class="{cls}"' if cls else ''
    return f'<svg{c} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{P.get(name, P["info"])}</svg>'


# ------------------------------------------------------------------ data
struct = json.load(open(os.path.join(ROOT, 'data', 'struct.json'), encoding='utf8'))
pages = {d['title']: d for d in json.load(open(os.path.join(ROOT, 'data', 'lessons.json'), encoding='utf8'))}

GEN = os.path.join(ROOT, 'data', 'gen')


def paras(t):
    out = []
    for para in re.split(r'\n\s*\n', t or ''):
        if not para.strip(): continue
        parts = re.split(r'(`[^`]+`)', para.strip())
        marked = ''.join(x if i % 2 else x.replace('**', '\x01') for i, x in enumerate(parts))
        h = md(marked); o = False; r = ''
        for ch in h:
            if ch == '\x01':
                o = not o; r += '<strong>' if o else '</strong>'
            else:
                r += ch
        out.append(f'<p>{r}</p>')
    return ''.join(out)


domains, tasks = [], []
for i, dm in enumerate(struct):
    lessons, pct = [], 0.0
    for l in dm['lessons']:
        pgs = [pages[t] for t in (l['pages'] or [l['title']])]
        pct += float(pgs[0]['pct'] or 0)
        kc, obj, chk, pp = [], [], [], []
        for pg in pgs:
            m = re.split(r'\s+—\s+', re.sub(r'\s+', ' ', pg['kc']).strip(), maxsplit=1)
            if len(m) == 2: kc.append([md(m[0].strip()), md(m[1].strip())])
            obj += [md(o) for o in pg['obj']]
            for c in pg.get('checks', []):
                ty = c.get('type')
                if not ty or not c.get('q'): continue
                code = f'<pre><code>{esc(c["code"])}</code></pre>' if c.get('code') else ''
                if ty in ('choice', 'fill'):
                    opts = ''.join(f'<li>{md(o)}</li>' for o in c['opts'])
                    a = c['a']
                    q = f'<p>{md(c["q"])}</p>{code}<ol class="chk-opts">{opts}</ol>'
                    ans = f'<p><strong>{chr(65 + a)}.</strong> {md(c["opts"][a])}</p>'
                elif ty == 'order':
                    q = f'<p>{md(c["q"])} <em>(Order the steps.)</em></p><ul class="chk-opts chk-plain">' + ''.join(f'<li>{md(x)}</li>' for x in sorted(c['steps'], key=lambda x: sum(map(ord, x)) % 7)) + '</ul>'
                    ans = '<ol>' + ''.join(f'<li>{md(x)}</li>' for x in c['steps']) + '</ol>'
                else:
                    pr = c['pairs']
                    q = f'<p>{md(c["q"])} <em>(Match each item.)</em></p><ul class="chk-opts chk-plain">' + ''.join(f'<li>{md(x["term"])}</li>' for x in pr) + '</ul>'
                    ans = '<ul class="chk-plain">' + ''.join(f'<li>{md(x["term"])} → <strong>{md(x["definition"])}</strong></li>' for x in pr) + '</ul>'
                chk.append([q, ans, f'<p>{md(c.get("why") or "")}</p>'])
            pp.append({'t': pg['title'], 's': [{'h': esc(s['h']), 'b': s['html']} for s in pg['body']]})
        mins = sum(int(pg['mins'] or 0) for pg in pgs)
        gp = os.path.join(GEN, l['code'] + '.json')
        if os.path.exists(gp):
            g = json.load(open(gp, encoding='utf8'))
        else:
            print('MISSING', gp)
            g = {'summary': '', 'decisions': [], 'terms': [], 'traps': [], 'tips': []}
        ap = os.path.join(GEN, l['code'] + '.ar.json')
        if os.path.exists(ap):
            ar = json.load(open(ap, encoding='utf8'))
        else:
            print('MISSING', ap)
            ar = g
        for k in ('decisions', 'terms', 'traps', 'tips'):
            if len(ar[k]) != len(g[k]): raise SystemExit(f'{l["code"]}: Arabic {k} has {len(ar[k])} rows, English {len(g[k])}')
        pr = lambda e, a: [[md(x[0]), md(x[1]), md(y[0]), md(y[1])] for x, y in zip(e, a)]
        extra = {'sum': [paras(g['summary']), paras(ar['summary'])], 'dc': pr(g['decisions'], ar['decisions']), 'terms': pr(g['terms'], ar['terms']),
                 'traps': [[md(x['trap']), md(x['why']), md(x['fix']), md(y['trap']), md(y['why']), md(y['fix'])] for x, y in zip(g['traps'], ar['traps'])],
                 'tips': [[md(x), md(y)] for x, y in zip(g['tips'], ar['tips'])]}
        akc, aobj = ar.get('kc') or [], ar.get('obj') or []
        kc = [[x[0], x[1], md(akc[i][0]) if i < len(akc) else x[0], md(akc[i][1]) if i < len(akc) else x[1]] for i, x in enumerate(kc)]
        obj = [[o, md(aobj[i]) if i < len(aobj) else o] for i, o in enumerate(obj)]
        lessons.append({'code': l['code'], 'title': l['title'], 'mins': mins, 'pop': {
            'code': l['code'], 'pages': pp, 'kc': kc, 'obj': obj, 'chk': chk, **extra}})
        tasks.append({'code': l['code'], 'd': dm['n'], 'task': md(l['title']), 'n': [len(extra['dc']) + len(extra['terms']), len(extra['traps']), len(chk)]})
    domains.append({'n': dm['n'], 'name': dm['name'], 'weight': round(pct), 'lessons': lessons, 'color': f'var(--d{dm["n"]})'})
    with open(os.path.join(POP, f'd{dm["n"]}.js'), 'w', encoding='utf8') as f:
        f.write('window.CDVF_POP=window.CDVF_POP||{};window.CDVF_POP[%d]=%s;\n' % (dm['n'], json.dumps([x['pop'] for x in lessons], ensure_ascii=False)))

import time
VER = str(int(time.time()))

# ------------------------------------------------------------------ text
S = {
    'description': f'A study plan for the {SITE["exam"]} (CCDV-F) exam: every lesson in all 8 domains, with a summary, decisions &amp; terms and exam traps, plus the full lesson text and checkpoint questions.',
    'lead': 'Work through every lesson: read its summary, go over its decisions &amp; terms, drill its exam traps, then solve practice questions elsewhere. Tap a lesson to open it, and tick each step as you finish it. Your ticks stay in this browser.',
    'exam_note': 'The full lesson text, key concepts and checkpoint questions are taken from CertSafari\'s free lessons for the CCDV-F exam, which are cited to Anthropic\'s official documentation. Domain weights are the share of the exam CertSafari reports for each domain.',
}
STEPS = [
    {'k': 'sum', 'hash': 'summary', 'th': 'Summary', 'short': 'Summary', 'tab': 'Summary', 'ic': 'book', 'open': 'Open the summary'},
    {'k': 'dc', 'hash': 'decisions', 'th': 'Decisions & terms', 'short': 'Decisions & terms', 'tab': 'Decisions & terms', 'ic': 'target', 'open': 'Open the decisions & terms'},
    {'k': 'traps', 'hash': 'traps', 'th': 'Exam traps', 'short': 'Traps', 'tab': 'Traps', 'ic': 'alert', 'open': 'Open the exam traps'},
    {'k': 'q', 'hash': None, 'th': 'Practice questions', 'short': 'Practice Qs', 'ic': 'external', 'open': 'Open the practice test (new tab)'},
]
# Pop-up tabs: the three ticked steps, then the full lesson text and the checkpoint questions (no tick).
# i = index into a lesson's counts (tasks[].n), None = no counter.
POP_TABS = [
    {'k': 'sum', 'hash': 'summary', 'tab': 'Summary', 'ic': 'book', 'i': None},
    {'k': 'dc', 'hash': 'decisions', 'tab': 'Decisions & terms', 'ic': 'target', 'i': 0},
    {'k': 'traps', 'hash': 'traps', 'tab': 'Traps', 'ic': 'alert', 'i': 1},
    {'k': 'les', 'hash': 'lesson', 'tab': 'Lesson', 'ic': 'bookopen', 'i': None},
    {'k': 'chk', 'hash': 'checkpoints', 'tab': 'Checkpoints', 'ic': 'quiz', 'i': 2},
]
TXT = {
    'loading': 'Loading…', 'failed': "Couldn't load this. Check your connection and try again.",
    'quiz': 'Quiz mode: hide the answers', 'keyConcepts': 'Key concept', 'objectives': 'What you will be able to do',
    'keyTh': ['Concept', 'In short'], 'chkTh': ['Question', 'Answer', 'Why'],
    'decisions': 'Decisions', 'terms': 'Facts & terms', 'decideTh': ['Symptom in the question', 'Usual answer'], 'termsTh': ['Question', 'Answer'],
    'trxTh': 'Translate', 'trxOn': 'EN', 'trxOff': 'ع', 'trxTitle': 'Show this in Arabic',
    'trapsTh': ['The trap', "Why it's wrong", "What's actually true"], 'tips': 'How the exam tests this',
    'bm': 'Bookmark', 'bmRemove': 'Remove', 'bmConfirm': 'Remove all your bookmarks?',
    'bmKinds': {'dc': 'Decision', 'term': 'Fact & term', 'trap': 'Trap', 'chk': 'Checkpoint'},
}
BM_GROUPS = {'all': 'All', 'dc': 'Decisions & terms', 'trap': 'Traps', 'chk': 'Checkpoints', 'note': 'Notes'}
external = f'href="{TEST}" target="_blank" rel="noopener"'
n_steps = len(STEPS)
cols = 1 + n_steps

sprite = '<svg class="sprite" aria-hidden="true">' + ''.join(
    re.sub(r'^<svg[^>]*>', f'<symbol id="pi-{n}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">', icon(n)).replace('</svg>', '</symbol>')
    for n in dict.fromkeys([s['ic'] for s in STEPS] + [t['ic'] for t in POP_TABS] + ['bulb', 'target', 'book', 'bookmark', 'x'])) + '</svg>'


def open_link(code, s):
    href = f'href="#{code}/{s["hash"]}"' if s['hash'] else external
    t = esc(f'{s["open"]} · {code}')
    return f'<a class="plan-open" {href} title="{t}" aria-label="{t}"><svg viewBox="0 0 24 24" aria-hidden="true"><use href="#pi-{s["ic"]}"/></svg></a>'


def chip(attr, label, n):
    return f'<button type="button" class="plan-chip" {attr} aria-pressed="false">{icon("check", "plan-chip-ok")}<span>{label}</span><span class="Counter" data-plan-n>0/{n}</span></button>'


groups = ''
for d in domains:
    nl = len(d['lessons'])
    chips = ''.join(chip(f'data-plan-col="{s["k"]}"', s['short'], nl) for s in STEPS) + chip('data-plan-all', 'Everything', nl * n_steps)
    rows = ''.join(
        f'<tr data-plan-row="{l["code"]}"><td class="plan-task"><a href="#{l["code"]}/summary"><b>{esc(l["code"])}</b><span>{md(l["title"])}</span></a></td>' +
        ''.join(f'<td class="plan-step" data-label="{esc(s["short"])}"><div class="plan-cell"><label class="plan-cb"><input type="checkbox" data-plan="{l["code"]}:{s["k"]}" aria-label="{esc(l["code"] + " · " + s["th"])}"></label>{open_link(l["code"], s)}</div></td>' for s in STEPS) + '</tr>'
        for l in d['lessons'])
    groups += (f'<tbody data-plan-d="{d["n"]}" style="--c:{d["color"]}"><tr class="plan-dh"><th colspan="{cols}"><div class="plan-dh-in">'
               f'<button type="button" class="plan-dh-fold" data-plan-fold aria-expanded="true" title="Show or hide this domain\'s lessons">{icon("chevronDown", "plan-chev")}<span class="Label">Domain {d["n"]}</span>'
               f'<span class="plan-dt">{esc(d["name"])} <span class="plan-w">{d["weight"]}%</span></span><span class="Counter" data-plan-count>0/{nl * n_steps}</span></button>'
               f'<button type="button" class="plan-bulk-btn" data-plan-bulk aria-expanded="false" aria-controls="plan-bulk-{d["n"]}" title="Tick a step for every lesson in this domain at once">{icon("checks")}<span>Mark all</span></button></div></th></tr>'
               f'<tr class="plan-bulk" id="plan-bulk-{d["n"]}" hidden><td colspan="{cols}"><div class="plan-bulk-in"><p>Tick a step for every lesson in this domain. Tap a finished one (✓) to clear it.</p><div class="plan-chips">{chips}</div></div></td></tr>{rows}</tbody>')

close_btn = f'<button type="button" class="dialog-close" data-close aria-label="Close" title="Close">{icon("x")}</button>'
tabs = ''.join(f'<button type="button" data-pop-tab="{s["k"]}" aria-pressed="false">{icon(s["ic"])}<span>{s["tab"]}</span>' + (f' <span class="Counter" data-pop-n="{s["i"]}"></span>' if s['i'] is not None else '') + '</button>' for s in POP_TABS)
pop_dialog = f'''
<dialog class="dialog pop" id="pop" aria-labelledby="pop-title" data-pop>
  <div class="dialog-in">
    <div class="dialog-head">
      <div class="dialog-titles"><span class="Label" data-pop-label></span><h2 id="pop-title" data-pop-title></h2></div>
      {close_btn}
    </div>
    <div class="pop-bar"><div class="seg pop-tabs" role="group" aria-label="Study plan">{tabs}</div></div>
    <div class="dialog-body pop-body" data-pop-body></div>
    <div class="pop-foot"><button type="button" class="btn" data-pop-go="-1" title="Previous lesson">{icon("arrowLeft")}<span></span></button><label class="toggle pop-done"><input type="checkbox" data-pop-done> <span>Mark this step done</span></label><button type="button" class="btn" data-pop-go="1" title="Next lesson"><span></span>{icon("arrowRight")}</button></div>
  </div>
</dialog>'''
bm_filter = ''.join(f'<button type="button" data-bm-group="{k}" aria-pressed="{str(k == "all").lower()}">{v} <span class="Counter" data-bm-n="{k}">0</span></button>' for k, v in BM_GROUPS.items())
bm_dialog = f'''
<dialog class="dialog bms" id="bookmarks" aria-labelledby="bm-title" data-bms>
  <div class="dialog-in">
    <div class="dialog-head"><div class="dialog-titles"><h2 id="bm-title">{icon("bookmark", "bm-ic")}Bookmarks <span class="Counter" data-bm-total>0</span></h2></div>{close_btn}</div>
    <div class="bm-bar" data-bm-bar hidden>
      <label class="bm-search">{icon("search")}<input type="search" data-bm-q placeholder="Search bookmarks" aria-label="Search bookmarks" autocomplete="off" spellcheck="false"></label>
      <div class="seg bm-filter" role="group" aria-label="Bookmarks">{bm_filter}</div>
    </div>
    <div class="dialog-body bm-body"><div class="bm-list" data-bm-list></div><p class="bm-empty" data-bm-empty>Nothing saved yet. Tap the bookmark button on any decision, fact &amp; term, trap or checkpoint row in a lesson's pop-up, and it shows up here.</p><p class="bm-empty" data-bm-none hidden>No bookmarks match your search.</p>
      <div class="bm-foot"><button type="button" class="btn btn-sm" data-bm-clear hidden>{icon("x")}Clear all bookmarks</button></div></div>
  </div>
</dialog>'''
about_html = f'''
    <h3>Unofficial and independent</h3>
    <p>The {SITE["name"]} is an independent study aid. It is not affiliated with, endorsed by, sponsored by or approved by Anthropic, PBC or CertSafari. "Anthropic", "Claude" and "Claude Code" are names and trademarks of Anthropic, used here only to identify the exam this guide helps people prepare for.</p>
    <h3>What's here</h3>
    <p>The study plan lists the exam's eight domains and their 25 lessons. Each lesson has a summary with its objectives and key concept, decisions and facts &amp; terms to recall, and exam traps, plus the full lesson text and the checkpoint questions with answers and explanations. Every row can be bookmarked (kept in this browser).</p>
    <p>The content comes from CertSafari's <a href="{SRC}" target="_blank" rel="noopener">Claude Developer Foundations lessons</a>, which cite Anthropic's documentation. <em>Practice test</em> opens CertSafari's quiz in a new tab. It's an external site that this guide doesn't run or vouch for.</p>
    <h3>No real exam questions</h3>
    <p>Nothing on this site comes from the live exam. It contains no exam questions, answers or recalled items. Candidates are bound by the exam's confidentiality terms.</p>
    <h3>Arabic</h3>
    <p>The summary, key concept, objectives, decisions &amp; terms and traps have an Egyptian Arabic version: tap the <b>ع</b> button on a row (or on the summary) to switch it. The full lesson text and the checkpoint questions are English only.</p>
    <h3>AI-drafted notes</h3>
    <p>The summaries, decisions, terms and traps were drafted with AI assistance from the lesson text and may contain mistakes.</p>
    <h3>Accuracy</h3>
    <ul><li>Claude, the API, Claude Code, the Agent SDK and MCP change quickly. Check the official Anthropic documentation before relying on any detail.</li></ul>
    <h3>No guarantee</h3>
    <p>Using this guide does not guarantee a passing score. Treat it as a review aid alongside the official documentation and hands-on practice.</p>'''
about_dialog = f'''
<dialog class="dialog about" id="about" aria-labelledby="about-title" data-about>
  <div class="dialog-in">
    <div class="dialog-head"><div class="dialog-titles"><h2 id="about-title">About &amp; disclaimer</h2></div>{close_btn}</div>
    <div class="dialog-body prose">{about_html}
    </div>
  </div>
</dialog>'''

plan_data = {
    'tasks': tasks,
    'domains': {str(d['n']): {'label': f'Domain {d["n"]}', 'color': d['color']} for d in domains},
    'steps': {s['k']: s['hash'] for s in POP_TABS},
    'names': {s['k']: s['tab'] for s in POP_TABS},
    'text': TXT,
}
total = len(tasks) * n_steps
plan_json = json.dumps(plan_data, ensure_ascii=False).replace('<', '\u003c')
th_cells = ''.join(f'<th class="plan-step">{s["th"] if s["hash"] else f"""<a class="th-link" {external} title="Practice questions on CertSafari (opens in a new tab)">{s["th"]}{icon("external", "ext")}</a>"""}</th>' for s in STEPS)
progress = '{done} of {total} steps done · {pct}%'
body = f'''
<div class="container">
  <div class="pagehead"><div class="pagehead-t"><h1>Study plan</h1><span class="byline">content from <a href="{SRC}" target="_blank" rel="noopener" title="CertSafari's lessons (opens in a new tab)">{icon("external")}<span>CertSafari</span></a></span></div><p>{S["lead"]}</p><p class="exam-note">{S["exam_note"]}</p></div>
  <div class="plan" data-plan-page data-plan-tpl="{esc(progress)}" data-plan-confirm="Clear all your ticks in the plan?">
    <div class="plan-top">
      <div class="plan-prog"><div class="plan-bar"><span data-plan-bar></span></div><p data-plan-total aria-live="polite"></p></div>
      <div class="plan-acts"><a class="btn btn-sm btn-primary" data-plan-next title="Open the next step you haven't ticked" hidden><span>Continue</span><span class="plan-next-at" data-plan-next-at></span>{icon("arrowRight")}</a><button type="button" class="btn btn-sm" data-plan-reset>{icon("x")}Reset</button></div>
    </div>
    <div class="flash plan-congrats" role="status" data-plan-congrats hidden>{icon("party")}<div><p class="plan-congrats-t">All done!! Congrats</p><p>You've ticked all {total} steps in the plan. Good luck in the exam!</p></div></div>
    <div class="plan-opts"><label class="toggle" title="Hide the lessons whose steps are all ticked, and the domains that are finished"><input type="checkbox" data-plan-hide> Hide completed lessons</label><label class="toggle" title="In a lesson's pop-up, Next and Previous skip the lessons where you've already ticked that step"><input type="checkbox" data-plan-skip> Skip completed in Next / Previous</label></div>
    <div class="Box"><div class="tscroll"><table class="gh plan-table"><thead><tr><th>Lesson</th>{th_cells}</tr></thead>{groups}</table></div></div>
  </div>
</div>
{pop_dialog}
{bm_dialog}
<script type="application/json" id="plan-data">{plan_json}</script>
{sprite}'''

nav = f'<a class="head-link" href="#bookmarks">{icon("bookmark")}<span>Bookmarks</span><b class="bm-count" data-bm-count hidden></b></a>'
cta = f'<a class="head-link head-test" {external} title="Practice questions on CertSafari (opens in a new tab)">{icon("quiz")}<span>Practice test</span>{icon("external", "ext")}</a>'
page = f'''<!doctype html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(SITE["name"])}</title>
<meta name="description" content="{esc(S["description"])}">
<meta property="og:title" content="{esc(SITE["name"])}">
<meta property="og:description" content="{esc(S["description"])}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#f6f8fa" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#010409" media="(prefers-color-scheme: dark)">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/site.css?v={VER}">
<script>try{{var t=localStorage.getItem("cdvf-theme");if(t==="dark"||t==="light")document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="container">
    <span class="brand"><span class="brand-mark">{icon("network")}</span><span>CCDV-F <small>Field Guide</small></span></span>
    {nav}<a class="head-link" href="#about">{icon("info")}<span>About</span></a>{cta}
    <button class="theme-btn" type="button" data-theme-toggle aria-label="Switch between light and dark theme" title="Switch between light and dark theme">{icon("moon", "i-moon")}{icon("sun", "i-sun")}</button>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="container">
    <p><strong>{esc(SITE["name"])}</strong> · unofficial study notes for the {esc(SITE["exam"])} (CCDV-F) exam. Not affiliated with or endorsed by Anthropic; check the official documentation before relying on a detail. <a href="#about">About &amp; disclaimer</a></p>
  </div>
</footer>
{about_dialog}
<button type="button" class="totop" data-totop aria-label="Back to top" title="Back to top" hidden>{icon("arrowUp")}</button>
<script src="assets/site.js?v={VER}"></script>
</body>
</html>
'''
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf8').write(page)
open(os.path.join(ROOT, 'assets', 'favicon.svg'), 'w', encoding='utf8').write(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><circle cx="16" cy="16" r="15" fill="#1f2328"/><circle cx="16" cy="9.5" r="3" fill="#4493f8"/><circle cx="9.5" cy="21.5" r="3" fill="#3fb950"/><circle cx="22.5" cy="21.5" r="3" fill="#d29922"/><path d="M16 12.5v3.5l-4.6 3.8M16 16l4.6 3.8" stroke="#f0f6fc" stroke-width="1.6" fill="none" stroke-linecap="round"/></svg>')
print(f'index.html: {len(tasks)} lessons, {sum(t["n"][0] for t in tasks)} decision+term rows, {sum(t["n"][1] for t in tasks)} traps, {sum(t["n"][2] for t in tasks)} checkpoints')
