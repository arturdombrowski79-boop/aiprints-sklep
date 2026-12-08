// HTML -> PNG 3840×2160 (Playwright); obok PNG zapisuje JPG nie trzeba – Google TV czyta PNG
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const b = await chromium.launch();
const pg = await b.newPage({ viewport: { width: 3840, height: 2160 }, deviceScaleFactor: 1 });
for (const f of process.argv.slice(2)) {
  await pg.goto('file://' + f); await pg.waitForFunction(() => document.body.dataset.ok); if (await pg.evaluate(() => document.body.dataset.ok) === '0') console.error('ZA DUZO TEKSTU: ' + f);
  await pg.screenshot({ path: f.replace(/\.html$/, '.png') }); console.log(f.replace(/\.html$/, '.png'));
}
await b.close();
