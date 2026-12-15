// Usage: node export.js <flyer.html> <out-prefix>
// Renders feed (1080x1350) and stories (1080x1920) at 2x, saves PNG, then JPG q100 4:4:4 via Pillow.
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const path = require('path');
(async () => {
  const [html, prefix] = process.argv.slice(2);
  const b = await chromium.launch();
  for (const [fmt, h] of [['feed', 1350], ['stories', 1920]]) {
    const p = await b.newPage({ viewport: { width: 1080, height: h }, deviceScaleFactor: 2 });
    await p.goto('file://' + path.resolve(html) + '?format=' + fmt);
    await p.evaluate(() => document.fonts.ready);
    const png = `${prefix}_${fmt}.png`;
    await p.locator('#canvas').screenshot({ path: png });
    execFileSync('python3', ['-I', '-c',
      'import sys;from PIL import Image;Image.open(sys.argv[1]).convert("RGB").save(sys.argv[2],quality=100,subsampling=0)',
      png, `${prefix}_${fmt}.jpg`]);
    require('fs').unlinkSync(png);
  }
  await b.close();
})();
