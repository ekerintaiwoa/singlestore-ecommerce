const { chromium } = require('playwright');

const FRONTEND = 'http://127.0.0.1:5173';

//
//gg
(async () => {
  const browser = await chromium.launch();
  const context = await browser.newContext();
  const page = await context.newPage();
  page.on('console', msg => console.log('PAGE:', msg.text()));
  page.on('pageerror', err => console.log('PAGE-ERROR', err.message));

  await page.goto(FRONTEND, { waitUntil: 'networkidle' });
  await page.waitForSelector('a[href^="/products/"]', { timeout: 10000 });
  // Click the first product link
  const link = await page.$('a[href^="/products/"]');
  if (!link) {
    console.error('No product links found on home page');
    await browser.close();
    process.exit(1);
  }
  await link.click();
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(1000);

  // Check for product not found message
  const notFound = await page.$('text=Product not found');
  if (notFound) {
    console.error('UI shows Product not found');
    const html = await page.content();
    console.log(html.slice(0, 2000));
    await browser.close();
    process.exit(1);
  }

  // Check for product title
  const title = await page.$('h1, h2, h3');
  if (title) {
    const text = await title.innerText();
    console.log('Found title:', text.trim());
  } else {
    console.log('No title found on product page');
  }

  await browser.close();
  process.exit(0);
})().catch(err => {
  console.error(err);
  process.exit(1);
});
