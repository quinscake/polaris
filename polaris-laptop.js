#!/usr/bin/env node
// Polaris on the laptop. The board and its files live in a folder here (the polaris-data clone next to this one), so any program, and Claude, can work
// on them directly. GitHub keeps its copy, so the phone and the iPad work without the laptop.
//   node polaris-laptop.js              run it
//   node polaris-laptop.js --open       open Polaris, starting this first if it isn't running        --add    open the small "add" window
//   node polaris-laptop.js --check      after changing data.json by hand: did Polaris keep all of it, and has GitHub got it?
//   node polaris-laptop.js --install    Windows: the Start menu, two shortcut keys, and running from sign-in on        --uninstall    take those out
//   node polaris-laptop.js --stop       stop it
// Options: --data FOLDER (when the data clone isn't next to this one), --port N. Its test: python3 polaris-laptop-test.py
//
// The page asks this script what it asks GitHub elsewhere: the same few requests, answered from the folder. So the code that keeps devices in step
// (merge3 and the rest in index.html) is one and the same everywhere. A save is in data.json at once and on GitHub, as a commit, a few seconds later.
// - data.json changed by hand: the page shows it within 2 seconds. Two changed it at the same time: merged item by item, so both stay.
// - A hand edit that isn't a readable board, garbles every accent or loses a third of the board is set aside, and the last good board put back.
//
// Who gets in: nobody from outside. It listens on this computer only (127.0.0.1 and ::1). A page gets nothing without a pass, a cookie that only --open
// hands out, for a code that works once; other websites are turned away by the address they ask for, where they come from and that cookie. Files open
// in the laptop's programs only when they are documents, pictures, sound or film. New code from GitHub waits until the owner takes it.
'use strict';
const fs = require('fs'), os = require('os'), path = require('path'), cp = require('child_process'), http = require('http'), zlib = require('zlib'), crypto = require('crypto');
const { GIT, who, loadApp, mergeBoards, lost, pretty, driver } = require('./polaris-save.js');
const argv = process.argv.slice(2), has = (n) => argv.includes(n), opt = (n, d) => (has(n) ? argv[argv.indexOf(n) + 1] : d), WIN = process.platform === 'win32';
// 7652 is POLA on a phone's keys. Browsers send every *.localhost name to this computer; a name of its own keeps the cookie from other programs' pages on localhost.
const PORT = +opt('--port', 7652), HERE = 'polaris.localhost:' + PORT, SITE = 'http://' + HERE;
const DATA = path.resolve(opt('--data', path.join(__dirname, '..', 'polaris-data'))), FILE = path.join(DATA, 'data.json'), OWN = path.join(DATA, '.git', 'polaris');
const APP = path.join(__dirname, 'index.html'), GOOD = path.join(OWN, 'app.html'), SYS = path.join(process.env.SystemRoot || 'C:\\Windows', 'System32');
const OPEN = WIN ? 'Open Polaris from the Start menu, or press Ctrl+Alt+P.' : 'Open Polaris with: node polaris-laptop.js --open';
const wait = (ms) => new Promise((ok) => setTimeout(ok, ms)), copy = (x) => JSON.parse(JSON.stringify(x));
const sha1 = (b) => crypto.createHash('sha1').update('blob ' + b.length + '\0').update(b).digest('hex');   // the name git gives this content
const stamp = (f) => { try { const s = fs.statSync(f, { bigint: true }); return s.mtimeNs + ' ' + s.size + ' ' + s.ino; } catch (e) { return ''; } };
const when = (f) => { try { return Math.round(fs.statSync(f).mtimeMs); } catch (e) { return 0; } }, age = (f) => Date.now() - when(f);   // no such file: very old
const readOr = (f, d) => { try { return fs.readFileSync(f, 'utf8'); } catch (e) { return d; } };
const fail = (status, message, kind) => Object.assign(new Error(message), { status, kind });
function log(s) {
  const f = path.join(OWN, 'log.txt');
  try { if (fs.existsSync(f) && fs.statSync(f).size > 2e5) fs.renameSync(f, f + '.old'); fs.appendFileSync(f, new Date().toISOString() + ' ' + s + '\n'); } catch (e) {}
  if (process.stdout.isTTY) console.log(s);
}

/* ================= git ================= */
// No window and no question on the screen, unless the owner is at the keyboard (ask): then git may open its sign-in window.
let set = [];
function git(where, args, o) {
  const env = Object.assign({}, process.env, { LC_ALL: 'C' }, o && o.ask ? {} : { GIT_TERMINAL_PROMPT: '0', GIT_ASKPASS: '', GCM_INTERACTIVE: 'never' });
  return new Promise((done) => {
    const p = cp.spawn(GIT, set.concat(args), { cwd: where, env, windowsHide: true }), out = [], err = [];
    p.stdout.on('data', (d) => out.push(d)); p.stderr.on('data', (d) => err.push(d)); p.stdin.on('error', () => {});
    p.on('error', (e) => done({ status: -1, out: Buffer.alloc(0), text: '', err: 'git can’t be started: ' + e.message }));
    p.on('close', (c) => { const b = Buffer.concat(out); done({ status: c, out: b, text: b.length < 1e6 ? b.toString().trim() : '', err: Buffer.concat(err).toString().trim().replace(/\/\/[^/@\s]*@/g, '//') }); });
    p.stdin.end(o && o.input ? o.input : '');
  });
}
const names = (r) => r.out.toString().split('\0').filter(Boolean);
const count = async (where, range) => +(await git(where, ['rev-list', '--count', range])).text;
// What a failed git command means. null: someone else saved first, which the next round sorts out.
function trouble(err) {
  if (/\[rejected\]|non-fast-forward|fetch first|cannot lock ref|failed to update ref/i.test(err)) return null;
  if (/index\.lock|Your local changes/i.test(err)) return fail(0, 'Another program is busy in the folder.', 'busy');
  if (/Authentication failed|could not read (Username|Password)|terminal prompts disabled|Invalid username or|Permission to .* denied|returned error: 40[13]|Repository not found|User cancelled|interactivity/i.test(err)) return fail(0, 'GitHub wants you to sign in again on this laptop.', 'signin');
  if (/resolve host|unable to access|Failed to connect|timed out|Connection|unreachable|Recv failure|low speed|early EOF|hung up|Could not read from remote|SSL|schannel/i.test(err)) return fail(0, 'No connection to GitHub.', 'offline');
  return fail(0, err.replace(/\s+/g, ' ').slice(0, 400) || 'git stopped without saying why.', 'problem');
}
const must = (r) => { if (r.status) throw trouble(r.err || r.text) || fail(0, 'Another program is busy in the folder.', 'busy'); return r; };

/* ================= the app ================= */
// The page as it is in this folder, so an edit to index.html shows at the next look. One that doesn't parse (half done) isn't served: the last good one is.
let page = { stamp: '' }, P = null, KEY = '', PASS = '', REPO = '';
function thePage() {
  const st = stamp(APP);
  if (st === page.stamp) return page;
  const take = (h, why) => {
    new Function(/<script id="app-script">([\s\S]*?)<\/script>/.exec(h)[1]);   // reads it, runs nothing
    const sha = sha1(Buffer.from(h)).slice(0, 12), me = JSON.stringify({ app: sha, repo: REPO, folder: DATA }).replace(/&/g, '&amp;').replace(/"/g, '&quot;');
    page = { stamp: st, sha, why, raw: h, html: h.replace('<meta charset="utf-8">', (m) => m + '<meta name="polaris-laptop" content="' + me + '">') }; P = null;
    if (!why) fs.writeFileSync(GOOD, h);   // for the merge git starts by itself, and for starting while index.html is broken
  };
  try { take(fs.readFileSync(APP, 'utf8'), ''); }
  catch (e) {
    const why = 'index.html has a mistake, so the version before it is shown: ' + e.message; log(why);
    if (page.html) { page.stamp = st; page.why = why; } else try { take(readOr(GOOD, ''), why); } catch (er) { throw fail(1, 'index.html has a mistake: ' + e.message); }
  }
  return page;
}
const app = () => { thePage(); return P || (P = loadApp(page.raw)); };

/* ================= the board ================= */
let board = null;          // { buf, sha, rev, v, stamp, hand }: the last good board, the same as data.json on the disk; hand: it came from an edit there
const seen = new Map();    // the last 300 before it, by sha: their number, and until when they were the board
let last = Promise.resolve(), odd = {}, edit = null;
const line = (fn) => { const p = last.then(fn); last = p.catch(() => {}); return p; };   // one at a time, so nothing else touches data.json in between
// From now on this is the board. Git keeps each one, as it keeps any file, for two weeks at least: a page or an edit that started from it can be joined
// with what came after, hours later and after a restart too.
async function store(buf, sha) {
  const f = path.join(DATA, '.git', 'objects', sha.slice(0, 2), sha.slice(2)); if (fs.existsSync(f)) return;
  fs.mkdirSync(path.dirname(f), { recursive: true }); await write(f, zlib.deflateSync(Buffer.concat([Buffer.from('blob ' + buf.length + '\0'), buf]), { level: 1 }));
}
// Versions somebody may have read and be writing on. In a file too, the board last: an edit, and Polaris itself, go on from there after a restart.
const SEEN = path.join(OWN, 'versions.txt');
function note(sha, rev, until, raw) { seen.delete(sha); seen.set(sha, { rev, until: until || Date.now(), raw }); if (seen.size > 300) seen.delete(seen.keys().next().value); }
const mark = (sha, rev) => fs.appendFileSync(SEEN, sha + ' ' + (rev || 0) + ' ' + Date.now() + '\n');
async function now(buf, b, st, hand) {
  const sha = sha1(buf); await store(buf, sha); if (!board || board.sha !== sha) mark(sha, b.rev);
  if (board && board.sha !== sha) note(board.sha, board.rev);
  board = { buf, sha, rev: b.rev || 0, v: b.v || 0, stamp: st, hand };
}
const blob = async (sha) => { if (sha === board.sha) return board.buf; const r = await git(DATA, ['cat-file', 'blob', sha]); return r.status ? null : r.out; };
// Whole or not at all: a new file next to the old one, then one swap, and only if the file is still the one we looked at (its stamp `st`; if not: '').
// Windows: a virus scanner or another program can hold a file for a moment, so it tries for a while. Gives the stamp of what it wrote.
async function write(file, buf, st) {
  const tmp = path.join(OWN, 'tmp-' + crypto.randomBytes(4).toString('hex')), fd = fs.openSync(tmp, 'w');
  try {
    try { fs.writeFileSync(fd, buf); fs.fsyncSync(fd); } finally { fs.closeSync(fd); }
    const mine = stamp(tmp);
    for (let i = 0; ; i++) {
      if (st !== undefined && stamp(file) !== st) return '';
      try { fs.renameSync(tmp, file); return mine; } catch (e) { if (i > 8 || !/^(EPERM|EBUSY|EACCES)$/.test(e.code)) throw e; await wait(15 << i); }
    }
  } finally { fs.rmSync(tmp, { force: true }); }
}
function keep(buf, why) {   // the last 30 boards that were set aside
  const dir = path.join(OWN, 'set-aside'), f = path.join(dir, new Date().toISOString().replace(/[:.]/g, '-') + '-' + why + '.json'); fs.mkdirSync(dir, { recursive: true }); fs.writeFileSync(f, buf);
  fs.readdirSync(dir).sort().slice(0, -30).forEach((x) => fs.rmSync(path.join(dir, x), { force: true }));
  return f;
}
// Is polaris-save.js at work in the folder (its process number is in the file), or a merge or rebase by hand halfway?
const HOLD = path.join(OWN, 'hold'), alive = (pid) => { try { return process.kill(pid, 0); } catch (e) { return e.code === 'EPERM'; } };
const saver = () => age(HOLD) < 600000 && alive(+readOr(HOLD, 0)), held = () => saver() || ['rebase-merge', 'rebase-apply', 'MERGE_HEAD'].some((f) => fs.existsSync(path.join(DATA, '.git', f)));
// What a program wrote, as Polaris writes it: UTF-8 without a mark at the front, one kind of line end. (Windows' own tools like UTF-16.)
function unpack(raw) {
  if (!raw || !raw.length) return { why: 'data.json was ' + (raw ? 'empty' : 'gone') + '.' };
  try {
    const t = (raw[0] === 0xff && raw[1] === 0xfe ? raw.subarray(2).toString('utf16le') : new TextDecoder('utf-8', { fatal: true }).decode(raw)).replace(/\r\n/g, '\n');
    const b = JSON.parse(t); return b && typeof b === 'object' && !Array.isArray(b) ? { buf: Buffer.from(t), b } : { why: 'data.json isn’t a Polaris board.' };
  } catch (e) { return { why: /encoded data/.test(e.message) ? 'data.json wasn’t saved as UTF-8.' : 'data.json isn’t valid JSON: ' + e.message }; }
}
// A script that read the file in Windows' old alphabet turned every ’, é and θ into a few wrong letters.
function garbled(was, is) {
  const odds = [...new Set(was.match(/[^\x00-\x7f]+/g) || [])].slice(0, 200), old = new TextDecoder('windows-1252');
  const bad = odds.filter((s) => !is.includes(s) && is.includes(old.decode(Buffer.from(s)))).length;
  return bad > odds.length / 2;
}
// As Polaris would have it; but a board from a newer Polaris may hold parts this one doesn't know, so that one stays as it is.
const tidy = (b, A = app()) => (b.v > A.v ? b : A.normalize(copy(b)));
const joined = (base, mine, main, n, A = app()) => tidy(mergeBoards(tidy(base, A), tidy(mine, A), tidy(main, A), A, n), A);
// Would Polaris take this board in place of that one? gone: what it would not keep as written.
function judge(b, was) {
  const size = (x) => JSON.stringify(x).length, clean = tidy(b);
  if (!clean) return { why: 'data.json isn’t a Polaris board.' };
  if (garbled(pretty(was), pretty(b))) return { sure: true, why: 'Every accent and symbol on the board came out garbled: the script read data.json in Windows’ old alphabet. Read and write it as UTF-8 (in Python: encoding="utf-8").' };
  if (size(b) < 0.7 * size(was)) return { sure: true, why: 'The edit would lose ' + Math.round(100 - 100 * size(b) / size(was)) + '% of the board. If that is meant, remove those things in Polaris itself.' };
  const known = new Set(lost(was, copy(tidy(was)), '', []));
  return { gone: lost(b, copy(clean), '', []).filter((x) => !known.has(x)) };
}
// Which version was this edit made from? The one it differs least from: every change since then counts against a newer one, every change before it against
// an older one. (Its number helps little: some raise it, some don't, and two edits can stand on each other. But nobody lowers it.)
async function basis(b) {
  const tally = (t) => { const m = new Map(); for (const l of t.split('\n')) m.set(l, (m.get(l) || 0) + 1); return m; };
  const far = (m, n) => { let d = 0; for (const [l, c] of m) d += Math.abs(c - (n.get(l) || 0)); for (const [l, c] of n) if (!m.has(l)) d += c; return d; };
  const m = tally(pretty(b).replace(/^  "rev": .*$/m, '')), all = [[board.sha, board]].concat([...seen].reverse()); let best = null, d = Infinity, worse = 0, last = '';
  for (const [sha, v] of all) {
    if (v.rev > b.rev) continue;
    const x = await blob(sha), y = x ? far(m, tally(pretty(JSON.parse(x)).replace(/^  "rev": .*$/m, ''))) : Infinity;
    if (y < d) { d = y; best = x; worse = 0; last = sha; } else if (++worse > 20) break;
  }
  return all.length > 300 && last === all[all.length - 1][0] ? null : best;   // from before the oldest one still known: there's no telling
}
// Has someone written data.json? true: the file and `board` are one and the same again. Call it on the line.
async function look() {
  if (held()) return false;
  const st = stamp(FILE); if (st && st === board.stamp) return true;
  let raw = null; try { raw = fs.readFileSync(FILE); } catch (e) {}
  const t = unpack(raw), s = t.buf && sha1(t.buf), old = seen.get(s);
  const settle = async (buf, b, hand) => { const x = raw && buf.equals(raw) ? st : await write(FILE, buf, st); if (x) await now(buf, b, x, hand); return !!x; };
  if (s === board.sha) return settle(t.buf, t.b, board.hand);
  if (old && (!board.hand || old.raw) && Date.now() - old.until < 60000) return settle(board.buf, board, board.hand);   // a page replaced this one only just now: a slow program wrote back what it had read, with nothing of its own
  const whole = !!s && (!!old || (!(await git(DATA, ['cat-file', '-e', s])).status && !!(await git(DATA, ['log', '-1', '--format=%h', '--find-object=' + s, 'HEAD', 'origin/main', '--', 'data.json'])).text));   // word for word an older board: someone went back to it on purpose, or pulled by hand
  const from = whole ? board.buf : t.b && await basis(t.b), same = from === board.buf;
  const j = t.why ? t : whole ? { gone: [] } : from ? judge(t.b, JSON.parse(from)) : { sure: true, why: 'The edit was made on a board from too long ago. Read data.json again and make the change there.' };
  if (j.why) {
    if (!j.sure) { if (odd.st !== st) odd = { st, at: Date.now() }; if (Date.now() - odd.at < 3000) return false; }   // perhaps it is still being written
    const kept = raw && raw.length ? keep(raw, 'refused') : ''; if (!(await settle(board.buf, board))) return false;
    edit = { at: Date.now(), why: j.why, kept }; log('set aside: ' + j.why); return true;
  }
  const n = { n: 0 }; if (whole) keep(board.buf, 'replaced');
  const b = same ? t.b : joined(JSON.parse(from), t.b, JSON.parse(board.buf), n);
  const w = Buffer.from(pretty(t.b)), ws = sha1(w); if (!whole) await store(w, ws);
  if (!(await settle(whole ? t.buf : Buffer.from(pretty(b)), b, true))) return false;   // one way to write it down, so the history shows only what changed
  if (!whole && ws !== board.sha) { mark(ws, t.b.rev); mark(board.sha, board.rev); note(ws, t.b.rev || 0, 0, true); }   // the next edit may be made on this one: somebody can have read it before what came out of it was in the file
  edit = { at: Date.now(), gone: j.gone.slice(0, 40), how: whole ? 'whole' : same ? 'taken' : 'merged' }; if (n.n) fs.writeFileSync(CLASH, '');
  log('data.json was edited by hand: ' + edit.how + (j.gone.length ? ', not kept: ' + j.gone.slice(0, 5).join('; ') : '')); changed(); return true;
}
async function settled() { for (const t0 = Date.now(); !(await look()); await wait(150)) if (Date.now() - t0 > 8000) return false; return true; }
// The page's save. sha: the version it was made from.
async function savePage(j) {
  if (!(await settled())) throw fail(409, 'Something else is working in the Polaris folder (a save that stopped halfway?). Polaris tries again by itself.');
  if (j.sha !== board.sha) throw fail(409, 'The board changed in the folder since this page read it.');
  const buf = Buffer.from(String(j.content), 'base64'); let b; try { b = JSON.parse(buf); } catch (e) {} if (!b || typeof b !== 'object') throw fail(400, 'That isn’t a board.');
  const st = await write(FILE, buf, board.stamp); if (!st) throw fail(409, 'The board changed in the folder just now.');
  await now(buf, b, st); changed();
}

/* ================= GitHub ================= */
const S = { state: 'saving', why: '', at: 0 };   // how GitHub's copy is doing: ok, saving, offline, signin, problem
let syncing = null, again = false, first = 0, timer = 0, tried = 0, pageAt = 0, busy = 0, big = [], gone = [];
const removed = new Set(), CLASH = path.join(OWN, 'clash');   // files the page deleted, so their going is no surprise; written when both sides had changed the same value
// Something new in the folder: it goes up 4 seconds after the last change, 25 after the first at most.
function changed() {
  const t = Date.now(); first = first || t; if (S.state === 'ok') S.state = 'saving';
  clearTimeout(timer); timer = setTimeout(() => { first = 0; sync(); }, Math.max(0, Math.min(4000, first + 25000 - t)));
}
const JUNK = /(^|\/)(~\$|\.|Thumbs\.db$|desktop\.ini$)|\.(tmp|temp|part|partial|crdownload|download|lock|swp)$|~$/i;
const add = (list) => git(DATA, ['--literal-pathspecs', 'add', '-A', '--ignore-errors', '--pathspec-from-file=-', '--pathspec-file-nul'], { input: list.join('\0') });
// The board as it was last checked, every file that changed, and new files in files/, sims/ and mail/. (A new file anywhere else is somebody's scratch paper.)
async function commit() {
  const list = async (...a) => names(must(await git(DATA, ['ls-files', '-z'].concat(a)))).filter((f) => f !== 'data.json' && !f.startsWith('.github/'));
  must(await git(DATA, ['update-index', '--add', '--cacheinfo', '100644,' + board.sha + ',data.json']));
  gone = (await list('-d')).filter((f) => !removed.has(f)); if (gone.length < 10) gone = [];   // ten files gone at once is an accident until someone says it isn't
  const all = (await list('-m')).filter((f) => !gone.includes(f)).concat((await list('-o', '--exclude-standard', '--', 'files', 'sims', 'mail')).filter((f) => !JUNK.test(f)));
  big = all.filter((f) => { try { return fs.statSync(path.join(DATA, f)).size > 95e6; } catch (e) { return false; } });   // GitHub refuses 100 MB, and with it everything else in the same push
  const go = all.filter((f) => !big.includes(f)); if (go.length) await add(go);   // a file another program holds goes along next time
  if ((await git(DATA, ['diff', '--cached', '--quiet'])).status) must(await git(DATA, ['commit', '-q', '-m', 'Polaris: saved on the laptop']));
  removed.clear();
}
// Take the board git has as the last good one. What is in the file then counts as an edit to it, so nothing written meanwhile is lost.
async function adopt() { const h = must(await git(DATA, ['show', 'HEAD:data.json'])); await now(h.out, JSON.parse(h.out), ''); }
// GitHub's commits go into the folder, on the line, so no save lands in the middle. Where both changed the same value the laptop's stays, as in the app;
// the other one is in the history.
async function join() {
  if (!(await settled())) throw fail(0, 'Something else is working in the folder.', 'busy');
  await commit();
  const r = await git(DATA, ['merge', '-q', '--no-edit', '-X', 'ours', '-m', 'Polaris: joined with GitHub', 'origin/main']);
  if (r.status) {
    const left = names(await git(DATA, ['diff', '--name-only', '--diff-filter=U', '-z']));   // removed on one side, changed on the other: the one that's still there stays
    if (left.length && !left.includes('data.json')) await add(left);
    if (!left.length || left.includes('data.json') || (await git(DATA, ['commit', '-q', '--no-edit'])).status) { await git(DATA, ['merge', '--abort']); must(r); }
  }
  await adopt(); await look();
}
function sync(ask) {
  if (syncing) { again = true; return syncing; }
  tried = Date.now();
  return (syncing = (async () => {
    try {
      const lock = path.join(DATA, '.git', 'index.lock'); if (age(lock) > 600000) fs.rmSync(lock, { force: true });   // left by a crash
      if (held()) throw fail(0, 'Something else is working in the folder.', 'busy');
      if (readOr(path.join(DATA, '.git', 'HEAD'), '').trim() !== 'ref: refs/heads/main') throw fail(0, 'The data folder is on another branch than main, so nothing goes to GitHub.', 'problem');
      await commit();
      for (let i = 0; ; i++) {
        if (await count(DATA, 'origin/main..HEAD')) {
          const p = await git(DATA, ['push', '-q', 'origin', 'HEAD:main'], { ask }), e = p.status && trouble(p.err); if (e) throw e;
          if (!p.status) break;
          if (i > 11) throw fail(0, 'Others kept saving first. Polaris tries again in a minute.', 'busy');
          if (i) await wait(Math.random() * Math.min(15000, 500 << i));   // others are saving too: a random wait, longer each time
        } else if (i) break;
        must(await git(DATA, ['fetch', '-q', 'origin', '+main:refs/remotes/origin/main'], { ask }));
        if (await count(DATA, 'HEAD..origin/main')) await line(join);
      }
      busy = 0; S.at = Date.now(); S.state = gone.length ? 'problem' : 'ok';
      S.why = gone.length ? gone.length + ' files have vanished from the folder, so GitHub keeps them for now. Put them back; if you meant it, run in the folder: node ../polaris/polaris-save.js "Polaris: removed files"'
        : big.length ? big[0] + ' is over GitHub’s 100 MB, so it stays on this laptop only.' : '';
    } catch (e) {
      if (S.why !== e.message && e.kind !== 'busy') log('GitHub: ' + (e.kind ? e.message : e.stack));
      busy = e.kind === 'busy' ? busy || Date.now() : 0; if (busy) setTimeout(changed, 5000);
      if (busy && Date.now() - busy < 180000) S.state = 'saving'; else { S.state = busy ? 'problem' : e.kind || 'problem'; S.why = e.message; }
    }
  })().finally(() => { syncing = null; if (again) { again = false; changed(); } }));
}
// A newer Polaris on GitHub is only looked at here. It comes in when the owner says so: code that came from outside never starts on this laptop by itself.
let news = { n: 0, what: [] }, hourly = 0;
async function peek() {
  if (!fs.existsSync(path.join(__dirname, '.git'))) return;
  const what = (await git(__dirname, ['log', '--format=%s', 'HEAD..origin/main'])).text.split('\n').filter(Boolean); news = { n: what.length, what: what.slice(0, 5).map((x) => x.slice(0, 140)) };
}
const fetchApp = () => git(__dirname, ['fetch', '-q', 'origin', '+main:refs/remotes/origin/main']).then(peek);
async function update() {
  const g = (...a) => git(__dirname, a), self = () => [__filename, path.join(__dirname, 'polaris-save.js')].map(stamp).join(), mine = self();
  await fetchApp(); if (!news.n) return;
  if ((await g('rev-parse', '--abbrev-ref', 'HEAD')).text !== 'main' || (await g('status', '--porcelain', '--untracked-files=no')).text || (await count(__dirname, 'origin/main..HEAD'))) throw fail(409, 'The app folder has work in it that isn’t on GitHub yet. Save that first, then get the new version.');
  const r = await g('merge', '-q', '--ff-only', 'origin/main'); if (r.status) throw fail(409, 'The new version couldn’t come in: ' + r.err.slice(0, 300));
  log('the owner took ' + news.n + ' new version(s) of Polaris'); await peek(); if (mine !== self()) leave('--next');   // --next: it waits for this one to leave
}
let ready = false;
function leave(next) {   // the answer goes out first; then nothing new comes in, what is being written is finished, and out
  setTimeout(async () => { ready = false; if (syncing) await Promise.race([syncing, wait(5000)]); await line(() => {}); log(next ? 'a new version takes over' : 'stopped'); if (next) spawnSelf(next); process.exit(); }, 80);
}

/* ================= the server ================= */
// Only these folders, and no name that means something else to Windows (a:b, con, a dot or space at the end) or to git.
function place(p) {
  const parts = String(p).split('/'), no = fail(404, 'That file isn’t in the folder anymore.');
  if (!/^(files|sims|mail)$/.test(parts[0]) || parts.length < 2 || parts.some((s) => !s || /^\.|[\\:*?"<>|\x00-\x1f]|[. ]$|^(con|prn|aux|nul|com\d|lpt\d)(\.|$)/i.test(s))) throw no;
  const f = path.join(DATA, ...parts); let up = f; while (!fs.existsSync(up)) up = path.dirname(up);
  if (path.relative(fs.realpathSync(DATA), fs.realpathSync(up)).startsWith('..')) throw no;   // a link that leads out of the folder
  return f;
}
const OPENS = /\.(pdf|png|jpe?g|gif|webp|avif|bmp|tiff?|heic|docx|pptx|xlsx|txt|md|csv|tsv|tex|bib|mp[34]|mov|m4a|wav)$/i;   // never a program, a script, a web page or a document that can carry one
// Open a file or folder in the laptop's own program. For Windows' shell the path is in quotes, and place() lets no quote through.
function openHere(f) {
  const env = Object.assign({}, process.env, { POLARIS_OPEN: f }), o = { env, windowsHide: true, windowsVerbatimArguments: true, stdio: 'ignore', detached: !WIN };
  const p = WIN ? cp.spawn(path.join(SYS, 'cmd.exe'), ['/d', '/s', '/c', 'start "" "%POLARIS_OPEN%"'], o) : cp.spawn(process.platform === 'darwin' ? 'open' : 'xdg-open', [f], o);
  p.on('error', (e) => log('can’t open ' + f + ': ' + e.message)); p.unref();
}
const info = () => ({ state: S.state, why: S.why || page.why, at: S.at, app: thePage().sha, v: board.v, news, clash: when(CLASH), folder: DATA, repo: REPO, edit });
const body = (req) => new Promise((ok, no) => {
  const a = []; let n = 0;
  req.on('data', (d) => { n += d.length; if (n < 64e6) a.push(d); else { a.length = 0; no(fail(413, 'That file is too big.')); } }); req.on('error', no);
  req.on('end', () => { try { ok(a.length ? JSON.parse(Buffer.concat(a)) : {}); } catch (e) { no(fail(400, 'That request can’t be read.')); } });
});
const codes = new Map();   // a code for --open: works once, for a minute
async function api(req, u, cli) {
  let p; try { p = decodeURIComponent(u.pathname).slice(5); } catch (e) { throw fail(400, 'Bad address.'); }
  const get = req.method === 'GET', what = /^laptop(?:\/(\w+))?$/.exec(p), m = /^repos\/[\w.-]+\/[\w.-]+(?:\/(contents|git\/blobs)(?:\/(.*))?)?$/.exec(p), no = fail(404, 'There’s nothing here.');
  if (what) {
    if (get && !what[1]) { if (u.searchParams.has('look')) await line(settled); return info(); }
    if (req.method !== 'POST') throw fail(405, 'Not that way.');
    const j = await body(req);
    if (what[1] === 'open') { if (!OPENS.test(j.path)) throw fail(415, 'That kind of file opens in Polaris.'); const f = place(j.path); if (!fs.existsSync(f)) throw fail(404, 'That file isn’t in the folder anymore.'); openHere(f); return {}; }
    if (what[1] === 'folder') { openHere(DATA); return {}; }
    if (what[1] === 'sync') { if (syncing) await syncing; await sync(!!j.ask); return info(); }
    if (what[1] === 'update') { await update(); return info(); }
    if (what[1] === 'stop' && cli) { leave(); return {}; }
    if (what[1] === 'code' && cli) { const c = crypto.randomBytes(24).toString('hex'); codes.set(c, Date.now() + 60000); return { code: c }; }
    throw no;
  }
  if (!m) throw no;
  if (!m[1]) return { full_name: REPO };
  if (m[1] === 'git/blobs') {
    if (!get || !/^[0-9a-f]{40}$/.test(m[2] || '')) throw no;
    const b = await blob(m[2]); if (!b) throw fail(404, 'This laptop doesn’t have that version.');
    return { sha: m[2], encoding: 'base64', content: b.toString('base64') };
  }
  pageAt = Date.now();
  if (!m[2]) { if (!get) throw fail(405, 'Not that way.'); await line(look); return [{ name: 'data.json', path: 'data.json', type: 'file', sha: board.sha, laptop: info() }]; }
  const as = (b, sha) => ({ name: path.posix.basename(m[2]), path: m[2], type: 'file', sha: sha || sha1(b), size: b.length }), put = req.method === 'PUT';
  if (m[2] === 'data.json') {
    if (get) { await line(look); return Object.assign(as(board.buf, board.sha), { encoding: 'base64', content: board.buf.toString('base64') }); }
    if (!put) throw fail(405, 'Not that way.');
    const j = await body(req); return line(async () => { await savePage(j); return { content: as(board.buf, board.sha) }; });
  }
  const f = place(m[2]), old = fs.existsSync(f) && fs.statSync(f).isFile() ? fs.readFileSync(f) : null; if (!put && !old) throw fail(404, 'That file isn’t in the folder anymore.');
  if (get) return /raw/.test(req.headers.accept) ? old : Object.assign(as(old), { encoding: 'base64', content: old.toString('base64') });
  if (!put && req.method !== 'DELETE') throw fail(405, 'Not that way.'); if (m[2].startsWith('mail/')) throw fail(403, 'Polaris only reads the mail folder.');
  const j = await body(req); if (old && j.sha !== sha1(old)) throw fail(409, 'That file changed in the folder.');
  if (put) { const b = Buffer.from(String(j.content), 'base64'); fs.mkdirSync(path.dirname(f), { recursive: true }); await write(f, b); removed.delete(m[2]); changed(); return { content: as(b) }; }
  removed.add(m[2]); fs.rmSync(f); changed(); return { content: null };
}
const SHELL = { '/sw.js': 'text/javascript', '/manifest.webmanifest': 'application/manifest+json', '/icon-192.png': 'image/png', '/icon-512.png': 'image/png', '/icon-maskable-512.png': 'image/png' };   // public files; the board is never in them
const LOCKED = '<!DOCTYPE html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Polaris</title><body style="margin:0;min-height:100vh;display:grid;place-content:center;gap:14px;padding:24px;text-align:center;background:#090c1a;color:#eee7d9;font:16px/1.5 system-ui"><b>This window has no pass to Polaris.</b><span>' + OPEN + '<br>Nothing you wrote is lost.</span><a href="/" style="color:#abb6f3">Try again</a>';
const equal = (a, b) => { const x = Buffer.from(String(a)), y = Buffer.from(b); return x.length === y.length && crypto.timingSafeEqual(x, y); };
async function answer(req, res) {
  if (!ready) return req.socket.destroy();   // starting or stopping: the page tries again by itself
  const send = (status, b, type, more) => { res.writeHead(status, Object.assign({ 'Content-Type': type || 'application/json', 'Cache-Control': 'no-cache', 'X-Content-Type-Options': 'nosniff', 'X-Frame-Options': 'DENY', 'Content-Security-Policy': "frame-ancestors 'none'", 'Cross-Origin-Resource-Policy': 'same-origin', 'Referrer-Policy': 'no-referrer' }, more)); res.end(b); };
  const h = req.headers, u = new URL(req.url, SITE), go = req.method === 'GET' || req.method === 'HEAD', site = h['sec-fetch-site'], isApi = u.pathname.startsWith('/api/');
  if (h.host !== HERE) return go && !isApi && ['localhost', '127.0.0.1', '[::1]'].includes(String(h.host).replace(/:\d+$/, '')) ? send(302, '', 'text/plain', { Location: SITE }) : send(403, 'Not here.', 'text/plain');   // another website's name, pointed at this computer
  const pass = equal((/(?:^|; )polaris=(\w+)/.exec(h.cookie) || [])[1], PASS), cookie = { 'Set-Cookie': 'polaris=' + PASS + '; HttpOnly; SameSite=Strict; Path=/; Max-Age=31536000' };
  if (u.pathname === '/api/in' && req.method === 'GET') {   // --open sends the browser here with its code; the address keeps nothing of it
    const c = u.searchParams.get('code'), ok = codes.get(c) > Date.now(); codes.delete(c); return ok || pass ? send(302, '', 'text/plain', Object.assign({ Location: '/' }, cookie)) : send(403, LOCKED, 'text/html');
  }
  if (isApi) {
    const cli = !h.origin && !site && equal(h.authorization, 'Bearer ' + KEY);
    if (!cli && !(pass && site === 'same-origin' && (!h.origin || h.origin === SITE))) return send(403, JSON.stringify({ message: 'This window’s pass to Polaris has run out. ' + OPEN + ' What you change here is kept.' }));
    try { const x = await api(req, u, cli); return Buffer.isBuffer(x) ? send(200, x, 'application/octet-stream', { 'Content-Disposition': 'attachment' }) : send(200, JSON.stringify(x), '', { 'Cache-Control': 'no-store' }); }
    catch (e) { if (!e.status) log(e.stack || String(e)); return send(e.status || 500, JSON.stringify({ message: e.status ? e.message : 'Couldn’t save in the folder: ' + e.message })); }
  }
  if (!go) return send(405, '', 'text/plain');
  if (u.pathname === '/' || u.pathname === '/index.html') return pass ? send(200, thePage().html, 'text/html; charset=utf-8', cookie) : send(403, LOCKED, 'text/html');
  return SHELL[u.pathname] ? send(200, fs.readFileSync(path.join(__dirname, u.pathname.slice(1))), SHELL[u.pathname]) : send(404, 'Not here.', 'text/plain');
}
const serve = (ip) => new Promise((ok, no) => {
  const s = http.createServer((req, res) => { answer(req, res).catch((e) => { log(e.stack || String(e)); if (!res.headersSent) res.writeHead(500); res.end(); }); });
  s.requestTimeout = 600000; s.on('error', no); s.listen(PORT, ip, ok);
});

/* ================= starting ================= */
// Ask the Polaris that is running here. null: none is.
function ask(method, p, data) {
  return new Promise((ok) => {
    const q = http.request({ host: '127.0.0.1', port: PORT, path: p, method, headers: { host: HERE, authorization: 'Bearer ' + readOr(path.join(OWN, 'key'), ''), 'content-type': 'application/json' }, timeout: method === 'GET' ? 15000 : 90000 }, (r) => { const a = []; r.on('data', (d) => a.push(d)); r.on('end', () => { try { ok(JSON.parse(Buffer.concat(a))); } catch (e) { ok({}); } }); });
    q.on('error', () => ok(null)); q.on('timeout', () => q.destroy()); q.end(data ? JSON.stringify(data) : '');
  });
}
function spawnSelf(...more) { cp.spawn(process.execPath, [__filename, '--port', PORT, '--data', DATA].concat(more), { detached: true, stdio: 'ignore', windowsHide: true, cwd: __dirname }).unref(); }
async function prepare() {
  if (!fs.existsSync(DATA)) throw fail(1, 'There’s no Polaris data folder at ' + DATA + '. Get it with: node polaris-laptop.js --install');
  if (!fs.existsSync(path.join(DATA, '.git', 'config'))) throw fail(1, DATA + ' isn’t a git clone, so it can’t reach GitHub.');
  fs.mkdirSync(OWN, { recursive: true }); const k = path.join(OWN, 'key'); if (!/^\w{48}$/.test(readOr(k, ''))) fs.writeFileSync(k, crypto.randomBytes(24).toString('hex'), { mode: 0o600 });
  KEY = readOr(k); PASS = crypto.createHmac('sha256', KEY).update('page').digest('hex');
  for (const f of fs.readdirSync(OWN)) if (f.startsWith('tmp-')) fs.rmSync(path.join(OWN, f), { force: true });   // left by a crash
  const attrs = path.join(OWN, 'attributes'); fs.writeFileSync(attrs, '* -text\ndata.json -text merge=polaris\n');
  // bytes stay bytes (Windows' git likes to change line ends), no scripts and no links to elsewhere come alive, a commit is on the disk before it counts,
  // a connection that goes silent ends after a minute, and data.json merges item by item
  set = ['core.autocrlf=false', 'core.longpaths=true', 'core.quotepath=off', 'core.symlinks=false', 'core.hooksPath=' + path.join(OWN, 'no-hooks'), 'core.fsync=committed,reference', 'commit.gpgsign=false', 'merge.renames=false', 'http.lowSpeedLimit=1', 'http.lowSpeedTime=60', 'gc.auto=0', 'core.attributesFile=' + attrs,
    'merge.polaris.driver=' + driver(__filename, '--merge %O %A %B "' + OWN.replace(/\\/g, '/') + '"')].flatMap((x) => ['-c', x]).concat(who(DATA));
  const v = await git(DATA, ['config', '--get', 'remote.origin.url']); if (v.status < 0) throw fail(1, 'Git isn’t installed, or this window was opened before it was. ' + v.err);
  REPO = (/([\w.-]+\/[\w.-]+?)(?:\.git)?\/?$/.exec(v.text.replace(/\\/g, '/')) || [0, 'laptop/polaris-data'])[1];
  await git(DATA, ['config', 'core.autocrlf', 'false']);   // for a git command typed by hand in the folder
  if (fs.existsSync(path.join(DATA, '.git', 'MERGE_HEAD')) && !saver()) await git(DATA, ['merge', '--abort']);   // the laptop went off in the middle of a merge
  thePage();
  const old = readOr(SEEN, '').split('\n').filter((x) => /^[0-9a-f]{40} \d+ \d+$/.test(x)).slice(-300).map((x) => x.split(' ')), was = old.pop(), r = was && await git(DATA, ['cat-file', 'blob', was[0]]);
  if (!r || r.status) return adopt();
  old.forEach((x, i) => note(x[0], +x[1], +(old[i + 1] || was)[2])); fs.writeFileSync(SEEN, old.map((x) => x.join(' ') + '\n').join('')); await now(r.out, JSON.parse(r.out), '');
}
async function run() {
  for (let i = 0; ; i++) {   // the port first: only one of us at a time touches the folder
    try { await serve('127.0.0.1'); break; }
    catch (e) {
      if (e.code !== 'EADDRINUSE') throw e;
      const it = await ask('GET', '/api/laptop'); if (it && it.folder && !has('--next')) { console.log('Polaris is running already.'); process.exit(0); }
      if (i > 24 || (it && !it.folder)) throw fail(1, 'Another program uses port ' + PORT + '. Start Polaris on another one: node polaris-laptop.js --port ' + (PORT + 1)); await wait(400);
    }
  }
  await serve('::1').catch((e) => { if (e.code === 'EADDRINUSE') throw e; });   // a computer without IPv6 is fine
  await prepare(); ready = true;
  process.on('uncaughtException', (e) => log(e.stack || String(e))); process.on('unhandledRejection', (e) => log((e && e.stack) || String(e)));
  log('Polaris is running: ' + SITE + ' (board and files: ' + DATA + ')');
  for (const d of ['files', 'sims', 'mail']) { try { fs.watch(path.join(DATA, d), { recursive: true }, (e, f) => { if (f && !JUNK.test(String(f).replace(/\\/g, '/'))) changed(); }).on('error', () => {}); } catch (e) {} }   // a PDF you marked up goes up by itself
  const tick = () => {
    line(look).catch((e) => log(e.stack));
    const t = Date.now(); if (!syncing && t - tried > (t - pageAt < 90000 ? 60000 : 300000)) sync();
    if (t - hourly > 3600000) { hourly = t; fetchApp(); git(DATA, ['-c', 'gc.auto=2000', 'gc', '--auto', '-q']); }   // and git's own housekeeping, when there is a lot to pack
  };
  tick(); setInterval(tick, 2000);
}

/* ================= the laptop ================= */
function browser(url) {
  const E = process.env, at = WIN && [[E.ProgramFiles, 'Google\\Chrome\\Application\\chrome.exe'], [E['ProgramFiles(x86)'], 'Google\\Chrome\\Application\\chrome.exe'], [E.LocalAppData, 'Google\\Chrome\\Application\\chrome.exe'], [E['ProgramFiles(x86)'], 'Microsoft\\Edge\\Application\\msedge.exe'], [E.ProgramFiles, 'Microsoft\\Edge\\Application\\msedge.exe']]
    .map((x) => path.join(x[0] || SYS, x[1])).find((f) => fs.existsSync(f));
  if (at) cp.spawn(at, ['--app=' + url], { detached: true, stdio: 'ignore' }).unref(); else openHere(url);   // --app: a window of its own, without the browser's bars
}
async function open(where) {
  for (let i = 0; !((await ask('GET', '/api/laptop')) || {}).folder; i++) { if (!i) spawnSelf(); if (i > 60) throw fail(1, 'Polaris didn’t start. See why with: node polaris-laptop.js'); await wait(250); }
  browser(SITE + '/api/in?code=' + (await ask('POST', '/api/laptop/code', {})).code + (where || ''));
}
async function check() {
  let it = await ask('GET', '/api/laptop?look=1'); const list = (a) => ' Polaris will not keep these parts as written (see section 4 of the handbook):' + a.slice(0, 20).map((x) => '\n  ' + x).join('');
  if (!it || !it.folder) {   // it isn't running: look at the file itself
    await prepare(); const t = unpack(fs.existsSync(FILE) && fs.readFileSync(FILE)), j = t.why ? t : judge(t.b, JSON.parse(board.buf)); if (j.why || j.gone.length) throw fail(1, j.why || list(j.gone).trim());
    return console.log('data.json is fine. Polaris isn’t running here, so send it to GitHub from the data folder: node ../polaris/polaris-save.js "Polaris: what changed"');
  }
  for (let i = 0; i < 8 && it.state === 'saving'; i++) it = (await ask('POST', '/api/laptop/sync', {})) || it;
  const e = it.edit && Date.now() - it.edit.at < 300000 ? it.edit : null;
  if (e && e.why) throw fail(1, e.why + '\nThe last good board is back in place.' + (e.kept ? ' Your version: ' + e.kept : ''));
  if (e && e.gone.length) throw fail(1, 'Polaris took your edit.' + list(e.gone));
  console.log((e ? { taken: 'Polaris took your edit and keeps all of it.', merged: 'Polaris took your edit and joined it with what was saved meanwhile.', whole: 'Polaris took that saved board as it is. The one it replaced is in .git/polaris/set-aside.' }[e.how] : 'No edit in the last five minutes; the board is fine.') +
    (it.state === 'ok' ? ' GitHub has it.' : ' GitHub doesn’t have it yet: ' + (it.why || 'on its way.')));
}
const LINKS = () => { const m = path.join(process.env.APPDATA, 'Microsoft', 'Windows', 'Start Menu', 'Programs'); return { PL_OPEN: path.join(m, 'Polaris.lnk'), PL_ADD: path.join(m, 'Add to Polaris.lnk'), PL_START: path.join(m, 'Startup', 'Polaris.lnk') }; };
async function stopIt() { await ask('POST', '/api/laptop/stop', {}); for (let i = 0; i < 40 && (await ask('GET', '/api/laptop')); i++) await wait(250); }
async function install() {
  if (!fs.existsSync(DATA)) {   // the private half, from the same GitHub account
    const from = (await git(__dirname, ['config', '--get', 'remote.origin.url'])).text.replace(/\/?(\.git)?\/?$/, '') + '-data';
    console.log('Getting your board and files from ' + from + ' (GitHub may ask you to sign in)…');
    const r = await git(path.dirname(DATA), ['clone', '-q', '-c', 'core.autocrlf=false', '-c', 'core.longpaths=true', '-c', 'core.symlinks=false', from, DATA], { ask: true }); if (r.status) throw fail(1, 'That didn’t work: ' + r.err);
  }
  await stopIt(); await prepare();   // one from before gives way to this version
  if (!WIN) return console.log('Ready. ' + OPEN + '\n(The Start menu, the shortcut keys and starting at sign-in are Windows only.)');
  const png = fs.readFileSync(path.join(__dirname, 'icon-192.png')), head = Buffer.from([0, 0, 1, 0, 1, 0, 192, 192, 0, 0, 1, 0, 32, 0, 0, 0, 0, 0, 22, 0, 0, 0]), ico = path.join(OWN, 'polaris.ico');   // an .ico may simply hold a PNG
  head.writeUInt32LE(png.length, 14); fs.writeFileSync(ico, Buffer.concat([head, png]));
  // conhost --headless runs Node without a black window. If this Windows can't, the window starts minimized instead.
  const con = path.join(SYS, 'conhost.exe'), ok = path.join(OWN, 'tmp-headless');
  cp.spawn(con, ['--headless', process.execPath, '-e', 'fs.writeFileSync(process.argv[1],``)', ok], { windowsHide: true }).on('error', () => {});   // with nothing at all to read from (stdio: 'ignore') conhost gives up at once
  for (let i = 0; i < 40 && !fs.existsSync(ok); i++) await wait(100);
  const quiet = fs.existsSync(ok), args = (quiet ? '--headless "' + process.execPath + '" ' : '') + '"' + __filename + '" --data "' + DATA + '" --port ' + PORT;
  const env = Object.assign({}, process.env, LINKS(), { PL_RUN: quiet ? con : process.execPath, PL_ARGS: args, PL_DIR: __dirname, PL_ICON: ico + ',0' });
  const link = (file, more, hot, tip) => '$s = $w.CreateShortcut($env:' + file + "); $s.TargetPath = $env:PL_RUN; $s.Arguments = $env:PL_ARGS + '" + more + "'; $s.WorkingDirectory = $env:PL_DIR; $s.IconLocation = $env:PL_ICON; $s.WindowStyle = 7; $s.Description = '" + tip + "'; " + (hot ? "$s.Hotkey = '" + hot + "'; " : '') + '$s.Save(); ';
  const r = cp.spawnSync(path.join(SYS, 'WindowsPowerShell', 'v1.0', 'powershell.exe'), ['-NoProfile', '-NonInteractive', '-Command', "$ErrorActionPreference = 'Stop'; $w = New-Object -ComObject WScript.Shell; " + link('PL_OPEN', ' --open', 'CTRL+ALT+P', 'Polaris') + link('PL_ADD', ' --add', 'CTRL+ALT+A', 'Add something to Polaris') + link('PL_START', '', '', 'Keeps Polaris ready')], { env, encoding: 'utf8', windowsHide: true });
  if (r.status) throw fail(1, 'Windows didn’t take the shortcuts: ' + r.stderr);
  await open();
  console.log('Polaris is on this laptop.\n  Open it:        Start menu, Polaris, or Ctrl+Alt+P\n  Add something:  Ctrl+Alt+A, in any program\n  Board and files: ' + DATA + '\nIt starts by itself when you sign in. If a shortcut key does nothing yet, sign out and in once.');
}
async function uninstall() {   // without the key every pass handed out so far is worthless
  if (WIN) Object.values(LINKS()).forEach((f) => fs.rmSync(f, { force: true })); await stopIt(); fs.rmSync(path.join(OWN, 'key'), { force: true });
  console.log('Polaris no longer starts by itself. Your board and files stay in ' + DATA + ' and on GitHub.');
}

if (has('--merge')) {   // git calls this with the shared version, the laptop's, GitHub's, and OWN
  const a = argv.slice(argv.indexOf('--merge') + 1), b = a.slice(0, 3).map((f) => JSON.parse(fs.readFileSync(f, 'utf8'))), n = { n: 0 };
  fs.writeFileSync(a[1], pretty(joined(b[0], b[1], b[2], n, loadApp(fs.readFileSync(path.join(a[3], 'app.html'), 'utf8'))))); if (n.n) fs.writeFileSync(path.join(a[3], 'clash'), '');
} else (has('--check') ? check : has('--open') ? open : has('--add') ? () => open('#add') : has('--install') ? install : has('--uninstall') ? uninstall : has('--stop') ? stopIt : run)()
  .catch((e) => {
    const why = e.kind || e.status ? e.message : e.stack || String(e); console.error(why); if (fs.existsSync(OWN)) log(why);
    if (WIN && (has('--open') || has('--add'))) { const f = path.join(os.tmpdir(), 'Polaris.txt'); fs.writeFileSync(f, 'Polaris couldn’t start.\r\n\r\n' + why); openHere(f); }   // started from the Start menu, there is no other place to say it
    process.exit(1);
  });
