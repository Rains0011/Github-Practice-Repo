// node district/tools/render.js <views.json> <out_prefix> <glb...>   (paths relative to the repo root; reuses cathedral/tools/render/render.html)
const { chromium } = require('playwright'); const http = require('http'); const fs = require('fs'); const path = require('path');
const ROOT = path.resolve(__dirname, '..', '..');
module.paths.unshift(path.join(ROOT, 'cathedral', 'tools', 'render', 'node_modules'));
const [views, prefix, ...glbs] = process.argv.slice(2);
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary' };
const srv = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': types[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(res);
}).listen(0, async () => {
  const base = `http://127.0.0.1:${srv.address().port}`;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const names = Object.keys(JSON.parse(fs.readFileSync(path.join(ROOT, views))));
  for (const v of names) {
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
    page.on('console', m => { if (m.type() === 'error') console.error(v, m.text()); });
    page.on('pageerror', e => console.error(v, e.message));
    const url = `${base}/cathedral/tools/render/render.html?views=/${views}&view=${v}&glb=${glbs.map(g => '/' + g).join(',')}`;
    await page.goto(url); await page.waitForFunction('window.READY === true', null, { timeout: 900000 });
    const out = path.join(ROOT, `${prefix}_${v}.png`); await page.screenshot({ path: out }); console.log(out);
    await page.close();
  }
  await browser.close(); srv.close();
});
