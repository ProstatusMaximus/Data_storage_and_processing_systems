// Artifact rendering only: isolated headless browser, no user browser profile.
const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch({
    executablePath: process.env.CHROME_EXECUTABLE ||
      '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    headless: true,
  });
  const page = await browser.newPage({
    viewport: { width: 1080, height: 200 }, deviceScaleFactor: 1.5,
  });
  for (let i = 1; i <= 11; i++) {
    const n = String(i).padStart(2, '0');
    await page.goto(`http://127.0.0.1:8765/q/${n}`, { waitUntil: 'networkidle' });
    await page.screenshot({ path: `screenshots/q${n}.png`, fullPage: true });
  }
  await browser.close();
})();
