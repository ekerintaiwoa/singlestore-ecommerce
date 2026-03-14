const { chromium } = require('playwright');

const BACKEND = 'http://127.0.0.1:8000';
const FRONTEND = 'http://127.0.0.1:5173';

async function getTokens() {
  const res = await fetch(`${BACKEND}/api/token/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email: 'test@example.com', password: 'Password123!' })
  });
  if (!res.ok) throw new Error('Failed to obtain tokens: ' + await res.text());
  return res.json();
}

(async () => {
  console.log('Starting pickup E2E test');
  const tokens = await getTokens();
  // Ensure cart has an item via API
  console.log('Adding a product to cart via API');
  const prodRes = await fetch(`${BACKEND}/api/products/`, { headers: { Authorization: `Bearer ${tokens.access}` } });
  const prodJson = await prodRes.json();
  const first = (prodJson.results && prodJson.results[0]) || (Array.isArray(prodJson) && prodJson[0]);
  if (!first) {
    console.error('No products available to add to cart');
    process.exit(1);
  }
  const productId = first.id;
  const addRes = await fetch(`${BACKEND}/api/orders/cart/add/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${tokens.access}` },
    body: JSON.stringify({ product_id: productId, quantity: 1 })
  });
  if (![200,201].includes(addRes.status)) {
    console.error('Failed to add product to cart', await addRes.text());
    process.exit(1);
  }
  const browser = await chromium.launch();
  const context = await browser.newContext();

  // Inject tokens into localStorage before any page loads
  await context.addInitScript(({ access, refresh }) => {
    localStorage.setItem('access_token', access);
    localStorage.setItem('refresh_token', refresh);
  }, { access: tokens.access, refresh: tokens.refresh });

  const page = await context.newPage();
  page.on('console', msg => console.log('PAGE:', msg.text()));
  page.on('requestfailed', req => console.log('REQ-FAILED', req.url(), req.failure()?.errorText));
  page.on('pageerror', err => console.log('PAGE-ERROR', err.message, err.stack));
  // Open home first so app and auth initialize, then navigate to protected checkout
  await page.goto(FRONTEND, { waitUntil: 'networkidle' });
  await page.waitForTimeout(1500);
  await page.goto(`${FRONTEND}/checkout`, { waitUntil: 'networkidle' });
  // Wait for the main checkout components to render
  await page.waitForTimeout(3000);

  // Ensure the pickup option exists and select it
  try {
    await page.waitForSelector('text=Pickup at store', { timeout: 45000 });
    await page.click('text=Pickup at store');
  } catch (err) {
    console.error('Pickup option not found; dumping page HTML for debugging');
    const html = await page.content();
    console.error(html.slice(0, 8000));
    await browser.close();
    process.exit(1);
  }

  // Wait for select to appear and choose first real option
  await page.waitForSelector('select', { timeout: 10000 });
  const options = await page.$$('select > option');
  if (options.length < 2) {
    console.error('No pickup stores available in the UI');
    await browser.close();
    process.exit(1);
  }
  // select second option (first is placeholder)
  const val = await options[1].getAttribute('value');
  await page.selectOption('select', val);

  // Click Place Order
  await page.waitForSelector('text=Place Order', { timeout: 10000 });
  await page.click('text=Place Order');

  // Wait for navigation to order-success
  try {
    await page.waitForURL('**/order-success/**', { timeout: 15000 });
    console.log('Order placed successfully, navigated to success page.');
  } catch (err) {
    console.error('Did not reach success page; capturing page content for debugging');
    const html = await page.content();
    console.error(html.slice(0, 2000));
    await browser.close();
    process.exit(1);
  }

  await browser.close();
  process.exit(0);
})().catch(err => {
  console.error(err);
  process.exit(1);
});
