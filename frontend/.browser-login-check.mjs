import { chromium } from '@playwright/test';

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage();
const errors = [];
page.on('pageerror', error => errors.push(error.message));
page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
const response = await page.goto('http://127.0.0.1:5174/', { waitUntil: 'networkidle', timeout: 30000 });
console.log('HTTP_STATUS:', response?.status());
console.log('PAGE_TITLE:', await page.title());
console.log('VISIBLE_TEXT:', (await page.locator('body').innerText()).slice(0, 1400));
console.log('FORM_FIELDS:', JSON.stringify(await page.locator('input').evaluateAll(nodes => nodes.map(node => ({type: node.type, name: node.name, placeholder: node.placeholder})))));
console.log('BROWSER_ERRORS:', JSON.stringify(errors));
await browser.close();
