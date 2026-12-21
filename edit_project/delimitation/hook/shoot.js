// Render each clipping in clips.html to transparent PNGs (2x), plus highlighted versions and highlight boxes.
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const out = process.argv[2] || '.';
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1400, height: 3000 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.resolve(__dirname, 'clips.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  const boxes = {};
  for (const [clip, hl] of [['c1', 'hl1'], ['c2', 'hl2']]) {
    const c = await p.locator('#' + clip).boundingBox(), h = await p.locator('#' + hl).boundingBox();
    boxes[clip] = [2 * (h.x - c.x), 2 * (h.y - c.y), 2 * h.width, 2 * h.height];
  }
  for (const id of ['c1', 'c2', 'c3'])
    await p.locator('#' + id).screenshot({ path: path.join(out, id + '.png'), omitBackground: true });
  await p.locator('#ticker .lab').screenshot({ path: path.join(out, 'tlab.png'), omitBackground: true });
  await p.locator('#ticker .run').screenshot({ path: path.join(out, 'trun.png'), omitBackground: true });
  await p.evaluate(() => document.body.classList.add('on'));
  for (const id of ['c1', 'c2'])
    await p.locator('#' + id).screenshot({ path: path.join(out, id + '_hl.png'), omitBackground: true });
  fs.writeFileSync(path.join(out, 'boxes.json'), JSON.stringify(boxes));
  await b.close();
})();
