/* Usage: PLAYWRIGHT_PATH=/path/to/playwright node tools/check_seo_pages.cjs [base URL] */
const { chromium } = require(process.env.PLAYWRIGHT_PATH || 'playwright');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '..');
const pages = JSON.parse(fs.readFileSync(path.join(root, 'data/seo-pages.json'), 'utf8')).pages.filter(p => p.status === 'published');
const base = process.argv[2] || 'http://127.0.0.1:8078';
const artifacts = process.env.TEST_ARTIFACT_DIR || '/tmp/seo-browser-results';
fs.mkdirSync(artifacts, { recursive: true });
(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || '/usr/bin/chromium', headless: true, args: ['--no-sandbox', '--disable-dev-shm-usage'] });
  const results = [];
  try {
    for (const width of [1440, 360]) {
      const context = await browser.newContext({ viewport: { width, height: 900 }, javaScriptEnabled: false });
      const page = await context.newPage();
      for (const record of pages) {
        const response = await page.goto(base + record.path, { waitUntil: 'networkidle' });
        assert.equal(response.status(), 200);
        assert.equal(await page.locator('h1').count(), 1);
        assert.equal(await page.locator('link[rel="canonical"]').getAttribute('href'), 'https://www.jarifurrahim.one' + record.path);
        assert((await page.locator('main').innerText()).split(/\s+/).length > 300);
        assert.equal(await page.locator('script:not([type="application/ld+json"])').count(), 0);
        const dimensions = await page.evaluate(() => ({ width: innerWidth, body: document.documentElement.scrollWidth }));
        assert(dimensions.body <= dimensions.width + 1, JSON.stringify({ record: record.path, width, dimensions }));
        await page.keyboard.press('Tab');
        assert(await page.locator(':focus').count() > 0);
        if (record.path === '/bangladesh-ai/' || record.path === '/research/') {
          await page.screenshot({ path: path.join(artifacts, record.path.replaceAll('/', '-') + width + '.png'), fullPage: true });
        }
        results.push({ path: record.path, width, status: response.status(), noJavaScript: true, horizontalOverflow: false, keyboardFocus: true });
      }
      await context.close();
    }
  } finally { await browser.close(); }
  fs.writeFileSync(path.join(artifacts, 'seo-browser-results.json'), JSON.stringify(results, null, 2) + '\n');
  console.log(`Passed ${results.length} no-JavaScript desktop/mobile page scenarios.`);
})().catch(error => { console.error(error); process.exitCode = 1; });
