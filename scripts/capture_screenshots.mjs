import { mkdirSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';

const require = createRequire(import.meta.url);
const { chromium } = require('/tmp/pw-runner/node_modules/playwright-core');

const BASE_URL = 'http://localhost:5173';
const OUT_DIR = path.resolve('docs/screenshots');
mkdirSync(OUT_DIR, { recursive: true });

async function shot(page, filename, options = {}) {
  await page.waitForTimeout(300);
  await page.screenshot({ path: path.join(OUT_DIR, filename), ...options });
  console.log(`Captured ${filename}`);
}

const browser = await chromium.launch({
  executablePath: '/usr/bin/google-chrome',
  headless: true,
  args: ['--no-sandbox', '--disable-dev-shm-usage'],
});

try {
  const context = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await context.newPage();

  // 01. Login
  await page.goto(`${BASE_URL}/login`, { waitUntil: 'networkidle' });
  await shot(page, '01-login.png');

  // 02. Register
  await page.goto(`${BASE_URL}/register`, { waitUntil: 'networkidle' });
  await shot(page, '02-register.png');

  // Sign in as demo user
  await page.goto(`${BASE_URL}/login`, { waitUntil: 'networkidle' });
  await page.getByLabel('Email address').fill('user@demo.com');
  await page.getByLabel('Password').fill('User@12345');
  await page.getByRole('button', { name: 'Sign in' }).click();
  await page.waitForSelector('text=Upcoming Events');
  await page.waitForSelector('text=Arijit Singh Live in Concert');

  // 03. Events Dashboard (desktop)
  await shot(page, '03-events-dashboard.png');

  // 04. Dashboard with search filters applied
  await page.getByLabel('Category').selectOption('concert');
  await page.waitForSelector('text=Indie Acoustic Sunset');
  await shot(page, '04-events-search-filters.png');

  // 06. Sold-out event card visible in concert filter
  const soldOutCard = page.locator('article', { hasText: 'Electronic Symphony Night' });
  await soldOutCard.scrollIntoViewIfNeeded();
  await soldOutCard.screenshot({ path: path.join(OUT_DIR, '06-sold-out-event.png') });
  console.log('Captured 06-sold-out-event.png');

  // 05. Booking modal open
  const bookableCard = page.locator('article', { hasText: 'Arijit Singh Live in Concert' });
  await bookableCard.getByRole('button', { name: 'Book' }).click();
  await page.waitForSelector('role=dialog');
  await page.getByRole('button', { name: 'Increase tickets' }).click();
  await shot(page, '05-booking-modal.png');

  // Confirm first booking (will remain Confirmed)
  await page.getByRole('button', { name: 'Confirm booking' }).click();
  await page.waitForSelector('role=dialog', { state: 'detached' });

  // Clear filter and book a second event (will be Cancelled to show both statuses)
  await page.getByRole('button', { name: 'Clear filters' }).click();
  await page.waitForSelector('text=PyCon India Summit 2027');
  const secondCard = page.locator('article', { hasText: 'PyCon India Summit 2027' });
  await secondCard.getByRole('button', { name: 'Book' }).click();
  await page.waitForSelector('role=dialog');
  await page.getByRole('button', { name: 'Confirm booking' }).click();
  await page.waitForSelector('role=dialog', { state: 'detached' });

  // Navigate to My Bookings
  await page.getByRole('link', { name: 'My Bookings' }).click();
  await page.waitForSelector('text=PyCon India Summit 2027');

  // 08. Cancel confirm dialog open on PyCon booking
  const pyconBooking = page.locator('article', { hasText: 'PyCon India Summit 2027' }).first();
  await pyconBooking.getByRole('button', { name: 'Cancel' }).click();
  await page.waitForSelector('role=dialog');
  await shot(page, '08-cancel-confirm-dialog.png');

  // Confirm cancellation so My Bookings shows both Confirmed and Cancelled
  await page.getByRole('button', { name: 'Yes, cancel booking' }).click();
  await page.waitForSelector('role=dialog', { state: 'detached' });

  // 07. My Bookings (with confirmed + cancelled)
  await shot(page, '07-my-bookings.png');

  // 11. Mobile view of dashboard (375px wide)
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto(`${BASE_URL}/`, { waitUntil: 'networkidle' });
  await page.waitForSelector('text=Arijit Singh Live in Concert');
  await shot(page, '11-mobile-dashboard.png');

  // Sign out & sign in as admin
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.getByRole('button', { name: 'Logout' }).click();
  await page.waitForSelector('text=Welcome back to EventPass');
  await page.getByLabel('Email address').fill('admin@demo.com');
  await page.getByLabel('Password').fill('Admin@12345');
  await page.getByRole('button', { name: 'Sign in' }).click();
  await page.waitForSelector('text=Upcoming Events');

  // 09. Admin console table
  await page.getByRole('link', { name: 'Admin' }).click();
  await page.waitForSelector('text=Admin Console');
  await page.waitForSelector('table');
  await shot(page, '09-admin-console.png');

  // 10. Admin add event form with validation error (duplicate event_code)
  await page.getByRole('button', { name: 'Add event' }).click();
  await page.waitForSelector('role=dialog');
  await page.getByLabel('Event code').fill('CONC-001');
  await page.getByLabel('Event name').fill('Duplicate Test Event');
  await page.getByLabel('Venue').fill('Test Arena');
  await page.getByLabel('Date & time').fill('2027-10-10T18:00');
  await page.getByRole('button', { name: 'Create event' }).click();
  await page.waitForSelector('text=already exists');
  await shot(page, '10-admin-form-validation.png');
} finally {
  await browser.close();
}
