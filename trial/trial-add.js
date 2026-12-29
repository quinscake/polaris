// Polaris on a real Windows, with made-up data. Prints PASS or FAIL for each thing it tries.
const cp = require('child_process'), fs = require('fs'), path = require('path'), http = require('http'), T0 = Date.now();
const SRC = path.join(__dirname, '..'), ROOT = 'C:\\Trial [x] & Co', APP = path.join(ROOT, 'polaris'), DATA = path.join(ROOT, 'polaris-data'), HUB = SRC + '-data', wait = (ms) => new Promise((r) => setTimeout(r, ms));
const say = (...a) => console.log(((Date.now() - T0) / 1000).toFixed(1).padStart(6), ...a), ok = (name, good, more) => say((good ? 'PASS ' : 'FAIL ') + name + (more ? '  — ' + more : ''));
const run = (cmd, args, o) => { const r = cp.spawnSync(cmd, args, Object.assign({ encoding: 'utf8', timeout: 90000 }, o)); return { code: r.status, out: ((r.stdout || '') + (r.stderr || '')).trim(), err: r.error }; };
const ps = (script, more) => run('powershell.exe', ['-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-Command', "$OutputEncoding = [Console]::OutputEncoding = [Text.Encoding]::UTF8; " + script].concat(more || []));
const git = (where, ...a) => { const r = run('git', ['-C', where, '-c', 'user.name=t', '-c', 'user.email=t@t'].concat(a)); if (r.code) say('git ' + a.join(' ') + ': ' + r.out); return r.out; };
const key = () => { try { return fs.readFileSync(path.join(DATA, '.git', 'polaris', 'key'), 'utf8').trim(); } catch (e) { return ''; } }, HOST = 'polaris.localhost:7652';
const call = (method, p, body) => new Promise((ok2) => { const q = http.request({ host: '127.0.0.1', port: 7652, path: p, method, headers: { host: HOST, authorization: 'Bearer ' + key(), 'content-type': 'application/json' }, timeout: 60000 }, (r) => { let s = ''; r.on('data', (d) => (s += d)); r.on('end', () => { try { ok2({ status: r.statusCode, j: JSON.parse(s) }); } catch (e) { ok2({ status: r.statusCode, s }); } }); }); q.on('error', (e) => ok2({ status: 0, s: e.message })); q.end(body ? JSON.stringify(body) : ''); });
const board = () => JSON.parse(fs.readFileSync(path.join(DATA, 'data.json'), 'utf8')), hub = () => JSON.parse(run('git', ['-C', HUB, 'show', 'main:data.json'], { maxBuffer: 1e8 }).out), has = (b, t) => b.tasks.filter((x) => x.title === t).length === 1;
const until = async (f, ms) => { const t = Date.now(); for (;;) { try { if (await f()) return Date.now() - t + 1; } catch (e) {} if (Date.now() - t > (ms || 15000)) return 0; await wait(100); } };
const procs = (f) => ps("Get-CimInstance Win32_Process | Where-Object { " + f + " } | ForEach-Object { '{0} <{1}> {2}' -f $_.ProcessId, $_.ParentProcessId, $_.CommandLine }").out;
(async () => {
  say('git', run('git', ['--version']).out, '| node', process.version, '| python', run('python', ['--version']).out, '|', require('os').version(), require('os').release());
  fs.mkdirSync(ROOT); run('git', ['clone', '-q', SRC, APP]); say('line ends in the clone:', /\r\n/.test(fs.readFileSync(path.join(APP, 'polaris-laptop.js'), 'utf8')) ? 'CRLF' : 'LF');
  run('git', ['init', '-q', '--bare', '-b', 'main', HUB]); const first = path.join(ROOT, 'first'); run('git', ['clone', '-q', HUB, first]); git(first, 'checkout', '-q', '-B', 'main'); git(first, 'config', 'core.autocrlf', 'false');
  fs.mkdirSync(path.join(first, 'files')); fs.writeFileSync(path.join(first, 'data.json'), fs.readFileSync(path.join(__dirname, 'board.json'), 'utf8').replace(/\r\n/g, '\n')); fs.writeFileSync(path.join(first, 'files', 'Kite notes, é & ’ [1].txt'), 'made-up notes\n'); fs.writeFileSync(path.join(first, 'files', 'two.txt'), 'a\nb\n');
  git(first, 'add', '-A'); git(first, 'commit', '-qm', 'start'); git(first, 'push', '-q', 'origin', 'main');
  const eyes = 'C:\\trial-windows.txt', watch = cp.spawn('powershell.exe', ['-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', path.join(__dirname, 'windows2.ps1'), '100', eyes], { windowsHide: true }); watch.stderr.on('data', (d) => say('watcher: ' + d)); await wait(3500);
  let t = Date.now(), r = run('node', ['polaris-laptop.js', '--install'], { cwd: APP }); ok('--install', r.code === 0, (Date.now() - t) + ' ms\n' + r.out);
  say('shortcuts:\n' + ps("$w = New-Object -ComObject WScript.Shell; Get-ChildItem \"$env:APPDATA\\Microsoft\\Windows\\Start Menu\\Programs\" -Recurse -Filter '*olaris*.lnk' | ForEach-Object { $s = $w.CreateShortcut($_.FullName); $_.FullName, $s.TargetPath, $s.Arguments, $s.Hotkey, $s.WindowStyle, $s.IconLocation -join ' | ' }").out);
  let i = await call('GET', '/api/laptop?look=1'); ok('it runs', i.status === 200, JSON.stringify(i.j || i.s).slice(0, 300)); say('processes:\n' + procs("$_.Name -in 'node.exe','conhost.exe' -and $_.CommandLine -match 'polaris-laptop'"));
  await wait(4000); say('browser:\n' + procs("$_.Name -in 'chrome.exe','msedge.exe' -and $_.CommandLine -match '--app='").slice(0, 900));
  // the shortcut keys: Explorer reads them when it starts
  run('taskkill', ['/im', 'explorer.exe', '/f']); await wait(1500); cp.spawn('explorer.exe', [], { detached: true, stdio: 'ignore' }).unref(); await wait(7000);
  const mark = (x) => fs.appendFileSync(eyes, '--- ' + x + '\r\n'), press = (letter) => run('powershell.exe', ['-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', path.join(__dirname, 'keys.ps1'), letter]), type = (x) => run('powershell.exe', ['-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', path.join(__dirname, 'type.ps1'), x]);
  const later = (x) => until(() => board().later.filter((y) => y.title === x).length === 1, 12000), today = (x) => until(() => has(board(), x), 12000);
  const shot = (n) => { const s = ps("Add-Type -AssemblyName System.Windows.Forms, System.Drawing; $b = [Windows.Forms.Screen]::PrimaryScreen.Bounds; $m = New-Object Drawing.Bitmap $b.Width, $b.Height; $g = [Drawing.Graphics]::FromImage($m); $g.CopyFromScreen(0, 0, 0, 0, $m.Size); $o = New-Object IO.MemoryStream; $m.Save($o, [Drawing.Imaging.ImageFormat]::Jpeg); [Convert]::ToBase64String($o.ToArray())").out; console.log('SCREEN' + n + ' ' + s.replace(/(.{4000})/g, '$1\nSCREEN' + n + ' ')); };
  mark('Ctrl+Alt+A, first time'); press('A'); await wait(4500); shot(1); mark('typing'); type('Kite string{ENTER}'); ok('Enter in the small window: Later', await later('Kite string')); await wait(1500);
  mark('Ctrl+Alt+A, second time'); press('A'); await wait(3000); shot(2); type('Buy tape^{ENTER}'); ok('Ctrl+Enter: Today', await today('Buy tape')); await wait(1500);
  mark('Ctrl+Alt+P'); press('P'); await wait(4000); shot(3);
  mark('Ctrl+Alt+A, third time'); press('A'); await wait(3000); shot(4); mark('Esc'); type('{ESC}'); await wait(1500);
  mark('Ctrl+Alt+P again'); press('P'); await wait(3500);
  r = run('node', ['polaris-laptop.js', '--uninstall'], { cwd: APP }); ok('--uninstall', r.code === 0, r.out);
  await wait(500); say('windows seen:\n' + fs.readFileSync(eyes, 'utf8').replace(/^.*(TrayNotify|Shell_|Progman|tooltips|TopLevelWindowForOverflow|DummyDWM|EdgeUi).*\r?\n/gm, '')); say('log:\n' + fs.readFileSync(path.join(DATA, '.git', 'polaris', 'log.txt'), 'utf8')); watch.kill(); process.exit(0);
})().catch((e) => { console.log(e.stack); process.exit(1); });
