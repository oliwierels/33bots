// Renders statisch/favicon.svg to the PNG icons with the preinstalled Chromium (no SVG delegate in ImageMagick here).
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
(async () => {
  const svg = fs.readFileSync(path.join(__dirname, '..', 'statisch', 'favicon.svg'), 'utf8');
  const b = await chromium.launch(); const p = await b.newPage();
  for (const [size, out] of [[180, 'statisch/apple-touch-icon.png'], [512, 'medien/logo.png'], [32, 'medien/fav32.png'], [16, 'medien/fav16.png']]) {
    await p.setViewportSize({ width: size, height: size });
    await p.setContent(`<html><body style="margin:0;background:transparent">${svg.replace('<svg ', `<svg width="${size}" height="${size}" `)}</body></html>`);
    await p.screenshot({ path: path.join(__dirname, '..', out), omitBackground: true, clip: { x: 0, y: 0, width: size, height: size } });
  }
  await b.close();
})();
