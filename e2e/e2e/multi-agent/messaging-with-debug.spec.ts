import { test, expect, BrowserContext, Page, CDPSession } from '@playwright/test';
import { WebSocketMonitor, PerformanceProfiler } from '../fixtures/cdp-helpers';

/**
 * Multi-agent test with Chrome DevTools Protocol (CDP) debugging.
 * Demonstrates WebSocket monitoring and performance profiling.
 *
 * Run with debug mode:
 *   npx playwright test messaging-with-debug --headed --debug
 */
test.describe('Messaging with CDP Debugging', () => {
  let consumerContext: BrowserContext;
  let providerContext: BrowserContext;
  let consumerPage: Page;
  let providerPage: Page;
  let consumerCDP: CDPSession;
  let providerCDP: CDPSession;
  let consumerWSMonitor: WebSocketMonitor;
  let providerWSMonitor: WebSocketMonitor;

  const CONSUMER_URL = 'http://localhost:3100';
  const PROVIDER_URL = 'http://localhost:3200';

  test.beforeAll(async ({ browser }) => {
    // Create isolated browser contexts
    consumerContext = await browser.newContext({
      baseURL: CONSUMER_URL,
    });

    providerContext = await browser.newContext({
      baseURL: PROVIDER_URL,
    });

    // Create pages
    consumerPage = await consumerContext.newPage();
    providerPage = await providerContext.newPage();

    // Attach CDP sessions for advanced debugging
    consumerCDP = await consumerContext.newCDPSession(consumerPage);
    providerCDP = await providerContext.newCDPSession(providerPage);

    // Start WebSocket monitoring on both pages
    consumerWSMonitor = new WebSocketMonitor(consumerCDP);
    providerWSMonitor = new WebSocketMonitor(providerCDP);

    await consumerWSMonitor.start();
    await providerWSMonitor.start();
  });

  test.afterAll(async () => {
    // Log all captured WebSocket traffic for debugging
    const consumerFrames = consumerWSMonitor.getFrames();
    const providerFrames = providerWSMonitor.getFrames();

    if (consumerFrames.length > 0 || providerFrames.length > 0) {
      console.log('\n=== WebSocket Traffic Summary ===');
      console.log(`Consumer: ${consumerFrames.length} frames`);
      console.log(`Provider: ${providerFrames.length} frames`);

      if (consumerFrames.length > 0) {
        console.log('\nConsumer frames:', JSON.stringify(consumerWSMonitor.getParsedFrames(), null, 2));
      }

      if (providerFrames.length > 0) {
        console.log('\nProvider frames:', JSON.stringify(providerWSMonitor.getParsedFrames(), null, 2));
      }
    }

    await consumerContext.close();
    await providerContext.close();
  });

  test('pages load and CDP is connected', async () => {
    // Navigate both pages
    await Promise.all([
      consumerPage.goto('/'),
      providerPage.goto('/'),
    ]);

    // Verify pages loaded - health-consumer: "Genie Health", health-provider: "Genie Health Provider"
    await expect(consumerPage).toHaveTitle(/Health/);
    await expect(providerPage).toHaveTitle(/Health Provider/);

    // Verify CDP is working by getting performance metrics
    const consumerMetrics = await consumerCDP.send('Performance.getMetrics');
    const providerMetrics = await providerCDP.send('Performance.getMetrics');

    expect(consumerMetrics.metrics).toBeDefined();
    expect(providerMetrics.metrics).toBeDefined();

    console.log('\n=== Initial Performance Metrics ===');
    console.log('Consumer heap size:', consumerMetrics.metrics.find((m: { name: string }) => m.name === 'JSHeapUsedSize'));
    console.log('Provider heap size:', providerMetrics.metrics.find((m: { name: string }) => m.name === 'JSHeapUsedSize'));
  });

  test.skip('CDP monitors page lifecycle events', async () => {
    // Skipped: lifecycle events not captured when reusing pages from beforeAll
    // Enable page lifecycle events
    await consumerCDP.send('Page.enable');
    await providerCDP.send('Page.enable');

    const consumerEvents: string[] = [];
    const providerEvents: string[] = [];

    // Set up event listeners before navigation
    consumerCDP.on('Page.lifecycleEvent', (event) => {
      consumerEvents.push(event.name);
    });

    providerCDP.on('Page.lifecycleEvent', (event) => {
      providerEvents.push(event.name);
    });

    // Navigate and wait for networkidle
    await Promise.all([
      consumerPage.goto('/', { waitUntil: 'networkidle' }),
      providerPage.goto('/', { waitUntil: 'networkidle' }),
    ]);

    // Add small delay to ensure events are captured
    await consumerPage.waitForTimeout(500);
    await providerPage.waitForTimeout(500);

    // Log captured events
    console.log('\n=== Page Lifecycle Events ===');
    console.log('Consumer events:', consumerEvents);
    console.log('Provider events:', providerEvents);

    // Verify we have some lifecycle events (may not always include 'load' due to timing)
    expect(consumerEvents.length).toBeGreaterThan(0);
    expect(providerEvents.length).toBeGreaterThan(0);
  });

  test('can take screenshots of both apps simultaneously', async () => {
    await Promise.all([
      consumerPage.goto('/'),
      providerPage.goto('/'),
    ]);

    // Take screenshots
    await consumerPage.screenshot({
      path: 'test-results/consumer-landing.png',
      fullPage: true,
    });

    await providerPage.screenshot({
      path: 'test-results/provider-landing.png',
      fullPage: true,
    });

    console.log('Screenshots saved to test-results/');
  });

  test.skip('captures WebSocket traffic during real-time messaging (requires auth)', async () => {
    // This test requires authentication and WebSocket connections
    // Skipped until auth and chat are implemented

    // After running the test, check the WebSocket frames in afterAll()
    // consumerWSMonitor.getFrames() will contain all WS traffic

    // Example of what you'd verify:
    // const frames = consumerWSMonitor.getParsedFrames();
    // expect(frames.some(f => f.data.type === 'chat_message')).toBe(true);
  });
});

/**
 * Test with performance profiling.
 */
test.describe('Performance Profiling', () => {
  test('can profile page load performance', async ({ browser }) => {
    const context = await browser.newContext();
    const page = await context.newPage();
    const cdp = await context.newCDPSession(page);

    // Enable performance domain
    await cdp.send('Performance.enable');

    // Navigate
    await page.goto('http://localhost:3100/');
    await page.waitForLoadState('networkidle');

    // Get metrics
    const { metrics } = (await cdp.send('Performance.getMetrics')) as {
      metrics: Array<{ name: string; value: number }>;
    };

    const metricsObj = Object.fromEntries(metrics.map((m) => [m.name, m.value]));

    console.log('\n=== Performance Metrics ===');
    console.log('Documents:', metricsObj.Documents);
    console.log('Frames:', metricsObj.Frames);
    console.log('JSEventListeners:', metricsObj.JSEventListeners);
    console.log('JSHeapUsedSize:', Math.round((metricsObj.JSHeapUsedSize || 0) / 1024 / 1024), 'MB');

    // Verify metrics were collected
    expect(metrics.length).toBeGreaterThan(0);

    await context.close();
  });
});
