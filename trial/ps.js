// Edits of data.json from Windows' own PowerShell while Polaris runs: how many get through? node ps.js TIMES, with the helper as it is and as it was
const cp = require('child_process'), fs = require('fs'), path = require('path'), http = require('http'), os = require('os');
const SRC = path.join(__dirname, '..'), N = +process.argv[2] || 10, wait = (ms) => new Promise((r) => setTimeout(r, ms));
const git = (where, ...a) => cp.execFileSync('git', ['-C', where, '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'core.autocrlf=false', ...a], { encoding: 'utf8', maxBuffer: 1e8, stdio: ['ignore', 'pipe', 'ignore'] });
async function round(name, js, port, shell, write) {
  const root = path.join('C:\\ps trial', name.replace(/\W+/g, '-')), hub = path.join(root, 'me', 'polaris-data.git'), app = path.join(root, 'polaris'), data = path.join(root, 'polaris-data'); fs.mkdirSync(hub, { recursive: true });
  fs.mkdirSync(app); for (const f of ['index.html', 'sw.js', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'icon-maskable-512.png', 'polaris-save.js']) fs.copyFileSync(path.join(SRC, f), path.join(app, f)); fs.copyFileSync(js, path.join(app, 'polaris-laptop.js'));
  git(app, 'init', '-q', '-b', 'main'); git(app, 'add', '.'); git(app, 'commit', '-qm', 'x'); const ah = path.join(root, 'me', 'polaris.git'); cp.execFileSync('git', ['clone', '-q', '--bare', app, ah]); git(app, 'remote', 'add', 'origin', ah); git(app, 'fetch', '-q', 'origin');
  git(hub, 'init', '-q', '--bare', '-b', 'main'); cp.execFileSync('git', ['-c', 'core.autocrlf=false', 'clone', '-q', hub, data], { stdio: 'ignore' }); fs.writeFileSync(path.join(data, 'data.json'), fs.readFileSync(path.join(__dirname, 'board.json'), 'utf8').replace(/\r\n/g, '\n')); git(data, 'checkout', '-q', '-B', 'main'); git(data, 'add', '.'); git(data, 'commit', '-qm', 'x'); git(data, 'push', '-q', '-u', 'origin', 'main');
  const p = cp.spawn(process.execPath, [path.join(app, 'polaris-laptop.js'), '--port', String(port)], { stdio: 'ignore', windowsHide: true }); const F = path.join(data, 'data.json'), key = () => fs.readFileSync(path.join(data, '.git', 'polaris', 'key'), 'utf8').trim();
  const look = () => new Promise((y) => { let k = ''; try { k = key(); } catch (e) {} const q = http.get({ host: '127.0.0.1', port, path: '/api/laptop?look=1', headers: { host: 'polaris.localhost:' + port, authorization: 'Bearer ' + k } }, (r) => { r.resume(); r.on('end', () => y(r.statusCode)); }); q.on('error', () => y(0)); });
  for (let i = 0; i < 100 && (await look()) !== 200; i++) await wait(100);
  let err = 0, lost = 0; const say = new Set();
  for (let i = 0; i < N; i++) {
    const t = 'Edit ' + i, r = cp.spawnSync(shell, ['-NoProfile', '-Command', "$s = [IO.File]::ReadAllText($env:F); $k = $s.IndexOf('\"tasks\": ['); $s = $s.Insert($k + 10, \"`n    {`n      \"\"id\"\": \"\"ps" + i + "\"\",`n      \"\"title\"\": \"\"" + t + "\"\",`n      \"\"day\"\": \"\"2026-12-29\"\",`n      \"\"created\"\": 5,`n      \"\"done\"\": false`n    },\"); " + write], { env: Object.assign({}, process.env, { F }), encoding: 'utf8', timeout: 30000 });
    if (r.stderr.trim()) { err++; say.add(r.stderr.trim().split('\n')[0].slice(0, 90)); }
    let ok = 0; for (let j = 0; j < 60 && !ok; j++) { await look(); try { ok = JSON.parse(fs.readFileSync(F, 'utf8')).tasks.some((x) => x.title === t); } catch (e) {} if (!ok) await wait(100); }
    if (!ok) lost++;
  }
  p.kill(); console.log(name.padEnd(34), N + ' edits,', err + ' with an error,', lost + ' did not arrive', [...say].join(' | '));
}
(async () => {
  const now = path.join(SRC, 'polaris-laptop.js'), old = path.join(__dirname, 'old-laptop.js'), W = "$s | Set-Content -LiteralPath $env:F -Encoding UTF8", P = "Set-Content -LiteralPath $env:F -Value $s -Encoding UTF8", O = '$s | Out-File -LiteralPath $env:F -Encoding UTF8';
  await round('as it was, pipe', old, 7701, 'powershell', W); await round('as it is, pipe', now, 7702, 'powershell', W);
  await round('as it was, value', old, 7703, 'powershell', P); await round('as it is, value', now, 7704, 'powershell', P);
  await round('as it was, Out-File', old, 7705, 'powershell', O); await round('as it is, Out-File', now, 7706, 'powershell', O);
  await round('as it was, PowerShell 7', old, 7707, 'pwsh', W); await round('as it is, PowerShell 7', now, 7708, 'pwsh', W);
})();
