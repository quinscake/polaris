#!/usr/bin/env node
// Save finished work to main, in one step, while other chats, devices and the morning Action are saving too.
//   node polaris-save.js "What changed, in plain words" [new file ...]          in a clone of the app repo
//   node ../polaris/polaris-save.js "Polaris: what changed" [new file ...]      in a clone of the data repo
// 1. Checks: no private word, sentence from the board or token goes public, every .json file reads, the live Polaris keeps every field of an edited
//    data.json, and the app's own tests pass (once per version of the code, so a second run is quick).
// 2. Commits your edits. A new file goes along only if you name it, so a stray screenshot or copy of the board can't slip out.
// 3. Brings in what others saved meanwhile, under yours. data.json is merged item by item with the app's own merge3().
// 4. Pushes. If someone was faster it waits a random moment and goes back to 3. It never force-pushes.
// It stops only for something you have to decide, and says what. Fix that and run the same command again.
// Options: --words FILE (the private word list; found by itself in a polaris-data clone next to this one),
//          --words-ok (you looked: every word it found is harmless), --smaller-ok (data.json is meant to lose that much).
// Test of this script: node polaris-save.js --test
'use strict';
const fs = require('fs'), os = require('os'), path = require('path'), cp = require('child_process'), crypto = require('crypto');
const APP = path.join(__dirname, 'index.html');
const stop = (m) => { console.error('\nNot saved: ' + m); process.exit(1); };
const run = (cmd, args, opt) => cp.spawnSync(cmd, args, Object.assign({ encoding: 'utf8', maxBuffer: 1 << 28, windowsHide: true }, opt));   // windowsHide: on the laptop Polaris runs without a window, and git would open one
const read = (f) => fs.readFileSync(f, 'utf8');
const pretty = (b) => JSON.stringify(b, null, 2) + '\n';
// Windows looks for a program in the folder it works in before anywhere else, and a clone holds whatever GitHub sent. So: git by its full path.
const GIT = process.platform !== 'win32' ? 'git' : (process.env.PATH || '').split(';').map((d) => path.join(d.replace(/"/g, ''), 'git.exe')).find((f) => path.isAbsolute(f) && fs.existsSync(f)) || 'C:\\Program Files\\Git\\cmd\\git.exe';
// A computer where git was never told a name: the commits carry the GitHub account's.
function who(dir) {
  const get = (k) => run(GIT, ['-C', dir, 'config', k]).stdout.trim(), name = (/([\w.-]+)[\\/][\w.-]+$/.exec(get('remote.origin.url').replace(/[\\/]$/, '')) || [0, 'polaris'])[1];
  return get('user.email') ? [] : ['-c', 'user.name=' + name, '-c', 'user.email=' + name + '@users.noreply.github.com'];
}

// The app's own code, without starting it: how a board is cleaned (normalize) and how two are merged (merge3).
function loadApp(html) {
  const js = /<script id="app-script">([\s\S]*?)<\/script>/.exec(html || read(APP))[1], no = () => {}, shop = { getItem: () => null, setItem: no, removeItem: no };
  return new Function('window', 'document', 'localStorage', 'sessionStorage', 'history', 'location', 'navigator',
    'return ' + js.slice(js.indexOf('(function'), js.lastIndexOf('  start();')) + 'return { normalize: normalize, merge3: merge3, v: BOARD_V }; })();')(
    { addEventListener: no }, { addEventListener: no }, shop, shop, {}, { hash: '', hostname: '' }, {});
}
// The Polaris that is live, not this folder's: a field only an unsaved version knows would be dropped by the devices that are open.
function liveApp() {
  run(GIT, ['-C', __dirname, 'fetch', '-q', 'origin', '+main:refs/remotes/origin/main']);
  return loadApp(run(GIT, ['-C', __dirname, 'show', 'origin/main:index.html']).stdout);
}
// main: what is saved already; mine: the edit going on top. Where both changed the same value, mine wins, as in the app.
// P: the app, if it's loaded already; count.n: how many values both had changed.
function mergeBoards(base, mine, main, P, count) {
  const rev = Math.max(mine.rev || 0, main.rev || 0) + 1, v = Math.max(mine.v || 0, main.v || 0);
  mine.rev = main.rev = base.rev; mine.v = main.v = base.v;
  return Object.assign((P || loadApp()).merge3(base, mine, main, count || { n: 0 }), { rev, v });
}
// What the app would drop or change in a board: a mistyped field, a text over its limit. (A moment's date follows the clock it's read on.)
function lost(a, b, at, out) {
  if (Array.isArray(a) && Array.isArray(b)) {
    const ids = a.every((x) => x && x.id), by = new Map(ids ? b.map((x) => [x.id, x]) : []);
    if (!ids && a.length !== b.length) out.push(at + ': ' + a.length + ' became ' + b.length);
    a.forEach((x, i) => { const y = ids ? by.get(x.id) : b[i], w = at + '[' + (ids ? x.id : i) + ']'; if (y === undefined) out.push(w + ' is dropped'); else lost(x, y, w, out); });
  } else if (a && b && typeof a === 'object' && typeof b === 'object') {
    for (const k of Object.keys(a)) {
      if ((!at && /^(v|rev)$/.test(k)) || (a.at && /^(date|time)$/.test(k)) || (a.deadlineAt && k === 'deadline')) continue;
      if (k in b) lost(a[k], b[k], at + '.' + k, out); else if (a[k]) out.push(at + '.' + k + ' is dropped');
    }
  } else if (a !== b) out.push(at + ' becomes ' + String(JSON.stringify(b)).slice(0, 80));
  return out;
}
// The parts of index.html that decide what a board may hold. When they change, BOARD_V goes up, so an older open Polaris reloads
// itself instead of saving over a field it doesn't know.
function fields(h) {
  const cut = (from, to) => { const i = h.indexOf(from); return i < 0 ? '' : h.slice(i, h.indexOf(to, i)); };
  return ['normalize', 'normThesis', 'normApply', 'normTree', 'normLinks', 'thRefNorm'].map((n) => cut('  function ' + n + '(', '\n  }\n'))
    .concat(cut('  var COMPASS_STAGES =', '\n  ];'), cut('  var TH_TOOLS =', '\n  };'), cut('  var TH_PENS =', '\n'), cut('  var PCT_STEPS =', '\n')).join('\n');
}
// If `differs` and the number behind `re` wasn't raised since main, raise it. Returns the text, changed or not.
function raise(mine, main, re, differs) {
  const n = (t) => +(re.exec(t) || [0, 0, 0])[2];
  return differs(mine) !== differs(main) && n(mine) <= n(main) ? mine.replace(re, (m, a) => a + (n(main) + 1)) : mine;
}
const BOARD = /(var BOARD_V = )(\d+)/, CACHE = /(const CACHE = 'polaris-v)(\d+)/;
const TOKEN = /github_pat_\w{20,}|gh[pousr]_\w{30,}|AKIA[0-9A-Z]{16}|AIza[\w-]{30,}|\bsk-(ant|proj)-[\w-]{20,}|\bsk-[A-Za-z0-9]{32,}|xox[abpr]-[\w-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY/;
function badWords(text, words) {   // each hit with the words around it
  return words.map((w) => { const m = new RegExp('(?:^|[^\\p{L}\\p{N}_])(' + w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')(?=$|[^\\p{L}\\p{N}_])', 'iu').exec(text); return m && w + ' in: …' + text.slice(Math.max(0, m.index - 50), m.index + 60).replace(/\s+/g, ' ') + '…'; }).filter(Boolean);
}
// The board's own sentences (a title, a line of a note), three words or more, to find one that was copied into a public file.
function phrases(x) {
  if (typeof x === 'string') return x.split('\n').map((s) => s.trim()).filter((s) => s.length > 15 && /\S\s+\S+\s+\S/.test(s));
  return x && typeof x === 'object' ? Object.values(x).flatMap(phrases) : [];
}

function save(argv) {
  const flag = (n) => { const i = argv.indexOf(n); return i >= 0 && !!argv.splice(i, 1); };
  const wi = argv.indexOf('--words'), wordFile = wi >= 0 ? path.resolve(argv.splice(wi, 2)[1] || '') : '';
  const wordsOk = flag('--words-ok'), smallerOk = flag('--smaller-ok'), msg = argv.shift(), files = argv.map((f) => path.resolve(f));
  if (!msg || msg[0] === '-') stop('say what changed: node polaris-save.js "What changed" [new file ...]');
  process.chdir(run(GIT, ['rev-parse', '--show-toplevel']).stdout.trim() || stop('this folder isn’t a git clone.'));
  const isApp = fs.existsSync('polaris-save.js'), isData = !isApp && fs.existsSync('data.json');
  if (!isApp && !isData) stop('this is neither the app repo nor the data repo.');
  const attrs = path.join(os.tmpdir(), 'polaris-attributes'); fs.writeFileSync(attrs, 'data.json merge=polaris\n');
  // a connection that goes silent ends after a minute
  const me = who('.'), git = (...a) => run(GIT, me.concat('-c', 'http.lowSpeedLimit=1', '-c', 'http.lowSpeedTime=60', '-c', 'core.attributesFile=' + attrs, '-c', 'merge.polaris.driver=' + ('"' + process.execPath + '" "' + __filename + '" --merge %O %A %B').replace(/\\/g, '/'), a));   // git starts it in its own shell, which wants / in a Windows path
  const ok = (...a) => {
    for (let i = 0; ; i++) {
      const r = git(...a); if (!r.status) return r.stdout;
      if (i > 20 || !/index\.lock/.test(r.stderr)) stop('git ' + a.join(' ') + '\n' + r.stderr);
      pause(0.3);   // another git is at work in this folder
    }
  };
  const main = (f) => { const r = git('show', 'origin/main:' + f); return r.status ? '' : r.stdout; };
  const fetch = () => { for (let i = 0; i < 4; i++) { if (!git('fetch', '-q', 'origin', '+main:refs/remotes/origin/main').status) return; pause(3); } stop('GitHub can’t be reached.'); };
  const pause = (s) => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, s * 1000);
  const write = (f, t) => { if (t !== read(f)) { fs.writeFileSync(f, t); return true; } };
  const midway = () => ['rebase-merge', 'rebase-apply'].some((d) => fs.existsSync(ok('rev-parse', '--git-path', d).trim()));
  const both = () => ok('diff', '--name-only', '--diff-filter=U').trim();
  // The rebase stopped: others changed the same lines, or a program wrote in this folder meanwhile. Then the folder goes back to how it was, with that in it.
  const clash = () => {
    if (both()) stop('others changed the same lines. Fix these files, keeping both sides’ work, then git add them and run this again:\n' + both());
    const late = ok('diff', '--name-only', '-z', 'HEAD').split('\0').filter((f) => f && fs.existsSync(f)).map((f) => [f, fs.readFileSync(f)]);
    if (midway()) { git('rebase', '--abort'); late.forEach((x) => fs.writeFileSync(x[0], x[1])); }
    stop('something else wrote in this folder meanwhile (' + late.map((x) => x[0]).join(', ') + '). Nothing is lost: look at it, then run this again.');
  };
  const laptop = isData && fs.existsSync(path.join('.git', 'polaris'));   // the folder Polaris works in on the laptop
  const stage = () => {
    ok('add', '-u'); if (files.length) ok(...['add', '--'].concat(files));
    const news = ok('ls-files', '-z', '--others', '--exclude-standard').split('\0').filter((f) => f && !(laptop && /^(files|sims|mail)\//.test(f)));   // those go up by themselves there
    if (news.length) stop('new files are saved only when you name them. Name these after the message, or move them out of this folder:\n' + news.join('\n'));
  };
  if (laptop && !midway()) {   // Polaris there takes the edit itself, joined with what a page saved meanwhile, and sends everything
    stage(); process.exit(cp.spawnSync(process.execPath, [path.join(__dirname, 'polaris-laptop.js'), '--data', process.cwd(), '--check'], { stdio: 'inherit', windowsHide: true }).status === 0 ? 0 : 1);
  }
  fetch();

  if (midway()) {   // you fixed a clash: carry on where it stopped
    if (both()) clash();
    ok('add', '-u'); if (git('-c', 'core.editor=true', 'rebase', '--continue').status) clash();
  } else {
    stage();
    const staged = ok('diff', '--cached', '--name-only', '--diff-filter=d').split('\n').filter(Boolean);
    for (const f of staged.filter((x) => /\.(json|webmanifest)$/.test(x))) { try { JSON.parse(read(f)); } catch (e) { stop(f + ' isn’t valid JSON: ' + e.message); } }
    if (isData && staged.includes('data.json')) {
      const P = liveApp(), b = JSON.parse(read('data.json')), was = JSON.parse(ok('show', 'HEAD:data.json')), J = (x) => JSON.parse(JSON.stringify(x)), size = (x) => JSON.stringify(x).length;
      if (Math.max(b.v, was.v) > P.v) stop('the board is newer than the Polaris next to this script. Pull that clone, then run this again.');
      const old = new Set(lost(was, J(P.normalize(J(was)) || {}), '', [])), gone = lost(b, J(P.normalize(J(b)) || {}), '', []).filter((x) => !old.has(x));
      if (gone.length) stop('the live Polaris would not keep these parts of data.json as written (is it a new field? Save the app first):\n  ' + gone.slice(0, 20).join('\n  '));
      if (size(b) < 0.7 * size(was) && !smallerOk) stop('data.json would lose ' + Math.round(100 - 100 * size(b) / size(was)) + '% of the board. If you mean it, add --smaller-ok.');
      b.rev = Math.max(b.rev || 0, (was.rev || 0) + 1); b.v = P.v; fs.writeFileSync('data.json', pretty(b)); ok('add', 'data.json');
    }
    if (ok('diff', '--cached', '--name-only').trim()) ok('commit', '-q', '-m', msg);
  }

  // what is about to go up: private words and tokens, then the app's tests
  const added = msg + '\n' + ok('diff', '-U0', 'origin/main...HEAD').split('\n').filter((l) => /^\+(?!\+\+ )/.test(l) || /^\+\+\+ b\//.test(l)).join('\n');
  if (TOKEN.test(added)) stop('there is a token or key in this change. Take it out, and revoke it if it was ever pushed.');
  if (isApp) {
    const list = wordFile || path.join(process.cwd(), '..', 'polaris-data', 'privacy-words.txt');
    if (!fs.existsSync(list)) stop('no private word list to check against. Clone polaris-data next to this repo, or give one with --words FILE.');
    const hits = badWords(added, read(list).split('\n').map((w) => w.replace(/#.*/, '').trim()).filter(Boolean));
    const board = path.join(path.dirname(list), 'data.json');
    if (fs.existsSync(board)) {
      const known = ['index.html'].concat(ok('diff', '--name-only', 'origin/main...HEAD').split('\n').filter(Boolean)).map(main).join('\n');   // public already
      hits.push(...phrases(JSON.parse(read(board))).filter((s) => added.includes(s) && !known.includes(s)).map((s) => 'from the board: ' + s.slice(0, 80)));
    }
    if (hits.length && !wordsOk) stop('private words in a public change:\n  ' + hits.join('\n  ') + '\nTake them out. If every one is harmless where it stands, add --words-ok.');
  }
  if (isApp && ok('diff', '--name-only', 'origin/main...HEAD', '--', 'polaris-save.js').trim() && run(process.execPath, [__filename, '--test']).status) stop('this command’s own test fails. See it with: node polaris-save.js --test');
  const TESTS = ['smoke', 'sync', 'feature', 'attack', 'laptop'], CODE = ['index.html', 'sw.js', 'polaris-laptop.js'].concat(TESTS.map((n) => 'polaris-' + n + '-test.py'));
  const mark = ok('rev-parse', '--git-path', 'polaris-tested').trim(), print = (list) => crypto.createHash('sha1').update(list.map(read).join('\0').replace(BOARD, '').replace(CACHE, '')).digest('hex');
  const test = (names) => {
    try { new Function(/<script id="app-script">([\s\S]*?)<\/script>/.exec(read('index.html'))[1]); } catch (e) { stop('the script in index.html doesn’t parse: ' + e.message); }
    console.log('Testing (' + names.join(', ') + ')…');   // side by side: about two minutes for all five
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'polaris-test-'));
    run(process.execPath, [__filename, '--run', dir].concat(names));
    const bad = names.filter((n) => !fs.existsSync(path.join(dir, n + '.ok')));
    if (bad.length) stop(bad.map((n) => 'the ' + n + ' test: ' + read(path.join(dir, n)).trim().slice(-2000)).join('\n'));
    fs.writeFileSync(mark, print(CODE));
  };
  const code = () => isApp && ok('diff', '--name-only', 'origin/main...HEAD', '--', ...CODE).trim();
  const fresh = () => !fs.existsSync(mark) || read(mark) !== print(CODE);
  if (code() && fresh()) test(TESTS);

  for (let i = 0, joined = false; i < 12; i++) {
    fetch();
    if (git('merge-base', '--is-ancestor', 'origin/main', 'HEAD').status) {
      if (git('rebase', '-q', 'origin/main').status) clash();
      joined = true;
    }
    const plain = ok('rev-parse', 'HEAD').trim();
    if (isApp) {
      const a = write('index.html', raise(read('index.html'), main('index.html'), BOARD, fields)), b = write('sw.js', raise(read('sw.js'), main('sw.js'), CACHE, (t) => t));
      if (a || b) { ok('add', 'index.html', 'sw.js'); ok('commit', '-q', '--amend', '--no-edit'); }
      if (joined && code() && fresh()) { console.log('others’ work came in: a quick look that both still work together'); test(['smoke', 'sync']); }
    }
    if (!ok('rev-list', 'origin/main..HEAD').trim()) { console.log('Nothing to save: main has it all.'); return; }
    const r = git('push', '-q', 'origin', 'HEAD:main');
    if (!r.status) { fetch(); console.log('Saved to main: ' + ok('log', '-1', '--format=%h %s').trim() + (isApp ? '\nLive in about a minute.' : '\nOpen devices pick it up within 30 seconds.')); return; }
    const tip = ok('rev-parse', 'origin/main'); fetch();
    if (tip === ok('rev-parse', 'origin/main') && i > 1) stop('GitHub refused the push:\n' + r.stderr);   // nobody was faster: something else is wrong
    ok('reset', '-q', '--hard', plain);   // without the raised numbers: the next round raises them past the newest ones
    pause(Math.random() * Math.min(20, 2 << i));
  }
  stop('others kept saving first, 12 times in a row. Your commit is safe in this clone: run this again in a moment.');
}

// The browser tests, side by side; each one's output goes to a file in dir, and a file ending in .ok says it passed.
function runTests(dir, names) {
  const env = Object.assign({}, process.env, { PYTHONUTF8: '1' });   // Windows would read the files in another alphabet
  fs.mkdirSync(dir, { recursive: true });
  const py = [['python3'], ['python'], ['py', '-3']].find((p) => !run(p[0], p.slice(1).concat('-c', 'import playwright')).status);
  for (const n of names) {
    const out = path.join(dir, n);
    if (!py) { fs.writeFileSync(out, 'the tests need Python with Playwright. Install Python, then run:\n  python -m pip install playwright\n  python -m playwright install chromium'); continue; }
    const f = fs.openSync(out, 'w');
    cp.spawn(py[0], py.slice(1).concat('-B', 'polaris-' + n + '-test.py', 'index.html'), { env, stdio: ['ignore', f, f], windowsHide: true }).on('close', (c) => { if (!c) fs.writeFileSync(out + '.ok', ''); });
  }
}

// A made-up app repo and data repo, several savers at once.
function selfTest() {
  const assert = require('assert'), dir = fs.mkdtempSync(path.join(os.tmpdir(), 'polaris-save-')), env = Object.assign({}, process.env, { GIT_AUTHOR_NAME: 'T', GIT_AUTHOR_EMAIL: 't@example.com', GIT_COMMITTER_NAME: 'T', GIT_COMMITTER_EMAIL: 't@example.com' });
  const shell = process.platform === 'win32' ? path.join(run(GIT, ['--exec-path']).stdout.trim(), '..', '..', '..', 'bin', 'sh.exe') : 'sh', home = dir.replace(/\\/g, '/');
  const sh = (cwd, cmd) => { const r = run(shell, ['-c', cmd], { cwd, env }); assert.strictEqual(r.status, 0, cmd + '\n' + r.stderr); return r.stdout; };
  fs.mkdirSync(path.join(dir, 'app')); for (const f of [__filename, APP]) fs.copyFileSync(f, path.join(dir, 'app', path.basename(f)));   // outside any clone, so this version counts as the live one
  const go = (cwd, ...a) => new Promise((done) => { const p = cp.spawn(process.execPath, [path.join(dir, 'app', path.basename(__filename))].concat(a), { cwd, env }); let o = ''; p.stdout.on('data', (d) => { o += d; }); p.stderr.on('data', (d) => { o += d; }); p.on('close', (c) => done({ c, o })); });
  const day = new Date().toISOString().slice(0, 10), T = (id) => ({ id, title: 'Task ' + id, url: '', day, created: 1, done: false, doneOn: null, time: null, doneAt: 0 });
  const P = loadApp(), board = JSON.parse(JSON.stringify(P.normalize({ rev: 7, note: 'one\ntwo', tasks: [T('a'), T('b')], projects: [] })));
  const clone = (n) => { sh(dir, 'git clone -q --depth 1 -c core.autocrlf=false "file://' + home.replace(/^(?=\w:)/, '/') + '/origin" ' + n + ' && git -C ' + n + ' config commit.gpgsign false'); return path.join(dir, n); };
  const at = (d) => path.join(d, 'data.json'), edit = (d, fn) => { const b = JSON.parse(read(at(d))); fn(b); fs.writeFileSync(at(d), pretty(b)); };
  sh(dir, 'git init -q --bare -b main origin && git clone -q origin seed 2>/dev/null && git -C seed config commit.gpgsign false && git -C seed checkout -q -b main');
  fs.writeFileSync(at(path.join(dir, 'seed')), pretty(board)); sh(path.join(dir, 'seed'), 'git add . && git commit -qm start && git push -q origin main');
  (async () => {
    const all = ['c1', 'c2', 'c3', 'c4', 'c5', 'c6'].map(clone);   // six chats start from the same board
    all.forEach((d, i) => edit(d, (b) => { b.tasks.push(T('new' + i)); if (i === 0) b.tasks[0].title = 'Renamed'; if (i === 1) b.tasks = b.tasks.filter((x) => x.id !== 'b'); if (i === 2) b.note = 'one\ntwo\nthree'; if (i === 3) b.note = 'zero\none\ntwo'; }));
    const r = await Promise.all(all.map((d, i) => go(d, 'Chat ' + i))); r.forEach((x) => assert.strictEqual(x.c, 0, x.o));
    const end = JSON.parse(sh(clone('check'), 'cat data.json')), ids = end.tasks.map((x) => x.id);
    assert.deepStrictEqual(ids.slice().sort(), ['a', 'new0', 'new1', 'new2', 'new3', 'new4', 'new5']); assert.strictEqual(end.tasks.find((x) => x.id === 'a').title, 'Renamed');
    assert.deepStrictEqual(end.note.split('\n').sort(), ['one', 'three', 'two', 'zero']); assert.ok(end.rev >= 13, 'rev ' + end.rev);
    const d = clone('d'); edit(d, (b) => { b.tasks[0].colour = 'red'; b.tasks.push({ id: 'x', title: 'y'.repeat(400), day }); });
    let x = await go(d, 'Bad shape'); assert.strictEqual(x.c, 1); assert.ok(/colour is dropped/.test(x.o) && /title becomes/.test(x.o), x.o);
    edit(d, (b) => { delete b.tasks[0].colour; b.tasks = []; b.note = ''; b.thesis = {}; }); x = await go(d, 'Oops'); assert.ok(x.c === 1 && /would lose|would not keep/.test(x.o), x.o);
    const n = clone('n'); fs.writeFileSync(path.join(n, 'shot.png'), 'x'); x = await go(n, 'New'); assert.ok(x.c === 1 && /shot\.png/.test(x.o), x.o);
    x = await go(n, 'New', 'shot.png'); assert.strictEqual(x.c, 0, x.o); assert.ok(/shot\.png/.test(sh(clone('n2'), 'ls')));
    // a program writes data.json while others' work comes in: nothing is lost, and the folder isn't left halfway
    const l = clone('l'), m = clone('m'), hook = path.join(l, '.git', 'hooks', 'post-checkout'); edit(m, (b) => { b.tasks.push(T('m')); }); x = await go(m, 'Meanwhile'); assert.strictEqual(x.c, 0, x.o);
    edit(l, (b) => { b.tasks.push(T('l')); }); fs.mkdirSync(path.dirname(hook), { recursive: true }); fs.writeFileSync(hook, '#!/bin/sh\nprintf " " >> data.json\n', { mode: 0o755 });
    x = await go(l, 'Mine'); assert.ok(x.c === 1 && /wrote in this folder meanwhile \(data\.json\)/.test(x.o), x.o); assert.ok(!fs.existsSync(path.join(l, '.git', 'rebase-merge')) && / $/.test(read(at(l))));
    fs.rmSync(hook); sh(l, 'git checkout -q -- data.json'); x = await go(l, 'Mine'); assert.strictEqual(x.c, 0, x.o); assert.deepStrictEqual(JSON.parse(sh(clone('l2'), 'cat data.json')).tasks.slice(-2).map((y) => y.id).sort(), ['l', 'm']);
    // on the laptop, Polaris there does the rest: this one only stages
    fs.writeFileSync(path.join(dir, 'app', 'polaris-laptop.js'), 'console.log("laptop", process.argv.slice(2).join(" ")); process.exit(+(process.env.LAPTOP || 0));');
    fs.mkdirSync(path.join(l, '.git', 'polaris')); fs.mkdirSync(path.join(l, 'files')); fs.writeFileSync(path.join(l, 'files', 'new one.txt'), 'x'); edit(l, (b) => { b.tasks.push(T('l3')); });
    x = await go(l, 'On the laptop'); assert.ok(x.c === 0 && /^laptop --data .*l --check\s*$/.test(x.o), x.o); assert.strictEqual(sh(l, 'git log -1 --format=%s && git diff --cached --name-only'), 'Mine\ndata.json\n');
    env.LAPTOP = '1'; x = await go(l, 'Refused there'); assert.strictEqual(x.c, 1, x.o);
    assert.strictEqual(raise("var BOARD_V = 3;\n  function normalize(\n new\n  }\n", "var BOARD_V = 3;\n  function normalize(\n old\n  }\n", BOARD, fields).slice(0, 16), 'var BOARD_V = 4;');
    assert.strictEqual(raise('var BOARD_V = 3; more', 'var BOARD_V = 3;', BOARD, fields), 'var BOARD_V = 3; more');
    assert.deepStrictEqual(badWords('A trip to Mars, marsh and more', ['mars', 'venus', 'arsh', 'mar']).map((x) => x.split(' ')[0]), ['mars']); assert.ok(TOKEN.test('x ghp_' + 'a1'.repeat(18)));
    assert.deepStrictEqual(phrases({ a: [{ t: 'Paper one' }, { t: 'short\n  A line of a private note' }], n: 3 }), ['A line of a private note']);
    assert.ok(fields(read(APP)).length > 15000, 'the parts of index.html that shape a board were not found');
    fs.rmSync(dir, { recursive: true }); console.log('PASS');
  })().catch((e) => { console.error('FAIL', e); process.exit(1); });
}

module.exports = { GIT, who, loadApp, mergeBoards, lost, pretty };
const args = process.argv.slice(2);
if (require.main !== module) { /* polaris-laptop.js uses the parts above */ }
else if (args[0] === '--merge') { const b = args.slice(1).map((f) => JSON.parse(read(f))); fs.writeFileSync(args[2], pretty(mergeBoards(b[0], b[2], b[1]))); }   // %O base, %A main, %B yours
else if (args[0] === '--run') runTests(args[1], args.slice(2));
else if (args[0] === '--test') selfTest();
else save(args);
