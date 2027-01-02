# Polaris attack test: every text on the board (and in the data repo's plan, schedule and finds) carries script code. It opens every
# button on every screen, at laptop and phone size: nothing may run, become an element, or turn into a link that isn't a web address.
# New kind of data on the board? Add it to BOARD below. No personal data.
# Needs: pip install playwright && playwright install chromium. Usage: python polaris-attack-test.py path/to/index.html
import asyncio, datetime, importlib.util, json, os, sys, time
sys.dont_write_bytecode = True
_s = importlib.util.spec_from_file_location('polaris_sync_test', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'polaris-sync-test.py'))
S = importlib.util.module_from_spec(_s); _s.loader.exec_module(S)
from playwright.async_api import async_playwright
D = lambda n: (datetime.date.today() + datetime.timedelta(days=n)).isoformat()
T, URL, N = D(0), 'javascript:window.__ran=["link"]', [0]

def X():   # a text that breaks out of quotes and tags wherever it isn't escaped
    N[0] += 1
    return "t%d\"'><img src=x onerror=\"window.__ran=(window.__ran||[]).concat(%d)\"><b data-attack=\"%d\">x</b>" % (N[0], N[0], N[0])
def web(): return 'https://x.org/' + X()
def file(ext='pdf'): return {'f': 'files/2026-12/a-b.' + ext, 'n': X() + '.' + ext, 's': 10, 't': X(), 'sha': X()}
NOTE = X() + ' word\n\n[link](' + URL + ') and [l2](https://x.org/"onclick="window.__ran=[2]) `' + X() + '` $' + X() + '$ [@k1]\n\n![' + X() + '](' + X().replace('(', '').replace(')', '') + ')\n\n```' + X().replace(' ', '') + '\n' + X() + \
    '\n```\n\n| a | b |\n|---|---|\n| ' + X() + ' | c |\n\n> ' + X()
def mark(k): return {'id': 'a' + k, 'kind': k, 'q': 'word', 'pre': '', 'suf': ''}
def page(i, **k):
    p = {'id': i, 'title': X(), 'kind': 'note', 'source': '', 'stage': 'lit', 'created': 1, 'updated': 9, 'blocks': [{'role': 'note', 'text': NOTE}, {'role': 'note', 'text': X(), 'at': 5}], 'parked': None, 'card': None, 'files': [file()],
         'ann': [mark('yellow'), mark('done'), dict(mark('comment'), c=[{'id': 'c1', 'text': X(), 'at': 1}], u=1)]}
    p.update(k); return p
PID = X()
LISTS_PY = 'way.py'   # a script the path runs
L1 = lambda: X().replace('[', '').replace(']', '')   # a link's words
WAY = '\n'.join(['# ' + X(), X(), '## ' + X() + ' | ' + X(), '1. ' + X() + ' [' + L1() + '](c1)', '   ? ' + X(), '   > ' + X(), '2. [ ] Play [' + L1() + '](n1)', '3. [ ] ' + X(), '4. [ ] Go [' + L1() + '](https://x.org/"onclick="window.__ran=[4])', '5. [ ] Go [' + L1() + '](' + URL + ')',
                 '6. [ ] Run [' + L1() + '](<' + LISTS_PY + '>)', '- ' + X() + ' [' + L1() + '](n1) [' + L1() + '](' + URL + ') [' + L1() + '](https://x.org/"onclick="window.__ran=[5]) [' + L1() + '](<' + LISTS_PY + '>)', '> ' + X() + ' ^1 ^3', 'Mine: ' + X(), '## ' + X(), '7. [x] ' + X(), '8. [ ] Play [' + L1() + '](way.html#' + X().replace(' ', '').replace('(', '').replace(')', '') + ')', 'Mine:'])
REF = dict({k: X() for k in ('title', 'venue', 'vol', 'num', 'pages', 'pub')}, key='k1', type='article', authors=[X()], year='2020', doi='10.1/' + X(), arxiv='', url=URL)
LISTS = {
    'lit.papers': [{'id': 'c1', 'title': X(), 'status': 'reading', 'f': {}, 'links': [{'u': URL, 'n': X()}, {'u': web(), 'n': ''}, file()], 'g': 'grp', 'take': X(), 'focus': X(), 'depth': 'deep', 'have': True, 'ref': REF}, {'id': 'c2', 'title': X(), 'status': 'carded', 'f': {}, 'links': [], 'take': X()}],
    'sims.list': [{'id': 's1', 'title': X(), 'status': 'ok', 'f': {}, 'links': [file('html'), file('py')], 'p': 'c1'}, {'id': 's2', 'title': X(), 'status': 'ok', 'f': {}, 'links': [dict(file('py'), n=LISTS_PY), dict(file('html'), n='way.html')]}], 'proposal.sections': [{'id': 'sec', 'title': X(), 'status': 'todo', 'f': {'notes': X()}}],
    'proposal.feedback': [{'id': 'f1', 'title': X(), 'status': 'open', 'f': {'notes': X()}}], 'results.runs': [{'id': 'r1', 'title': X(), 'status': 'solid', 'f': {'expected': X(), 'saw': X(), 'why': X()}}]}
BOARD = {
    'v': 2, 'rev': 5, 'title': X(), 'theme': 'star', 'note': X(), 'areas': [{'id': X(), 'name': X()[:30]}, {'id': 'application', 'name': 'Application'}, {'id': 'class', 'name': X()[:30]}], 'mission': {'title': X(), 'goals': [{'id': X(), 'title': X(), 'date': None}]},
    'compass': [{'id': X(), 'stage': s, 'title': X(), 'text': X() + '\nA <-> ' + X() + ' -> C', 'from': X()} for s in ('always', 'habits', 'choose', 'gap', 'build', 'share', 'feedback')], 'compassTests': [X()],
    'projects': [{'id': PID, 'name': X()[:80], 'color': 1, 'start': T, 'area': 'class', 'deadline': D(5), 'deadlineTz': X(), 'resume': X(), 'created': 1, 'links': [{'id': X(), 'url': web(), 'title': X(), 'notes': X()}, {'id': 'l2', 'url': URL, 'title': X()}],
                  'milestones': [{'id': X(), 'title': X(), 'date': T, 'status': 'doing', 'rule': X(), 'url': web(), 'pct': 50}, {'id': X(), 'title': X(), 'status': 'waiting', 'waitSince': D(-9), 'today': T}, {'id': 'm3', 'title': X(), 'status': 'done', 'done': True, 'doneOn': T, 'doneAt': 1}]},
                 {'id': 'app1', 'name': X()[:80], 'color': 2, 'start': T, 'area': 'application', 'deadline': D(3), 'created': 2, 'milestones': [{'id': X(), 'title': 'Opens ' + T + ': ' + X(), 'date': T}], 'links': []},
                 {'id': 'old', 'name': X()[:80], 'color': 2, 'start': D(-30), 'deadline': D(-1), 'area': 'class', 'created': 2, 'milestones': [], 'links': []}],
    'updates': [{'id': X(), 'projectId': 'app1', 'date': T, 'text': X(), 'created': 1}, {'id': 'u2', 'projectId': PID, 'date': T, 'text': X(), 'created': 1}],
    'tasks': [{'id': X(), 'title': X(), 'day': T, 'url': web(), 'created': 1, 'done': False}, {'id': 't2', 'title': X(), 'day': D(-5), 'created': 1, 'done': False, 'place': 'research'}, {'id': 't3', 'title': X(), 'day': T, 'created': 1, 'done': True, 'doneOn': T, 'doneAt': 1}],
    'tree': {'name': X(), 'url': web(), 'topics': [{'id': X(), 'name': X(), 'tag': X(), 'line': X(), 'test': X(), 'root': r, 'con': [X(), X()], 'res': [{'t': X(), 'w': X(), 'u': u}]} for r, u in ((False, URL), (False, web()), (True, ''))]},
    'later': [{'id': X(), 'title': X(), 'url': '', 'created': 1}], 'opps': [{'id': 'opp1', 'title': X(), 'date': D(2), 'kind': 'due', 'place': 'apply', 'note': X(), 'url': web(), 'watch': {'url': 'https://x.org/', 'look': X()}, 'pri': True}],
    'apply': {'docs': [{'id': X(), 'name': X(), 'url': web(), 'status': 'draft', 'refs': [{'id': X(), 'title': X(), 'u': web()}, dict(file(), id='r2', title=X())]}], 'todo': [{'id': X(), 'title': X()}], 'recs': [{'id': X(), 'name': X(), 'role': X(), 'note': X(), 'status': 'todo'}]},
    'thesis': {'v': 2, 'title': X(), 'question': X(), 'advisor': X(), 'resume': X(), 'stage': 'lit', 'canvas': {k: X() for k in ('forest', 'gap', 'leaf', 'method', 'scope', 'risks')}, 'lists': LISTS, 'groups': {'lit.papers': [{'id': 'grp', 'name': X()}]},
               'pages': [page('n1', updated=int(time.time() * 1000)), page('n2', kind='chat', source='claude', blocks=[{'role': 'you', 'text': NOTE}, {'role': 'ai', 'text': NOTE}]), page('n3', card='lit.papers|c1'), page('n4', space='apply', doc=None), page('n5', space='proj', pj=PID, pm=None),
                         page('n6', title='Group: ' + X()), page('n7', title='Group: ' + X()), page('n8', parked=T), page('n9', title='Path', blocks=[{'role': 'note', 'text': WAY}])],
               'marks': [{'id': 'm1', 'page': 'n1', 'text': X(), 'title': X(), 'created': 1, 'pri': True}, {'id': 'm2', 'page': None, 'text': X(), 'created': 1, 'parked': True}], 'topics': [{'id': 'tp1', 'title': X(), 'status': 'exploring', 'checks': [], 'notes': X(), 'umb': 'u1'}], 'umbrellas': [{'id': 'u1', 'name': X()}]}}
MAIL = {'schedule': [{'name': X(), 'link': URL, 'next': X(), 'opens': [{'date': D(4), 'what': X(), 'status': 'x'}], 'deadline': D(9)}], 'found': {'opp1': {'found': T, 'title': X(), 'url': URL}},
        'plan': {'title': X(), 'budget': URL, 'languages': [{'id': 'lg', 'name': X(), 'flag': X(), 'level': X()}], 'costs': [{'what': X(), 'php': 100}], 'reqs': [{'what': X(), 'note': X(), 'step': 'st1'}], 'tests': [{'name': X(), 'note': X(), 'php': 5}], 'care': {'rules': [X()], 'help': [{'name': X(), 'how': X(), 'url': URL}]},
                 'steps': [{'id': 'st1', 'date': D(10), 'title': X(), 'note': X(), 'kind': 'prep', 'group': 'gen', 'school': 's1', 'link': URL}, {'id': 'st2', 'date': D(3), 'title': X(), 'kind': 'due', 'note': X()}],
                 'schools': [{'id': 's1', 'name': X(), 'program': X(), 'advisers': [X()], 'lab': X(), 'due': D(40), 'submit': D(30), 'tests': {'gre': 'optional'}, 'needs': [X()], 'pays': X(), 'waiver': X(), 'gate': X(), 'link': URL, 'lang': 'lg'}]}}
LOOK = """() => { const o = []; if (window.__ran) o.push('code RAN'); document.querySelectorAll('[data-attack], img[src="x"]').forEach(e => { o.push('a text became an element in .' + (e.parentElement || {}).className); e.remove(); });
  document.querySelectorAll('a[href]').forEach(a => { if (!/^(https?:|#|blob:)/i.test(a.getAttribute('href'))) o.push('a link to ' + a.getAttribute('href').slice(0, 30)); });
  document.querySelectorAll('*').forEach(e => { for (const a of e.attributes) if (/^on/i.test(a.name)) o.push('a text became ' + a.name + ' on ' + e.tagName); }); window.__ran = undefined; return o; }"""
FIND = """k => { const key = b => (b.dataset.act || b.id) + '|' + (b.dataset.id || b.dataset.mid || b.dataset.tid || b.dataset.sec || b.dataset.k || b.dataset.pid || b.dataset.n || '').slice(0, 12);
  const all = [...document.querySelectorAll('main [data-act], #more-menu button, .tdx-b')].filter(b => b.offsetParent || b.id); if (!k) return all.map(key); const b = all.find(b => key(b) === k); if (b) b.click(); }"""
OPEN = "b => { const e = document.getElementById(b); return !!e && !e.hidden; }"
SKIP = {'th-del-page', 'th-card-del', 'pj-del', 'delete-now', 'delete-project', 'th-run', 'th-pfile-open', 'th-file-open', 'th-pic-open'}   # these would remove what the rest needs, or leave the page

async def attack(browser, w, bad):
    g, base = S.fake_github(BOARD); opened = 0
    async def route(r):
        for k in MAIL:
            if r.request.method == 'GET' and '/contents/mail/' + k in r.request.url: return await r.fulfill(headers=S.H, body=json.dumps(MAIL[k]))
        return await base(r)
    ctx = await browser.new_context(viewport={'width': w, 'height': 900 if w > 500 else 844}, is_mobile=w < 500, has_touch=w < 500)
    await ctx.route('**/*', route); await ctx.add_init_script(S.SEED); await ctx.add_init_script('window.open = function () { return null; }')
    p = await ctx.new_page(); p.on('pageerror', lambda e: bad.append('%d px, script error: %s' % (w, e)))
    async def look(where): bad.extend('%d px, %s: %s' % (w, where, x) for x in await p.evaluate(LOOK))
    async def over(where):   # what opens over the page: Go to, or add shows what it finds (by a letter, by code, by a whole text), Close the day what got done
        for box in ('go', 'calm'):
            if not await p.evaluate(OPEN, box): continue
            for q in ('t', 'onerror', BOARD['title'], URL) if box == 'go' else ('',):
                if q: await p.fill('#go-q', q); await p.wait_for_timeout(40)
                await look(where + ' ' + q[:9])
                if q[:2] in ('t', 'on', '') and 'onerror=' not in await p.evaluate("b => document.getElementById(b).textContent", box): bad.append('%d px: %s doesn’t show the test texts' % (w, where))
            await p.keyboard.press('Escape')
            if not await S.until(p, '!(%s)("%s")' % (OPEN, box)): bad.append('%d px: %s doesn’t close' % (w, where))
    await p.goto(S.SITE + '#todo'); await p.wait_for_timeout(2500)
    if await p.evaluate("document.body.innerText.indexOf('onerror=') < 0"): bad.append('%d px: the test texts are not on the screen' % w)
    for tab in ('#todo', '#timeline', '#library', '#compass', '#research', '#apply', '#tree'):
        await p.evaluate('h => { location.hash = h; }', tab); await p.wait_for_timeout(300); await look(tab); seen = set() if tab == '#todo' else {'mm-close|', 'td-close|'}   # Close the day looks the same from every tab, and fades out slowly
        for _ in range(140):
            k = next((k for k in await p.evaluate(FIND) if k not in seen and k.split('|')[0] not in SKIP), None)
            if not k: break
            seen.add(k); opened += 1; await p.evaluate(FIND, k); await p.wait_for_timeout(35); await look(tab + ' ' + k); await over(k)
            if await p.evaluate("!document.getElementById('modal').hidden"): await p.evaluate("document.querySelector('#modal [data-close]').click()"); await p.wait_for_timeout(25)
            if await p.evaluate('location.hash') != tab and k.split('|')[0] not in ('td-hub', 'project', 'hub-close'): await p.evaluate('h => { location.hash = h; }', tab); await p.wait_for_timeout(80)
        if tab == '#research':   # the walk above opens the path early and goes on to other pages: now what the path itself holds
            for _ in range(60):
                await p.keyboard.press('Escape'); await p.evaluate(FIND, 'th-open|th:path'); await p.wait_for_timeout(35)
                await p.evaluate("""() => { for (let i = 0, b; i < 9 && (b = document.querySelector('.rt-part-h[aria-expanded="false"]')); i++) b.click(); }""")
                k = next((k for k in await p.evaluate(FIND) if k not in seen and k.startswith('rt-')), None)
                if not k: break
                seen.add(k); opened += 1; await p.evaluate(FIND, k); await p.wait_for_timeout(60); await look(tab + ' ' + k)
            if len([k for k in seen if k.startswith('rt-')]) < 14: bad.append('%d px: the path was not walked: %s' % (w, sorted(seen)))
    if opened < 120: bad.append('%d px: only %d things opened' % (w, opened))
    await ctx.close(); return opened

async def main():
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(); bad = []
        n = await S.together([lambda w=w: attack(browser, w, bad) for w in (1366, 390)]); await browser.close()
    print('PASS (%d things opened)' % sum(n) if not bad else 'FAIL\n' + '\n'.join(sorted(set(bad))[:40]))
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    asyncio.run(main())
