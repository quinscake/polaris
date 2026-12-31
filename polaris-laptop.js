#!/usr/bin/env node
// Polaris on the laptop. The board and its files live in a folder here (the polaris-data clone next to this one), so any program, and Claude, can work
// on them directly. GitHub keeps its copy, so the phone and the iPad work without the laptop.
//   node polaris-laptop.js              run it
//   node polaris-laptop.js --open       open Polaris, starting this first if it isn't running        --add    open the small "add" window
//   node polaris-laptop.js --check      after changing something in the folder by hand: did Polaris keep all of it, and has GitHub got it? Works without it running, too
//   node polaris-laptop.js --install    Windows: the Start menu, two shortcut keys, and running from sign-in on        --uninstall    take those out
//   node polaris-laptop.js --stop       stop it
// Options: --data FOLDER (when the data clone isn't next to this one), --port N (else the one it had last time). Its test: python3 polaris-laptop-test.py
//
// The page asks this script what it asks GitHub elsewhere: the same few requests, answered from the folder. So the code that keeps devices in step
// (merge3 and the rest in index.html) is one and the same everywhere. A save is in data.json at once and on GitHub, as a commit, a few seconds later.
// - data.json changed by hand: the page shows it within 2 seconds. Two changed it at the same time: merged item by item, so both stay.
// - A hand edit that isn't a readable board, garbles every accent or loses a third of the board is set aside, and the last good board put back.
//
// Who gets in: nobody from outside. It listens on this computer only (127.0.0.1 and ::1). A page gets nothing without a pass, a cookie that only --open
// hands out, for a code that works once; other websites are turned away by the address they ask for, where they come from and that cookie. Files open
// in the laptop's programs only when they are documents, pictures, sound or film. A folder outside this one opens only when the owner picked it in Windows' own
// window: a page can't name one. New code comes in by itself, but only from
// the owner's own repository, so who can save there can run code here: its GitHub account is part of this door.
'use strict';
const fs = require('fs'), os = require('os'), path = require('path'), cp = require('child_process'), http = require('http'), zlib = require('zlib'), crypto = require('crypto');
const { GIT, who, loadApp, mergeBoards, lost, pretty } = require('./polaris-save.js');
const argv = process.argv.slice(2), has = (n) => argv.includes(n), opt = (n, d) => (has(n) ? argv[argv.indexOf(n) + 1] : d), WIN = process.platform === 'win32';
const readOr = (f, d) => { try { return fs.readFileSync(f, 'utf8'); } catch (e) { return d; } }, real = (f) => { try { return fs.realpathSync.native(f); } catch (e) { return path.resolve(f); } };
const DATA = real(opt('--data', path.join(__dirname, '..', 'polaris-data'))), FILE = path.join(DATA, 'data.json'), OWN = path.join(DATA, '.git', 'polaris');
// 7652 is POLA on a phone's keys. Browsers send every *.localhost name to this computer; a name of its own keeps the cookie from other programs' pages on localhost.
const PORT = +opt('--port', readOr(path.join(OWN, 'port'), 0)) || 7652, HERE = 'polaris.localhost:' + PORT, SITE = 'http://' + HERE;
const APP = path.join(__dirname, 'index.html'), GOOD = path.join(OWN, 'app.html'), SYS = path.join(process.env.SystemRoot || 'C:\\Windows', 'System32');
const OPEN = WIN ? 'Open Polaris from the Start menu, or press Ctrl+Alt+P.' : 'Open Polaris with: node polaris-laptop.js --open';
const TITLE = 'Polaris (laptop)', POWER = path.join(SYS, 'WindowsPowerShell', 'v1.0', 'powershell.exe');   // a title of its own: the folder's window may be called Polaris, too
const wait = (ms) => new Promise((ok) => setTimeout(ok, ms)), copy = (x) => JSON.parse(JSON.stringify(x));
const sha1 = (b) => crypto.createHash('sha1').update('blob ' + b.length + '\0').update(b).digest('hex');   // the name git gives this content
const stamp = (f) => { try { const s = fs.statSync(f, { bigint: true }); return s.mtimeNs + ' ' + s.size + ' ' + s.ino; } catch (e) { return ''; } };
const when = (f) => { try { return Math.round(fs.statSync(f).mtimeMs); } catch (e) { return 0; } }, age = (f) => Date.now() - when(f);   // no such file: very old
const drop = (f) => { try { fs.unlinkSync(f); } catch (e) { if (e.code !== 'ENOENT') throw e; } };   // not rmSync: Node 24 on Windows leaves a file with an accent in its path where it is, and says nothing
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
  if (/index\.lock|not uptodate|would be overwritten|Not possible to fast-forward|unable to (unlink|create file)/i.test(err)) return busy();
  if (/Authentication failed|could not read (Username|Password)|terminal prompts disabled|Invalid username or|Permission to .* denied|returned error: 40[13]|Repository not found|User cancelled|interactivity/i.test(err)) return fail(0, 'GitHub wants you to sign in again on this laptop.', 'signin');
  if (/resolve host|unable to access|Failed to connect|timed out|Connection|unreachable|Recv failure|low speed|early EOF|hung up|Could not read from remote|SSL|schannel/i.test(err)) return fail(0, 'No connection to GitHub.', 'offline');
  return fail(0, err.replace(/\s+/g, ' ').slice(0, 400) || 'git stopped without saying why.', 'problem');
}
const held = () => ['rebase-merge', 'rebase-apply', 'MERGE_HEAD'].some((f) => fs.existsSync(path.join(DATA, '.git', f)));   // somebody's own rebase or merge, halfway: hands off
const busy = () => fail(0, held() ? 'A git rebase or merge in the data folder stopped halfway, so nothing is saved there until it’s finished. Ask Claude to finish it.' : 'Something else is working in the folder.', 'busy');
const must = (r) => { if (r.status) throw trouble(r.err || r.text) || busy(); return r; };

/* ================= the app ================= */
// The page as it is in this folder, so an edit to index.html shows at the next look. One that doesn't parse (half done) isn't served: the last good one is.
let page = { stamp: '' }, P = null, KEY = '', PASS = '', REPO = '';
function thePage() {
  const st = stamp(APP);
  if (st === page.stamp) return page;
  const take = (h, why) => {
    new Function(/<script id="app-script">([\s\S]*?)<\/script>/.exec(h)[1]);   // reads it, runs nothing
    const sha = sha1(Buffer.from(h)).slice(0, 12), me = JSON.stringify({ app: sha, repo: REPO, folder: DATA }).replace(/&/g, '&amp;').replace(/"/g, '&quot;');
    page = { stamp: st, sha, why, raw: h, html: h.replace('<meta charset="utf-8">', (m) => m + '<meta name="polaris-laptop" content="' + me + '">').replace('<title>Polaris</title>', '<title>' + TITLE + '</title>') }; P = null;
    if (!why) fs.writeFileSync(GOOD, h);   // for starting while index.html is broken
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
const seen = new Map(), SEEN = path.join(OWN, 'versions.txt');   // the last 1000 versions before it, which somebody may have read and be writing on: sha -> { rev, until, raw }
let last = Promise.resolve(), odd = {}, edit = null;
const line = (fn) => { const p = last.then(fn); last = p.catch(() => {}); return p; };   // one at a time, so nothing else touches data.json in between
// Git keeps every version, as it keeps any file, for days at least, and the list of them is in a file, the board last. So a page or an edit that started
// from one can be joined with what came after, hours later and after a restart too.
const loose = (sha) => path.join(DATA, '.git', 'objects', sha.slice(0, 2), sha.slice(2));
async function store(sha, buf) { const f = loose(sha); if (!fs.existsSync(f)) { fs.mkdirSync(path.dirname(f), { recursive: true }); await write(f, zlib.deflateSync(Buffer.concat([Buffer.from('blob ' + buf.length + '\0'), buf]), { level: 1 })); } }
async function blob(sha) {
  try { const b = zlib.inflateSync(fs.readFileSync(loose(sha))); if (b.subarray(0, 5).toString() === 'blob ') return b.subarray(b.indexOf(0) + 1); } catch (e) {}
  const r = await git(DATA, ['cat-file', 'blob', sha]); return r.status ? null : r.out;   // git has packed it away
}
function remember(sha, rev, until, raw) { seen.delete(sha); seen.set(sha, { rev, until, raw }); if (seen.size > 1000) seen.delete(seen.keys().next().value); }
const mark = (sha, rev, raw) => fs.appendFileSync(SEEN, sha + ' ' + (rev || 0) + ' ' + Date.now() + (raw ? ' raw' : '') + '\n');
async function now(buf, b, st, hand) {   // from now on this is the board
  const sha = sha1(buf); await store(sha, buf);
  if (!board || board.sha !== sha) { mark(sha, b.rev); if (board) remember(board.sha, board.rev, Date.now()); }
  board = { buf, sha, rev: b.rev || 0, v: b.v || 0, stamp: st, hand };
}
// raw: an edit, or somebody's commit, as it was written before it went into the board. It never was the board itself, but the next edit may stand on it.
function wentIn(sha, rev) { if (sha === board.sha) return; mark(sha, rev, true); mark(board.sha, board.rev); remember(sha, rev || 0, Date.now(), true); }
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
  } finally { drop(tmp); }
}
function keep(buf, why) {   // the last 30 boards that were set aside
  const dir = path.join(OWN, 'set-aside'), f = path.join(dir, new Date().toISOString().replace(/[:.]/g, '-') + '-' + why + '.json'); fs.mkdirSync(dir, { recursive: true }); fs.writeFileSync(f, buf);
  fs.readdirSync(dir).sort().slice(0, -30).forEach((x) => drop(path.join(dir, x)));
  return f;
}
// What a program wrote, in whatever alphabet, line ends and layout. (Windows' own tools like UTF-16 and a mark at the front.)
function unpack(raw) {
  if (!raw || !raw.length) return { why: 'data.json was ' + (raw ? 'empty' : 'gone') + '.' };
  try {
    const t = (raw[0] === 0xff && raw[1] === 0xfe ? raw.subarray(2).toString('utf16le') : new TextDecoder('utf-8', { fatal: true }).decode(raw));
    const b = JSON.parse(t); return b && typeof b === 'object' && !Array.isArray(b) ? { b } : { why: 'data.json isn’t a Polaris board.' };
  } catch (e) { return { why: /encoded data/.test(e.message) ? 'data.json wasn’t saved as UTF-8.' : 'data.json isn’t valid JSON: ' + e.message }; }
}
// A script that read the file in Windows' old alphabet turned every ’, é and θ into a few wrong letters.
const OLD = '€\x81‚ƒ„…†‡ˆ‰Š‹Œ\x8dŽ\x8f\x90‘’“”•–—˜™š›œ\x9džŸ';   // its letters 128 to 159, written out: Node 24's own TextDecoder gets these wrong
function garbled(was, is) {
  const odds = [...new Set(was.match(/[^\x00-\x7f]+/g) || [])].slice(0, 200), old = (b) => [...b].map((c) => OLD[c - 128] || String.fromCharCode(c)).join('');
  const bad = odds.filter((s) => !is.includes(s) && is.includes(old(Buffer.from(s)))).length;
  return bad > odds.length / 2;
}
// As Polaris would have it; but a board from a newer Polaris may hold parts this one doesn't know, so that one stays as it is.
const tidy = (b) => (b.v > app().v ? copy(b) : app().normalize(copy(b))), joined = (base, mine, main, n) => tidy(mergeBoards(tidy(base), tidy(mine), tidy(main), app(), n));
// Would Polaris take this board in place of that one? gone: what it would not keep as written.
function judge(b, was) {
  const size = (x) => JSON.stringify(x).length, clean = tidy(b);
  if (!clean) return { why: 'data.json isn’t a Polaris board.' };
  if (garbled(pretty(was), pretty(b))) return { sure: true, why: 'Every accent and symbol on the board came out garbled: the script read data.json in Windows’ old alphabet. Read and write it as UTF-8 (in Python: encoding="utf-8").' };
  if (size(b) < 0.7 * size(was)) return { sure: true, why: 'The edit would lose ' + Math.round(100 - 100 * size(b) / size(was)) + '% of the board. If that is meant, remove those things in Polaris itself.' };
  const known = new Set(lost(was, copy(tidy(was)), '', []));
  return { gone: lost(b, copy(clean), '', []).filter((x) => !known.has(x)) };
}
// A board as a heap of small facts: every field under the id of what it belongs to, every line of a text, and what comes after what.
function facts(b) {
  const m = new Map(), put = (k) => m.set(k, (m.get(k) || 0) + 1), row = (at, list) => { let was = ''; for (const x of list) { put(at + '\n' + was + '\n' + x); was = x; } };
  (function go(x, at) {
    if (Array.isArray(x)) { const ids = x.map((y, i) => (y && y.id) || i); row(at, ids); x.forEach((y, i) => go(y, at + '/' + ids[i])); }
    else if (x && typeof x === 'object') { for (const k in x) if (at || k !== 'rev') go(x[k], at + '.' + k); }
    else row(at, String(x).split('\n'));
  })(b, '');
  return m;
}
// Which version was this edit made from? The one it differs least from: every change made since then counts against a newer one, every change from before
// against an older one. (Its number helps little: some raise it, some don't, and two edits can stand on each other. But nobody lowers it.) null: there's no telling.
async function basis(b) {
  const mine = facts(b), all = [[board.sha, board]].concat([...seen].reverse()); let best = null, at = '', least = Infinity, worse = 0;
  for (const [sha, v] of all) {
    await new Promise((ok) => setImmediate(ok));   // on a big board this takes a second: catchIt() must get in between
    const x = v.rev > b.rev ? null : await blob(sha); if (!x) continue;
    const a = facts(JSON.parse(x)); let d = 0; for (const [k, n] of mine) d += Math.abs(n - (a.get(k) || 0)); for (const [k, n] of a) if (!mine.has(k)) d += n;
    if (d <= least) { least = d; best = x; at = sha; worse = 0; } else if (++worse > 20) break;
  }
  return all.length > 1000 && at === all[1000][0] ? null : best;   // the oldest one still known: it may well be from before that
}
// Somebody committed or pulled in this folder by hand: a board this script never saw goes into the one here, like GitHub's. On the line.
async function meet() {
  const his = must(await git(DATA, ['rev-parse', 'HEAD:data.json'])).text; if (his === board.sha || seen.has(his)) return;
  const b = unpack(await blob(his)).b, n = { n: 0 };
  if (b) { const all = joined(JSON.parse((await basis(b)) || '{}'), JSON.parse(board.buf), b, n), buf = Buffer.from(pretty(all)); await now(buf, all, await write(FILE, buf, board.stamp)); if (n.n) fs.writeFileSync(CLASH, ''); }   // no telling what it was made from: both, whole
  wentIn(his, b && b.rev);
}
// Two programs can write data.json right after each other, the second over the first, while Polaris still works on an earlier edit. So what is written is read
// the moment it lands and waits here; whatever was written over before its turn goes into the board all the same.
const caught = [];
function catchIt() {
  const st = stamp(FILE); if (!board || !st || / 0 /.test(st) || st === board.stamp || caught.some((c) => c.st === st) || held()) return;
  try { const raw = fs.readFileSync(FILE); if (stamp(FILE) === st) caught.push({ st, raw }); } catch (e) {}   // another program has it to itself: look() tries again
}
const inHistory = async (s) => !!(await git(DATA, ['log', '-1', '--format=%h', '--find-object=' + s, 'HEAD', '--', 'data.json'])).text;
async function writtenOver(raw) {   // only a real edit: not half a file, not a board that was here before (git steps through old ones), nothing that would be refused
  const t = unpack(raw), is = t.b && Buffer.from(pretty(t.b)), s = is && sha1(is); if (!s || s === board.sha || seen.has(s) || await inHistory(s)) return;
  const from = await basis(t.b); if (!from || judge(t.b, JSON.parse(from)).why) { keep(raw, 'refused'); return; }
  const n = { n: 0 }, b = joined(JSON.parse(from), t.b, JSON.parse(board.buf), n), buf = Buffer.from(pretty(b)); await now(buf, b, await write(FILE, buf, board.stamp), true);
  await store(s, is); wentIn(s, t.b.rev); if (n.n) fs.writeFileSync(CLASH, ''); log('data.json was edited by hand and written over at once by another program: both are in'); changed();
}
// Has someone written data.json? true: the file and `board` are one and the same again. Call it on the line.
async function look() {
  if (held()) return false;
  while (caught.length) { const c = caught.shift(); if (c.st !== stamp(FILE)) await writtenOver(c.raw).catch((e) => { keep(c.raw, 'refused'); log(e.stack); }); }
  const st = stamp(FILE); if (st && st === board.stamp) return true;
  const early = () => { if (odd.st !== st) odd = { st, at: Date.now() }; return Date.now() - odd.at < 3000; };   // perhaps it is still being written
  if (/ 0 /.test(st) && early()) return false;   // empty: PowerShell empties a file, then opens it again to write, and gives up if someone is reading it just then
  let raw = null; try { raw = fs.readFileSync(FILE); } catch (e) { if (e.code !== 'ENOENT') return false; }   // another program has it to itself right now
  await meet();
  const t = unpack(raw), is = t.b && Buffer.from(pretty(t.b)), s = is && sha1(is), old = seen.get(s);   // one way to write it down, so the history shows only what changed
  const settle = async (buf, b, hand) => { const x = raw && buf.equals(raw) ? st : await write(FILE, buf, st); await now(buf, b, x, hand); return !!x; };   // '': written again meanwhile. What was read counts all the same, and the next look takes the new one
  if (s === board.sha) return settle(board.buf, board, board.hand);
  // A slow program wrote back what it had read, with nothing of its own: a board that a page replaced only just now, or an edit that was joined already.
  if (old && (old.raw || (!board.hand && Date.now() - old.until < 60000))) return settle(board.buf, board, board.hand);
  const whole = !!s && (!!old || await inHistory(s));   // word for word an older board: someone went back to it on purpose
  const from = whole ? board.buf : t.b && await basis(t.b), same = !!from && from.equals(board.buf);
  const j = t.why ? t : whole ? { gone: [] } : from ? judge(t.b, JSON.parse(from)) : { sure: true, why: 'The edit was made on a board from too long ago. Read data.json again and make the change there.' };
  if (j.why) {
    if (!j.sure && early()) return false;
    const kept = raw && raw.length ? keep(raw, 'refused') : ''; if (!(await settle(board.buf, board, board.hand))) return false;
    edit = { at: Date.now(), why: j.why, kept }; log('set aside: ' + j.why); return true;
  }
  const n = { n: 0 }; if (whole) keep(board.buf, 'replaced');
  const b = same ? tidy(t.b) : joined(JSON.parse(from), t.b, JSON.parse(board.buf), n), done = await settle(whole ? is : Buffer.from(pretty(b)), b, true);
  if (!whole) { await store(s, is); wentIn(s, t.b.rev); }
  edit = { at: Date.now(), gone: j.gone.slice(0, 40), how: whole ? 'whole' : same ? 'taken' : 'merged' }; if (n.n) fs.writeFileSync(CLASH, '');
  log('data.json was edited by hand: ' + edit.how + (j.gone.length ? ', not kept: ' + j.gone.slice(0, 5).join('; ') : '')); changed(); return done;
}
async function settled() { for (const t0 = Date.now(); !(await look()); await wait(150)) if (Date.now() - t0 > 8000) return false; return true; }
// The page's save. sha: the version it was made from.
async function savePage(j) {
  if (!(await settled())) throw fail(409, busy().message);
  if (j.sha !== board.sha) throw fail(409, 'The board changed in the folder since this page read it.');
  const buf = Buffer.from(String(j.content), 'base64'); let b; try { b = JSON.parse(buf); } catch (e) {} if (!b || typeof b !== 'object') throw fail(400, 'That isn’t a board.');
  const st = await write(FILE, buf, board.stamp); if (!st) throw fail(409, 'The board changed in the folder just now.');
  await now(buf, b, st); changed();
}

/* ================= GitHub ================= */
const S = { state: 'saving', why: '', at: 0 };   // how GitHub's copy is doing: ok, saving, offline, signin, problem
let syncing = null, changes = 0, first = 0, timer = 0, tried = 0, pageAt = 0, since = 0, big = [], gone = [], missing = new Map();
const removed = new Set(), CLASH = path.join(OWN, 'clash');   // files the page deleted, so their going is no surprise; written when both sides had changed the same value
// Something new in the folder: it goes up 4 seconds after the last change, 25 after the first at most.
function changed() {
  const t = Date.now(); changes++; first = first || t; if (S.state === 'ok') S.state = 'saving';
  clearTimeout(timer); timer = setTimeout(() => { first = 0; sync(); }, Math.max(0, Math.min(4000, first + 25000 - t)));
}
const JUNK = /(^|\/)(~\$|\.|Thumbs\.db$|desktop\.ini$)|\.(tmp|temp|part|partial|crdownload|download|lock|swp)$|~$|\/$/i;   // a name that ends in / is a git clone of its own
// The board as it was last checked, every file that changed, and new files in files/, sims/ and mail/. (A new file anywhere else is somebody's scratch paper.)
async function commit() {
  const [head, tree, his] = must(await git(DATA, ['rev-parse', 'HEAD', 'HEAD^{tree}', 'HEAD:data.json'])).text.split('\n'); if (his !== board.sha && !seen.has(his)) throw busy();   // somebody else's, just now
  const list = async (...a) => names(must(await git(DATA, ['ls-files', '-z'].concat(a)))).filter((f) => f !== 'data.json' && !f.startsWith('.github/')), t = Date.now();
  const add = (how, files) => files.length && git(DATA, ['--literal-pathspecs', 'add', how, '--ignore-errors', '--pathspec-from-file=-', '--pathspec-file-nul'], { input: files.join('\0') });   // one that another program holds goes along next time
  const all = (await list('-m')).concat((await list('-o', '--exclude-standard', '--', 'files', 'sims', 'mail')).filter((f) => !JUNK.test(f))), off = all.filter((f) => !fs.existsSync(path.join(DATA, f)));
  missing = new Map(off.filter((f) => !removed.has(f)).map((f) => [f, missing.get(f) || t]));
  const fresh = [...missing.keys()].filter((f) => t - missing.get(f) < 3000); if (fresh.length) changed();   // some programs save by removing a file and writing it again
  gone = missing.size < 10 ? [] : [...missing.keys()];   // ten files gone at once is an accident until someone says it isn't
  big = all.filter((f) => { try { return fs.statSync(path.join(DATA, f)).size > 95e6; } catch (e) { return false; } });   // GitHub refuses 100 MB, and with it everything else in the same push
  const away = off.filter((f) => !gone.includes(f) && !fresh.includes(f)); await add('--ignore-removal', all.filter((f) => !off.includes(f) && !big.includes(f))); await add('-A', away);
  must(await git(DATA, ['update-index', '--add', '--cacheinfo', '100644,' + board.sha + ',data.json']));   // last, for polaris-save.js may be staging the file as it is
  const next = must(await git(DATA, ['write-tree'])).text, c = next === tree ? head : must(await git(DATA, ['commit-tree', next, '-p', head, '-m', 'Polaris: saved on the laptop'])).text;
  if (c !== head) must(await git(DATA, ['update-ref', '-m', 'Polaris: saved on the laptop', 'HEAD', c, head]));   // only on top of the commit it looked at
  away.forEach((f) => removed.delete(f)); return c;
}
// GitHub's commits and the laptop's are joined in memory; then the folder takes the result in one go, or not at all if something in it changed meanwhile. On
// the line, so no save lands in the middle. Where both changed the same value the laptop's stays, as in the app; the other one is in the history. A file
// removed on one side and changed on the other stays.
async function join() {
  if (!(await settled())) throw busy();
  await meet(); const mine = await commit();
  const run = async (...a) => must(await git(DATA, a)), his = (await run('rev-parse', 'origin/main')).text, read = async (c) => { const t = unpack((await run('show', c + ':data.json')).out); if (t.why) throw fail(0, 'On GitHub ' + t.why, 'problem'); return t.b; };
  const n = { n: 0 }, b = joined(await read((await run('merge-base', mine, his)).text), JSON.parse(board.buf), await read(his), n), buf = Buffer.from(pretty(b)), sha = sha1(buf); await store(sha, buf);
  const r = await git(DATA, ['merge-tree', '--write-tree', '--name-only', '--no-messages', '-X', 'ours', mine, his]), tree = /^[0-9a-f]{40}/.exec(r.text); if (!tree) must(r);
  const list = (await run('ls-tree', '-z', tree[0])).out.toString('latin1').replace(/[0-9a-f]{40}(?=\tdata\.json\0)/, sha), top = must(await git(DATA, ['mktree', '-z'], { input: Buffer.from(list, 'latin1') })).text;
  const both = (await run('commit-tree', top, '-p', mine, '-p', his, '-m', 'Polaris: joined with GitHub')).text, st = await write(FILE, buf, board.stamp); if (!st) throw busy();
  await now(buf, b, st, board.hand); if (n.n) fs.writeFileSync(CLASH, '');
  await run('update-index', '--cacheinfo', '100644,' + sha + ',data.json'); await run('merge', '-q', '--ff-only', '--no-autostash', both);   // git takes the other files; it has data.json already, so it leaves that alone
}
function sync(ask) {
  if (syncing) return syncing;
  const had = changes; tried = Date.now();
  return (syncing = (async () => {
    try {
      const lock = path.join(DATA, '.git', 'index.lock'); if (age(lock) > 600000) drop(lock);   // left by a crash
      if (held()) throw busy();
      if (readOr(path.join(DATA, '.git', 'HEAD'), '').trim() !== 'ref: refs/heads/main') throw fail(0, 'The data folder is on another branch than main, so nothing goes to GitHub.', 'problem');
      await line(meet); await commit();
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
      since = 0; S.at = Date.now(); S.state = gone.length ? 'problem' : 'ok';
      S.why = gone.length ? gone.length + ' files have vanished from the folder, so GitHub keeps them for now. Put them back; if you meant it, run in the folder: node ../polaris/polaris-save.js "Polaris: removed files"'
        : big.length ? big[0] + ' is over GitHub’s 100 MB, so it stays on this laptop only.' : '';
    } catch (e) {
      if (S.why !== e.message && e.kind !== 'busy') log('GitHub: ' + (e.kind ? e.message : e.stack));
      since = e.kind === 'busy' ? since || Date.now() : 0; if (since) setTimeout(changed, 5000);
      S.why = e.message; S.state = !since ? e.kind || 'problem' : Date.now() - since < 180000 ? 'saving' : 'problem';
    }
  })().finally(() => { syncing = null; if (changes !== had) changed(); }));   // something came in meanwhile: another round
}
// A newer Polaris on GitHub comes in by itself, so there is one version everywhere (31 Dec, the owner's choice; before, a button had to be pressed). It is looked
// for every minute while Polaris is open, else every five. It waits, with that button, while the app's folder has unsaved work, or if its script can't start.
const SELF = ['polaris-laptop.js', 'polaris-save.js'], self = () => SELF.map((f) => sha1(Buffer.from(readOr(path.join(__dirname, f), '')))).join(), born = self();
let news = { n: 0, what: [] }, asked = 0, hourly = 0, taking = null;
async function peek() {
  const what = (await git(__dirname, ['log', '--format=%s', 'HEAD..origin/main'])).text.split('\n').filter(Boolean); news = { n: what.length, what: what.slice(0, 5).map((x) => x.slice(0, 140)) };
}
const update = () => taking || (taking = takeNew().finally(() => { taking = null; }));
async function takeNew() {
  const g = (...a) => git(__dirname, a); if (!fs.existsSync(path.join(__dirname, '.git'))) return;
  await g('fetch', '-q', 'origin', '+main:refs/remotes/origin/main'); const n = await count(__dirname, 'HEAD..origin/main');
  try {
    if (!n && born === self()) return;
    if ((await g('rev-parse', '--abbrev-ref', 'HEAD')).text !== 'main' || (await g('status', '--porcelain', '--untracked-files=no')).text || (await count(__dirname, 'origin/main..HEAD'))) throw fail(409, 'The app folder has work in it that isn’t on GitHub yet. Save that first, then the new version comes in.');
    for (const f of SELF) {
      const t = path.join(OWN, 'next.js'); fs.writeFileSync(t, must(await g('show', 'origin/main:' + f)).out); const r = cp.spawnSync(process.execPath, ['--check', t], { windowsHide: true }); drop(t);   // reads it, runs nothing
      if (r.status) throw fail(409, 'The new version has a mistake in ' + f + ', so this one stays until it’s mended.');
    }
    if (n) { const r = await g('merge', '-q', '--ff-only', 'origin/main'); if (r.status) throw fail(409, 'The new version couldn’t come in: ' + r.err.slice(0, 300)); log(n + ' new version(s) of Polaris came in'); }
  } finally { await peek(); }
  if (born !== self()) leave('--next');   // the script itself is new, from GitHub or saved from this folder. --next: it waits for this one to leave
}
let ready = false;
function leave(next) {   // the answer goes out first; then nothing new comes in, what is being written is finished, and out
  setTimeout(async () => { ready = false; if (syncing) await Promise.race([syncing, wait(5000)]); await line(() => {}); log(next ? 'a new version takes over' : 'stopped'); if (next) spawnSelf(next); process.exit(); }, 80);
}

/* ================= the words in the PDFs ================= */
// For Ctrl+K. pdftotext, which comes with Git for Windows, reads each PDF in files/ once; its text stays in .git/polaris/text, under the name git gives the PDF's
// content, so it never leaves this laptop. A PDF that can't be read, or takes over 30 seconds, is left out until it changes or Polaris starts again.
const TEXT = path.join(OWN, 'text'), pdfs = new Map(); let reading = null, unread = 0, reader;   // file -> { st, pages: [{ t, f }] }: a page's text, and the same folded, letter for letter
const fold = (s) => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');   // as thFold() in the page
function pagesOf(text) {
  return text.split('\f').map((p) => {
    const t = p.normalize('NFKC').replace(/(\p{L})[-\u00ad]\r?\n\s*(?=\p{Ll})/gu, '$1').replace(/\s+/g, ' ').trim();   // a word cut at the end of a line is whole again
    return { t, f: t.replace(/[^\x00-\x7f]/g, (c) => fold(c)[0] || ' ').toLowerCase() };
  });
}
async function pdfText(file) {
  const buf = fs.readFileSync(file), kept = path.join(TEXT, sha1(buf) + '.txt'), old = readOr(kept, null); if (old !== null) return { text: old, kept };
  if (reader === undefined) reader = WIN ? path.join((await git(DATA, ['--exec-path'])).text, '..', '..', 'bin', 'pdftotext.exe') : 'pdftotext';
  const tmp = 'tmp-' + crypto.randomBytes(4).toString('hex') + '.pdf'; fs.writeFileSync(path.join(OWN, tmp), buf);   // a plain name: it can't open one with letters from another alphabet
  try {
    const text = await new Promise((ok, no) => cp.execFile(reader, ['-q', '-enc', 'UTF-8', tmp, '-'], { cwd: OWN, timeout: 30000, maxBuffer: 5e7, windowsHide: true }, (e, out) => (e ? no(e) : ok(out))));
    fs.mkdirSync(TEXT, { recursive: true }); await write(kept, text); return { text, kept };
  } finally { drop(path.join(OWN, tmp)); }
}
function forget() { const has = new Set([...pdfs.values()].map((d) => d.kept)); try { for (const n of fs.readdirSync(TEXT)) if (!has.has(path.join(TEXT, n))) drop(path.join(TEXT, n)); } catch (e) {} }   // a PDF that is gone takes its text along
function readPdfs() {   // what is new or changed in files/, one after the other
  if (reading) return;
  let list = []; try { list = fs.readdirSync(path.join(DATA, 'files'), { recursive: true }).map((f) => 'files/' + String(f).replace(/\\/g, '/')).filter((f) => /\.pdf$/i.test(f)); } catch (e) {}
  const left = [...pdfs.keys()].filter((f) => !list.includes(f)); left.forEach((f) => pdfs.delete(f));
  const todo = list.filter((f) => { try { return stamp(place(f)) !== (pdfs.get(f) || {}).st; } catch (e) { return false; } }); unread = todo.length; if (!unread) { if (left.length) forget(); return; }
  reading = (async () => {
    for (const f of todo) {
      let st = '', pages = [], kept = '';
      try { const at = place(f); st = stamp(at); const x = await pdfText(at); kept = x.kept; pages = pagesOf(x.text); } catch (e) { log('no text from a PDF: ' + String(e.message).split('\n')[0].slice(0, 200)); }
      pdfs.set(f, { st, pages, kept }); unread--;
    }
  })().finally(() => { reading = null; unread = 0; forget(); });
}
// Every word on one page, in any order; the words as you typed them, side by side, come first. One row for a PDF: its best page, and on how many it is.
function findPdfs(words) {
  readPdfs();
  const w = (Array.isArray(words) ? words : []).slice(0, 12).map((x) => fold(String(x).slice(0, 80))).filter(Boolean), q = w.join(' '), hits = []; if (q.length < 3) return { hits, left: 0 };
  const at = (p, x) => { const i = p.f.indexOf(x), y = x.replace(/-/g, ''); return i >= 0 || !y || y === x ? [i, x.length] : [p.f.indexOf(y), y.length]; };   // low-thrust may have lost its hyphen at the end of a line
  for (const [f, d] of pdfs) {
    let best = null, n = 0;
    d.pages.forEach((p, i) => { if (!w.every((x) => at(p, x)[0] >= 0)) return; n++; const whole = at(p, q)[0] >= 0; if (!best || (whole && !best.whole)) best = { p, page: i + 1, whole }; });
    if (!best) continue;
    const [i, len] = at(best.p, best.whole ? q : w.reduce((a, b) => (b.length > a.length ? b : a))), t = best.p.t, from = Math.max(0, i - 40);
    hits.push({ f, page: best.page, n, whole: best.whole, text: [(from ? '…' : '') + t.slice(from, i), t.slice(i, i + len), t.slice(i + len, i + len + 90) + '…'] });
  }
  return { hits: hits.sort((a, b) => b.whole - a.whole || b.n - a.n).slice(0, 5), left: unread };
}

/* ================= the server ================= */
const noFile = () => fail(404, 'That file isn’t in the folder anymore.');
// Only these folders, and no name that means something else to Windows (a:b, con, a dot or space at the end) or to git.
function place(p) {
  const parts = String(p).split('/');
  if (!/^(files|sims|mail)$/.test(parts[0]) || parts.length < 2 || parts.some((s) => !s || /^\.|[\\:*?"<>|\x00-\x1f]|[. ]$|^(con|prn|aux|nul|com\d|lpt\d)(\.|$)/i.test(s))) throw noFile();
  const f = path.join(DATA, ...parts); let up = f; while (!fs.existsSync(up)) up = path.dirname(up);
  if (/^(\.\.|\w:|\\)/.test(path.relative(fs.realpathSync(DATA), fs.realpathSync(up)))) throw noFile();   // a link that leads out of the folder, or to another drive
  return f;
}
const OPENS = /\.(pdf|png|jpe?g|gif|webp|avif|bmp|tiff?|heic|docx|pptx|xlsx|txt|md|csv|tsv|tex|bib|mp[34]|mov|m4a|wav)$/i;   // never a program, a script, a web page or a document that can carry one
// Open a file or folder in the laptop's own program. For Windows' shell the path is in quotes, and place() lets no quote through.
function openHere(f) {
  const env = Object.assign({}, process.env, { POLARIS_OPEN: f }), o = { env, windowsHide: true, windowsVerbatimArguments: true, stdio: 'ignore', detached: !WIN };
  const p = WIN ? cp.spawn(path.join(SYS, 'cmd.exe'), ['/d', '/s', '/c', 'start "" "%POLARIS_OPEN%"'], o) : cp.spawn(process.platform === 'darwin' ? 'open' : 'xdg-open', [f], o);
  p.on('error', (e) => log('can’t open ' + f + ': ' + e.message)); p.unref();
}
// The folder of a project, anywhere on this computer. The page says only which project; the owner picks its folder in Windows' own window, once. Which belongs to
// which stays in .git/polaris/folders.json, so neither the phone nor GitHub hears of it. One that has moved is asked for again.
const FOLDERS = path.join(OWN, 'folders.json'), isDir = (f) => { try { return fs.statSync(f).isDirectory(); } catch (e) { return false; } }; let dirs = Object.create(null), picking = false;
const PICK = `Add-Type -AssemblyName System.Windows.Forms
$w = New-Object Windows.Forms.Form -Property @{ TopMost = $true; ShowInTaskbar = $false; FormBorderStyle = 'None'; Opacity = 0; StartPosition = 'CenterScreen' }
$w.Show(); $w.Activate(); $f = ''
try {   # the window every program shows for opening a file, told to take folders
  $b = [Reflection.BindingFlags]'NonPublic,Public,Instance'; $k = [Windows.Forms.FileDialog]; $n = 'System.Windows.Forms.FileDialogNative+'; $i = $k.Assembly.GetType($n + 'IFileDialog')
  $d = New-Object Windows.Forms.OpenFileDialog -Property @{ Title = $env:PL_TITLE; InitialDirectory = $env:PL_FROM }
  $v = [Windows.Forms.OpenFileDialog].GetMethod('CreateVistaDialog', $b).Invoke($d, $null); $null = $k.GetMethod('OnBeforeVistaDialog', $b).Invoke($d, @($v))
  $null = $i.GetMethod('SetOptions').Invoke($v, @([Enum]::ToObject($k.Assembly.GetType($n + 'FOS'), [int]$k.GetMethod('GetOptions', $b).Invoke($d, $null) -bor 0x60)))
  if ($i.GetMethod('Show').Invoke($v, @($w.Handle)) -eq 0) {
    $r = @($null); $null = $i.GetMethod('GetResult').Invoke($v, $r); $m = $k.Assembly.GetType($n + 'IShellItem').GetMethod('GetDisplayName')
    $a = @([Enum]::ToObject($m.GetParameters()[0].ParameterType, 0x80058000L), $null); $null = $m.Invoke($r[0], $a); $f = $a[1]
  }
} catch {   # a Windows without those parts: the older, plainer window
  $d = New-Object Windows.Forms.FolderBrowserDialog -Property @{ Description = $env:PL_TITLE; SelectedPath = $env:PL_FROM }; if ($d.ShowDialog($w) -eq 'OK') { $f = $d.SelectedPath }
}
[Console]::Out.Write([Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($f)))`;
function pickDir(title, from) {   // '': closed without picking
  while (from && !isDir(from)) { const up = path.dirname(from); from = up === from ? '' : up; }
  return new Promise((ok, no) => {
    const a = [], p = cp.spawn(POWER, ['-NoProfile', '-NonInteractive', '-Command', PICK], { env: Object.assign({}, process.env, { PL_TITLE: title, PL_FROM: from }), windowsHide: true, timeout: 570000 });   // the page waits 10 minutes
    p.stdout.on('data', (d) => a.push(d)); p.on('error', no); p.on('close', () => ok(Buffer.from(Buffer.concat(a).toString(), 'base64').toString()));
  });
}
async function projectDir(j) {
  const p = (JSON.parse(board.buf).projects || []).find((x) => x.id === j.id), was = p && dirs[p.id]; if (!p) throw fail(404, 'That project isn’t in the folder yet. Try again in a moment.');
  if (was && !j.pick && isDir(was)) { openHere(was.replace(/[\\/]*$/, path.sep)); return { dirs }; }   // the mark at its end: a folder, never a program of that name next to it
  if (!WIN) throw fail(501, 'Picking a folder works on Windows only.');
  if (picking) throw fail(409, 'The window for picking a folder is open already. It may be behind this one.');
  picking = true; let f; try { f = await pickDir('Folder for “' + String(p.name).slice(0, 80) + '”', was || Object.values(dirs).map((x) => path.dirname(x)).pop() || ''); } finally { picking = false; }
  if (f && !isDir(f)) throw fail(404, 'That isn’t a folder on this laptop.');
  if (f) { delete dirs[p.id]; dirs[p.id] = f; await write(FOLDERS, JSON.stringify(dirs, null, 1)); }
  return { dirs, picked: !!f };
}
const info = () => ({ state: S.state, why: S.why || page.why, at: S.at, app: thePage().sha, v: board.v, news, clash: when(CLASH), folder: DATA, repo: REPO, edit, dirs: WIN ? dirs : undefined });
const looked = async () => { const ok = await line(settled); return Object.assign(info(), ok ? {} : { stuck: busy().message }); };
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
    if (get && !what[1]) return u.searchParams.has('look') ? looked() : info();
    if (req.method !== 'POST') throw fail(405, 'Not that way.');
    const j = await body(req);
    if (what[1] === 'open') { if (!OPENS.test(j.path)) throw fail(415, 'That kind of file opens in Polaris.'); const f = place(j.path); if (!fs.existsSync(f)) throw noFile(); openHere(f); return {}; }
    if (what[1] === 'find') return findPdfs(j.words);
    if (what[1] === 'dir') return projectDir(j);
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
  const f = place(m[2]), old = fs.existsSync(f) && fs.statSync(f).isFile() ? fs.readFileSync(f) : null; if (!put && !old) throw noFile();
  if (get) return /raw/.test(req.headers.accept) ? old : Object.assign(as(old), { encoding: 'base64', content: old.toString('base64') });
  if (!put && req.method !== 'DELETE') throw fail(405, 'Not that way.'); if (m[2].startsWith('mail/')) throw fail(403, 'Polaris only reads the mail folder.');
  const j = await body(req); if (old && j.sha !== sha1(old)) throw fail(409, 'That file changed in the folder.');
  if (put) { const b = Buffer.from(String(j.content), 'base64'); fs.mkdirSync(path.dirname(f), { recursive: true }); await write(f, b); removed.delete(m[2]); changed(); return { content: as(b) }; }
  removed.add(m[2]); drop(f); changed(); return { content: null };
}
const SHELL = { '/sw.js': 'text/javascript', '/manifest.webmanifest': 'application/manifest+json', '/icon-192.png': 'image/png', '/icon-512.png': 'image/png', '/icon-maskable-512.png': 'image/png' };   // public files; the board is never in them
const LOCKED = '<!DOCTYPE html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Polaris</title><body style="margin:0;min-height:100vh;display:grid;place-content:center;gap:14px;padding:24px;text-align:center;background:#090c1a;color:#eee7d9;font:16px/1.5 system-ui"><b>This window has no pass to Polaris.</b><span>' + OPEN + '<br>Nothing you wrote is lost.</span><a href="/" style="color:#abb6f3">Try again</a>';
const equal = (a, b) => { const x = Buffer.from(String(a)), y = Buffer.from(b); return x.length === y.length && crypto.timingSafeEqual(x, y); };
async function answer(req, res) {
  if (!ready) return req.socket.destroy();   // starting or stopping: the page tries again by itself
  const send = (status, b, type, more) => { res.writeHead(status, Object.assign({ 'Content-Type': type || 'application/json', 'Cache-Control': 'no-cache', 'X-Content-Type-Options': 'nosniff', 'X-Frame-Options': 'DENY', 'Content-Security-Policy': "frame-ancestors 'none'", 'Cross-Origin-Resource-Policy': 'same-origin', 'Cross-Origin-Opener-Policy': 'same-origin', 'Referrer-Policy': 'no-referrer' }, more)); res.end(b); };
  const h = req.headers, u = new URL(req.url, SITE), go = req.method === 'GET' || req.method === 'HEAD', site = h['sec-fetch-site'], isApi = u.pathname.startsWith('/api/');
  if (h.host !== HERE) return go && !isApi && ['localhost', '127.0.0.1', '[::1]'].includes(String(h.host).replace(/:\d+$/, '')) ? send(302, '', 'text/plain', { Location: SITE }) : send(403, 'Not here.', 'text/plain');   // another website's name, pointed at this computer
  const pass = equal((/(?:^|; )polaris=(\w+)/.exec(h.cookie) || [])[1], PASS), cookie = { 'Set-Cookie': 'polaris=' + PASS + '; HttpOnly; SameSite=Strict; Path=/; Max-Age=31536000' };
  if ((u.pathname === '/api/in' || u.pathname === '/api/in/add') && req.method === 'GET') {   // --open sends the browser here with its code; the address keeps nothing of it
    const c = u.searchParams.get('code'), ok = codes.get(c) > Date.now(); codes.delete(c); return ok || pass ? send(302, '', 'text/plain', Object.assign({ Location: u.pathname.slice(7) || '/' }, cookie)) : send(403, LOCKED, 'text/html');
  }
  if (isApi) {
    const cli = !h.origin && !site && equal(h.authorization, 'Bearer ' + KEY);
    if (!cli && !(pass && site === 'same-origin' && (!h.origin || h.origin === SITE))) return send(403, JSON.stringify({ message: 'This window’s pass to Polaris has run out. ' + OPEN + ' What you change here is kept.' }));
    try { const x = await api(req, u, cli); return Buffer.isBuffer(x) ? send(200, x, 'application/octet-stream', { 'Content-Disposition': 'attachment' }) : send(200, JSON.stringify(x), '', { 'Cache-Control': 'no-store' }); }
    catch (e) { if (!e.status) log(e.stack || String(e)); return send(e.status || 500, JSON.stringify({ message: e.status ? e.message : 'Couldn’t save in the folder: ' + e.message })); }
  }
  if (!go) return send(405, '', 'text/plain');
  if (u.pathname === '/' || u.pathname === '/add' || u.pathname === '/index.html') return pass ? send(200, thePage().html, 'text/html; charset=utf-8', cookie) : send(403, LOCKED, 'text/html');
  const art = /^\/intro\/\w+\.webp$/.test(u.pathname) && path.join(__dirname, u.pathname);   // the intro's paintings
  if (art && fs.existsSync(art)) return send(200, fs.readFileSync(art), 'image/webp');
  return SHELL[u.pathname] ? send(200, fs.readFileSync(path.join(__dirname, u.pathname.slice(1))), SHELL[u.pathname]) : send(404, 'Not here.', 'text/plain');
}
const serve = (ip) => new Promise((ok, no) => {
  const s = http.createServer((req, res) => { answer(req, res).catch((e) => { log(e.stack || String(e)); if (!res.headersSent) res.writeHead(500); res.end(); }); });
  s.requestTimeout = 600000; s.on('error', no); s.listen(PORT, ip, ok);
});

/* ================= starting ================= */
const here = (it) => !!it && it.folder === DATA;   // is the Polaris that answered the one for this folder?
function ask(method, p, data, port = PORT) {   // null: nobody answers
  return new Promise((ok) => {
    const q = http.request({ host: '127.0.0.1', port, path: p, method, headers: { host: 'polaris.localhost:' + port, authorization: 'Bearer ' + readOr(path.join(OWN, 'key'), ''), 'content-type': 'application/json' }, timeout: method === 'GET' ? 15000 : 90000 }, (r) => { const a = []; r.on('data', (d) => a.push(d)); r.on('end', () => { try { ok(JSON.parse(Buffer.concat(a))); } catch (e) { ok({}); } }); });
    q.on('error', () => ok(null)); q.on('timeout', () => q.destroy()); q.end(data ? JSON.stringify(data) : '');
  });
}
function spawnSelf(...more) { cp.spawn(process.execPath, [__filename, '--port', PORT, '--data', DATA].concat(more), { detached: true, stdio: 'ignore', windowsHide: true, cwd: __dirname }).unref(); }
async function prepare() {
  if (!fs.existsSync(DATA)) throw fail(1, 'There’s no Polaris data folder at ' + DATA + '. Get it with: node polaris-laptop.js --install');
  if (!fs.existsSync(path.join(DATA, '.git', 'config'))) throw fail(1, DATA + ' isn’t a git clone, so it can’t reach GitHub.');
  fs.mkdirSync(OWN, { recursive: true }); const k = path.join(OWN, 'key'); if (!/^\w{48}$/.test(readOr(k, ''))) fs.writeFileSync(k, crypto.randomBytes(24).toString('hex'), { mode: 0o600 });
  KEY = readOr(k); PASS = crypto.createHmac('sha256', KEY).update('page').digest('hex');
  for (const f of fs.readdirSync(OWN)) if (f.startsWith('tmp-')) drop(path.join(OWN, f));   // left by a crash
  // bytes stay bytes (Windows' git likes to change line ends), no scripts and no links to elsewhere come alive, a commit is on the disk before it counts,
  // a new file stays where it was put, and a connection that goes silent ends after a minute
  set = ['core.autocrlf=false', 'core.longpaths=true', 'core.quotepath=off', 'core.symlinks=false', 'core.hooksPath=' + path.join(OWN, 'no-hooks'), 'core.fsync=committed,reference', 'commit.gpgsign=false', 'merge.directoryRenames=false', 'http.lowSpeedLimit=1', 'http.lowSpeedTime=60', 'gc.auto=0'].flatMap((x) => ['-c', x]).concat(who(DATA));
  const g = await git(DATA, ['version']), num = /(\d+)\.(\d+)/.exec(g.text); if (!num) throw fail(1, 'Git isn’t installed, or this window was opened before it was. ' + g.err);
  if (num[1] * 1000 + +num[2] < 2043) throw fail(1, 'Polaris needs Git 2.43 or newer; this is ' + num[0] + '. Update it with: git update-git-for-windows');
  const v = await git(DATA, ['config', '--get', 'remote.origin.url']);
  REPO = (/([\w.-]+\/[\w.-]+?)(?:\.git)?\/?$/.exec(v.text.replace(/\\/g, '/')) || [0, 'laptop/polaris-data'])[1];
  await git(DATA, ['config', 'core.autocrlf', 'false']);   // for a git command typed by hand in the folder
  thePage(); try { for (const [k, f] of Object.entries(JSON.parse(readOr(FOLDERS, '{}')))) if (typeof f === 'string' && path.isAbsolute(f)) dirs[k] = f; } catch (e) { log('folders.json can’t be read: ' + e.message); }
  const old = readOr(SEEN, '').split('\n').map((x) => /^([0-9a-f]{40}) (\d+) (\d+)( raw)?$/.exec(x)).filter(Boolean).slice(-1001), was = old.pop(), buf = (was && await blob(was[1])) || must(await git(DATA, ['show', 'HEAD:data.json'])).out;
  old.forEach((x, i) => remember(x[1], +x[2], +(old[i + 1] || was)[3], !!x[4])); fs.writeFileSync(SEEN, old.map((x) => x[0] + '\n').join('')); await now(buf, JSON.parse(buf), '');   // what is in the file now counts as an edit to it
}
// The port first: only one of us at a time touches the folder. false: Polaris is running here already.
async function claim() {
  const full = () => fail(1, 'Another program uses port ' + PORT + '. Give Polaris another one: node polaris-laptop.js --port ' + (PORT + 1));
  const was = +readOr(path.join(OWN, 'port'), 0); if (was && was !== PORT && here(await ask('GET', '/api/laptop', null, was))) throw fail(1, 'Polaris is running for this folder already, on port ' + was + '. Stop that one first: node polaris-laptop.js --stop');
  for (let i = 0; ; i++) {
    try { await serve('127.0.0.1'); break; }
    catch (e) {
      if (e.code !== 'EADDRINUSE') throw e;
      const it = await ask('GET', '/api/laptop'); if (here(it) && !has('--next')) return false;
      if (i > 50 || (it && !here(it))) throw full(); await wait(400);   // nobody answers: one that is leaving, or a --check at work
    }
  }
  await serve('::1').catch((e) => { if (e.code === 'EADDRINUSE') throw full(); });   // a computer without IPv6 is fine
  return true;
}
async function run() {
  if (!(await claim())) { console.log('Polaris is running already.'); process.exit(0); }
  await prepare(); fs.writeFileSync(path.join(OWN, 'port'), String(PORT)); ready = true;
  process.on('uncaughtException', (e) => log(e.stack || String(e))); process.on('unhandledRejection', (e) => log((e && e.stack) || String(e)));
  log('Polaris is running: ' + SITE + ' (board and files: ' + DATA + ')');
  let due = false; const see = () => { catchIt(); if (!due) { due = true; line(() => { due = false; return look(); }).catch((e) => log(e.stack)); } };
  try { fs.watch(DATA, (e, f) => { if (f === 'data.json') see(); }).on('error', () => {}); } catch (e) {}   // at once, so when two programs write it right after each other both count
  for (const d of ['files', 'sims', 'mail']) { try { fs.watch(path.join(DATA, d), { recursive: true }, (e, f) => { if (f && !JUNK.test(String(f).replace(/\\/g, '/'))) changed(); }).on('error', () => {}); } catch (e) {} }   // a PDF you marked up goes up by itself
  const tick = () => {
    see(); const t = Date.now(); if (!syncing && t - tried > (t - pageAt < 90000 ? 60000 : 300000)) sync();
    if (t - asked > (t - pageAt < 90000 ? 60000 : 300000)) { asked = t; update().catch(() => {}); }   // what stops it is said when the button is pressed
    if (t - hourly > 3600000) {
      hourly = t;
      if ([...seen.keys()].filter((x) => fs.existsSync(loose(x))).length > 300) git(DATA, ['-c', 'gc.pruneExpire=4.days.ago', 'gc', '-q']);   // 300 versions take 50 MB; packed together, next to nothing
    }
  };
  tick(); setInterval(tick, 2000); setTimeout(readPdfs, 5000);
}

/* ================= the laptop ================= */
function browser(url) {
  const E = process.env, at = WIN && [[E.ProgramFiles, 'Google\\Chrome\\Application\\chrome.exe'], [E['ProgramFiles(x86)'], 'Google\\Chrome\\Application\\chrome.exe'], [E.LocalAppData, 'Google\\Chrome\\Application\\chrome.exe'], [E['ProgramFiles(x86)'], 'Microsoft\\Edge\\Application\\msedge.exe'], [E.ProgramFiles, 'Microsoft\\Edge\\Application\\msedge.exe']]
    .map((x) => path.join(x[0] || SYS, x[1])).find((f) => fs.existsSync(f));
  if (at) cp.spawn(at, ['--app=' + url], { detached: true, stdio: 'ignore' }).unref(); else openHere(url);   // --app: a window of its own, without the browser's bars (and no windowsHide: that would hide it)
}
// Windows lets no program put itself in front, and after a shortcut key the taskbar is: what you typed next would land in the Start menu. So a few lines for
// PowerShell bring the window up, by its title; a Polaris that is open comes up again instead of a second one ("here"). The program you were in goes to the
// front for a moment first: Windows goes back to that one when the small window closes. Where such lines aren't allowed, a simpler way does most of it.
const FRONT = `try {
Add-Type -TypeDefinition @'
using System; using System.Threading; using System.Runtime.InteropServices;
public static class Front {
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern IntPtr FindWindow(string kind, string title);
  [DllImport("user32.dll")] static extern IntPtr GetTopWindow(IntPtr all);
  [DllImport("user32.dll")] static extern IntPtr GetWindow(IntPtr h, uint next);
  [DllImport("user32.dll")] static extern int GetWindowLong(IntPtr h, int what);
  [DllImport("user32.dll")] static extern int GetWindowTextLength(IntPtr h);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] static extern bool IsIconic(IntPtr h);
  [DllImport("user32.dll")] static extern bool ShowWindow(IntPtr h, int how);
  [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] static extern void keybd_event(byte key, byte scan, uint what, UIntPtr more);
  [DllImport("dwmapi.dll")] static extern int DwmGetWindowAttribute(IntPtr h, int what, out int value, int size);
  // a program's own window: on the screen, with a title, not hidden, always on top or a tool
  static bool Normal(IntPtr h) { int hidden = 0; DwmGetWindowAttribute(h, 14, out hidden, 4); return hidden == 0 && IsWindowVisible(h) && !IsIconic(h) && GetWindowTextLength(h) > 0 && (GetWindowLong(h, -20) & 0x08000088) == 0; }
  // whoever sent the last key may put a window in front: F24 is let go of, a key no keyboard has
  static void Up(IntPtr h, int tries) { for (; tries > 0 && GetForegroundWindow() != h; tries--) { keybd_event(0x87, 0, 2, UIntPtr.Zero); SetForegroundWindow(h); Thread.Sleep(10); } }
  public static void Go(string title, bool add) {
    IntPtr none = IntPtr.Zero, h = add ? none : FindWindow("Chrome_WidgetWin_1", title), was = none;
    Console.Out.WriteLine(h == none ? "none" : "here");
    for (int i = 0; i < 400 && h == none; i++) { Thread.Sleep(20); h = FindWindow("Chrome_WidgetWin_1", title); }
    if (h == none) return;
    if (IsIconic(h)) ShowWindow(h, 9);
    if (add) was = GetTopWindow(none);
    for (int i = 0; i < 5000 && was != none && (was == h || !Normal(was)); i++) was = GetWindow(was, 2);
    if (was != none) Up(was, 5);
    Up(h, 50);
  }
}
'@
[Front]::Go($env:PL_TITLE, [bool]$env:PL_ADD)
} catch { [Console]::Out.WriteLine('none'); $w = New-Object -ComObject WScript.Shell; for ($i = 0; $i -lt 200 -and -not $w.AppActivate($env:PL_TITLE); $i++) { Start-Sleep -Milliseconds 40 } }`;
async function open(add) {   // the small window has a path of its own: a browser remembers an app window's size and place by that
  for (let i = 0; !here(await ask('GET', '/api/laptop')); i++) { if (!i) spawnSelf(); if (i > 100) throw fail(1, 'Polaris didn’t start. See why with: node polaris-laptop.js'); await wait(250); }
  const url = SITE + '/api/in' + (add ? '/add' : '') + '?code=' + (await ask('POST', '/api/laptop/code', {})).code + (add ? '#add' : ''); let gone = false; const go = () => { if (!gone) { gone = true; browser(url); } };
  if (add || !WIN) go(); if (!WIN) return;
  await new Promise((ok) => {
    const p = cp.spawn(POWER, ['-NoProfile', '-NonInteractive', '-Command', FRONT], { env: Object.assign({}, process.env, { PL_TITLE: add ? 'Add to Polaris' : TITLE, PL_ADD: add ? '1' : '' }), windowsHide: true });
    let said = ''; const none = () => { if (!/here/.test(said)) go(); };
    p.stdout.on('data', (d) => { said += d; if (/\n/.test(said)) none(); }); p.on('error', () => { go(); ok(); }); p.on('close', () => { none(); ok(); });   // without PowerShell it opens all the same
  });
}
async function check() {
  const look = () => ask('GET', '/api/laptop?look=1'); let it = await look(), mine = false;
  if (!here(it)) {   // it isn't running, so this does the work itself, once
    if ((mine = await claim())) { await prepare(); it = await looked(); } else it = await look();
  }
  if (it.stuck) throw fail(1, it.stuck);
  for (let i = 0; i < 8 && it.state === 'saving'; i++) { if (i) await wait(1000); if (mine) { await sync(); it = info(); } else it = (await ask('POST', '/api/laptop/sync', {})) || it; }
  const e = it.edit && Date.now() - it.edit.at < 300000 ? it.edit : null;
  if (e && e.why) throw fail(1, e.why + '\nThe last good board is back in place.' + (e.kept ? ' Your version: ' + e.kept : ''));
  if (e && e.gone.length) throw fail(1, 'Polaris took your edit. It will not keep these parts as written (see section 4 of the handbook):' + e.gone.slice(0, 20).map((x) => '\n  ' + x).join(''));
  console.log((e ? { taken: 'Polaris took your edit and keeps all of it.', merged: 'Polaris took your edit and joined it with what was saved meanwhile.', whole: 'Polaris took that saved board as it is. The one it replaced is in .git/polaris/set-aside.' }[e.how] : 'The board had no edit in the last five minutes.') +
    (it.state === 'ok' ? ' GitHub has it all.' : ' GitHub doesn’t have it yet: ' + (it.why || 'it’s on its way.')) + (it.state === 'ok' && it.why ? ' ' + it.why : ''));
  process.exit();
}
const LINKS = () => { const m = path.join(process.env.APPDATA, 'Microsoft', 'Windows', 'Start Menu', 'Programs'); return { PL_OPEN: path.join(m, 'Polaris.lnk'), PL_ADD: path.join(m, 'Add to Polaris.lnk'), PL_START: path.join(m, 'Startup', 'Polaris.lnk') }; };
async function stopIt() { for (let i = 0; i < 40 && here(await ask('GET', '/api/laptop')); i++) { if (!i) await ask('POST', '/api/laptop/stop', {}); await wait(250); } }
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
  cp.spawn(con, ['--headless', process.execPath, '-e', 'fs.writeFileSync(process.argv[1],``)', ok], { windowsHide: true }).on('error', () => {});   // it wants pipes, and no " inside the code
  for (let i = 0; i < 40 && !fs.existsSync(ok); i++) await wait(100);
  const quiet = fs.existsSync(ok), args = (quiet ? '--headless "' + process.execPath + '" ' : '') + '"' + __filename + '" --data "' + DATA + '" --port ' + PORT;
  // every account on a computer may change what is in a folder right under C:. These two are for you, Windows and its administrators only
  const lock = "$me = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value; foreach ($d in $env:PL_DIR, $env:PL_DATA) { $null = & $env:PL_ACL $d /inheritance:r /grant:r ('*' + $me + ':(OI)(CI)F') '*S-1-5-18:(OI)(CI)F' '*S-1-5-32-544:(OI)(CI)F' }; ";
  const env = Object.assign({}, process.env, LINKS(), { PL_ACL: path.join(SYS, 'icacls.exe'), PL_DATA: DATA, PL_RUN: quiet ? con : process.execPath, PL_ARGS: args, PL_DIR: __dirname, PL_ICON: ico + ',0' });
  const link = (file, more, hot, tip) => '$s = $w.CreateShortcut($env:' + file + "); $s.TargetPath = $env:PL_RUN; $s.Arguments = $env:PL_ARGS + '" + more + "'; $s.WorkingDirectory = $env:PL_DIR; $s.IconLocation = $env:PL_ICON; $s.WindowStyle = 7; $s.Description = '" + tip + "'; " + (hot ? "$s.Hotkey = '" + hot + "'; " : '') + '$s.Save(); ';
  const r = cp.spawnSync(POWER, ['-NoProfile', '-NonInteractive', '-Command', lock + "$ErrorActionPreference = 'Stop'; $w = New-Object -ComObject WScript.Shell; " + link('PL_OPEN', ' --open', 'CTRL+ALT+P', 'Polaris') + link('PL_ADD', ' --add', 'CTRL+ALT+A', 'Add something to Polaris') + link('PL_START', '', '', 'Keeps Polaris ready')], { env, encoding: 'utf8', windowsHide: true });
  if (r.status) throw fail(1, 'Windows didn’t take the shortcuts: ' + r.stderr);
  await open();
  console.log('Polaris is on this laptop.\n  Open it:        Start menu, Polaris, or Ctrl+Alt+P\n  Add something:  Ctrl+Alt+A, in any program\n  Board and files: ' + DATA + '\nIt starts by itself when you sign in. If a shortcut key does nothing yet, sign out and in once.');
}
async function uninstall() {   // without the key every pass handed out so far is worthless
  if (WIN) Object.values(LINKS()).forEach((f) => drop(f)); await stopIt(); drop(path.join(OWN, 'key'));
  console.log('Polaris no longer starts by itself. Your board and files stay in ' + DATA + ' and on GitHub.');
}

(has('--check') ? check : has('--open') ? open : has('--add') ? () => open(true) : has('--install') ? install : has('--uninstall') ? uninstall : has('--stop') ? stopIt : run)()
  .catch((e) => {
    const why = e.kind || e.status ? e.message : e.stack || String(e); console.error(why); if (fs.existsSync(OWN)) log(why);
    if (WIN && (has('--open') || has('--add'))) { const f = path.join(os.tmpdir(), 'Polaris.txt'); fs.writeFileSync(f, 'Polaris couldn’t start.\r\n\r\n' + why); openHere(f); }   // started from the Start menu, there is no other place to say it
    process.exit(1);
  });
