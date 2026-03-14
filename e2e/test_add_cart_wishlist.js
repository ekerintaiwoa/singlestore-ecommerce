const { chromium } = require('playwright');

(async () => {
  const FRONTEND = 'http://127.0.0.1:5173';
  const browser = await chromium.launch();
  const context = await browser.newContext();
  const page = await context.newPage();
  page.on('console', msg => console.log('PAGE:', msg.text()));
  page.on('pageerror', err => console.log('PAGE-ERROR', err.message));

  await page.goto(FRONTEND, { waitUntil: 'networkidle' });
  await page.waitForSelector('a[href^="/products/"]', { timeout: 10000 });
  await page.click('a[href^="/products/"]');
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(500);
  await page.waitForTimeout(500);

  // Dump all button texts to help debug selectors
  const buttons = await page.$$('button');
  console.log('Found', buttons.length, 'buttons');
  for (const b of buttons) {
    try {
      const t = (await b.innerText()).trim();
      console.log('BUTTON:', JSON.stringify(t));
    } catch (e) {
      console.log('BUTTON: <unreadable>');
    }
  }

  // Try to click add to cart by text variants
  const possibleAdd = await page.$('button:has-text("Add to Cart")') || await page.$('text=Add to cart') || await page.$('text=Add to Cart');
  if (!possibleAdd) {
    console.error('Add to Cart button not found');
  } else {
    await possibleAdd.click();
    await page.waitForTimeout(500);
    console.log('After clicking Add to Cart, URL:', page.url());
  }

  // Try wishlist button
  const possibleWish = await page.$('button:has-text("Add to Wishlist")') || await page.$('text=Add to wishlist') || await page.$('text=Add to Wishlist') || await page.$('button[aria-label="wishlist"]');
  if (!possibleWish) {
    console.error('Add to Wishlist button not found');
  } else {
    await possibleWish.click();
    await page.waitForTimeout(500);
    console.log('After clicking Add to Wishlist, URL:', page.url());
  }

  await browser.close();
  process.exit(0);
})().catch(err => { console.error(err); process.exit(1); });
