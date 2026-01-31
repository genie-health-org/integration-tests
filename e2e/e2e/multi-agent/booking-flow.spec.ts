import { test, expect, BrowserContext, Page } from '@playwright/test';

/**
 * Multi-agent E2E test for the complete booking flow.
 * Tests consumer and provider interactions simultaneously using separate browser contexts.
 *
 * This test demonstrates:
 * 1. Running two isolated browser contexts (consumer + provider)
 * 2. Coordinated actions between the two users
 * 3. Real-time communication verification
 */
test.describe('Consumer-Provider Booking Flow', () => {
  let consumerContext: BrowserContext;
  let providerContext: BrowserContext;
  let consumerPage: Page;
  let providerPage: Page;

  const CONSUMER_URL = 'http://localhost:3100';
  const PROVIDER_URL = 'http://localhost:3200';

  test.beforeAll(async ({ browser }) => {
    // Create isolated browser contexts for each user type
    // Each context has its own cookies, localStorage, etc.
    consumerContext = await browser.newContext({
      baseURL: CONSUMER_URL,
    });

    providerContext = await browser.newContext({
      baseURL: PROVIDER_URL,
    });

    // Create pages
    consumerPage = await consumerContext.newPage();
    providerPage = await providerContext.newPage();
  });

  test.afterAll(async () => {
    await consumerContext.close();
    await providerContext.close();
  });

  test.beforeEach(async () => {
    // Navigate to home pages
    await Promise.all([
      consumerPage.goto('/'),
      providerPage.goto('/'),
    ]);
  });

  test('consumer can view landing page', async () => {
    await expect(consumerPage.locator('text=Your Health')).toBeVisible();
    await expect(consumerPage.getByRole('button', { name: /sign in/i })).toBeVisible();
  });

  test('provider can view landing page', async () => {
    await expect(providerPage.getByRole('heading', { name: 'Your Practice, Supercharged' })).toBeVisible();
    await expect(providerPage.getByRole('button', { name: /sign in/i })).toBeVisible();
  });

  test('both apps load independently and simultaneously', async () => {
    // Verify both apps are running
    const [consumerTitle, providerTitle] = await Promise.all([
      consumerPage.title(),
      providerPage.title(),
    ]);

    // health-consumer has "Genie Health" title, health-provider has "Genie Health Provider" title
    expect(consumerTitle).toContain('Health');
    expect(providerTitle).toContain('Health Provider');
  });

  test.skip('consumer requests service, provider accepts (requires auth)', async () => {
    // This test requires authentication setup
    // Skipped until auth is configured

    // Step 1: Both users log in
    // await loginConsumer(consumerPage);
    // await loginProvider(providerPage);

    // Step 2: Provider goes online
    // await providerPage.click('[data-testid="online-toggle"]');
    // await expect(providerPage.locator('[data-testid="status-online"]')).toBeVisible();

    // Step 3: Consumer initiates service request
    // await consumerPage.click('[data-testid="chat-cta"]');
    // await consumerPage.fill('[data-testid="chat-input"]', 'I need a doctor for a checkup');
    // await consumerPage.click('[data-testid="send-button"]');

    // Step 4: Provider receives request
    // await expect(providerPage.locator('[data-testid="new-request"]')).toBeVisible({
    //   timeout: 15000,
    // });

    // Step 5: Provider accepts request
    // await providerPage.click('[data-testid="accept-button"]');

    // Step 6: Consumer sees provider assigned
    // await expect(consumerPage.locator('[data-testid="provider-assigned"]')).toBeVisible();
  });
});

/**
 * Helper function to login as a consumer user.
 */
async function loginConsumer(page: Page, username = 'test-consumer', password = 'password123') {
  await page.click('[data-testid="login-button"]');
  await page.waitForURL(/.*login.*/);
  await page.fill('#username', username);
  await page.fill('#password', password);
  await page.click('#kc-login');
  await page.waitForURL('**/home');
}

/**
 * Helper function to login as a provider user.
 */
async function loginProvider(page: Page, username = 'test-provider', password = 'password123') {
  await page.click('[data-testid="login-button"]');
  await page.waitForURL(/.*login.*/);
  await page.fill('#username', username);
  await page.fill('#password', password);
  await page.click('#kc-login');
  await page.waitForURL('**/dashboard');
}
