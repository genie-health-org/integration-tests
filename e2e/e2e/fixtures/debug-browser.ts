import { chromium, BrowserContext, CDPSession, Page } from '@playwright/test';
import path from 'path';

/**
 * Create a browser context with Chrome DevTools auto-open for debugging.
 * Use this for interactive debugging of multi-agent tests.
 *
 * @example
 * ```typescript
 * test('debug session', async () => {
 *   const context = await createDebugBrowser();
 *   const page = await context.newPage();
 *   await page.goto('http://localhost:3100');
 *   // DevTools will open automatically
 * });
 * ```
 */
export async function createDebugBrowser(): Promise<BrowserContext> {
  return chromium.launchPersistentContext('', {
    headless: false,
    devtools: true,
    args: [
      '--auto-open-devtools-for-tabs',
      '--disable-blink-features=AutomationControlled',
    ],
    slowMo: 100, // Slow down for visibility
  });
}

/**
 * Create a browser context with React DevTools extension loaded.
 * Download React DevTools from Chrome Web Store and extract to e2e/extensions/react-devtools/
 *
 * @param extensionPath - Path to the React DevTools extension folder
 *
 * @example
 * ```typescript
 * const context = await createBrowserWithReactDevTools();
 * const page = await context.newPage();
 * // React DevTools panel available in Chrome DevTools
 * ```
 */
export async function createBrowserWithReactDevTools(
  extensionPath?: string
): Promise<BrowserContext> {
  const reactDevToolsPath = extensionPath || path.resolve(__dirname, '../extensions/react-devtools');

  return chromium.launchPersistentContext('', {
    headless: false,
    devtools: true,
    args: [
      `--disable-extensions-except=${reactDevToolsPath}`,
      `--load-extension=${reactDevToolsPath}`,
      '--auto-open-devtools-for-tabs',
    ],
  });
}

/**
 * Create a browser context with a custom Chrome extension loaded.
 *
 * @param extensionPath - Path to the extension folder
 */
export async function createBrowserWithExtension(
  extensionPath: string
): Promise<BrowserContext> {
  const resolvedPath = path.resolve(extensionPath);

  return chromium.launchPersistentContext('', {
    headless: false,
    args: [
      `--disable-extensions-except=${resolvedPath}`,
      `--load-extension=${resolvedPath}`,
    ],
  });
}

/**
 * Create a CDP session for advanced debugging and profiling.
 * Enables network interception, performance tracing, and coverage.
 *
 * @param context - Browser context
 * @param page - Page to attach CDP session to
 *
 * @example
 * ```typescript
 * const cdp = await createCDPSession(context, page);
 * // Now you can use CDP methods
 * await cdp.send('Network.enable');
 * ```
 */
export async function createCDPSession(
  context: BrowserContext,
  page: Page
): Promise<CDPSession> {
  const cdp = await context.newCDPSession(page);

  // Enable network tracking
  await cdp.send('Network.enable');

  // Enable performance tracing
  await cdp.send('Performance.enable');

  return cdp;
}

/**
 * Create multiple browser contexts for multi-agent testing.
 * Each context is isolated with its own cookies, storage, etc.
 *
 * @example
 * ```typescript
 * const { consumerContext, providerContext } = await createMultiAgentContexts();
 * const consumerPage = await consumerContext.newPage();
 * const providerPage = await providerContext.newPage();
 * ```
 */
export async function createMultiAgentContexts(options?: {
  consumerBaseURL?: string;
  providerBaseURL?: string;
  debug?: boolean;
}): Promise<{
  consumerContext: BrowserContext;
  providerContext: BrowserContext;
  browser: ReturnType<typeof chromium.launch> extends Promise<infer T> ? T : never;
}> {
  const {
    consumerBaseURL = 'http://localhost:3100',
    providerBaseURL = 'http://localhost:3200',
    debug = false,
  } = options || {};

  const browser = await chromium.launch({
    headless: !debug,
    devtools: debug,
    args: debug ? ['--auto-open-devtools-for-tabs'] : [],
  });

  const consumerContext = await browser.newContext({
    baseURL: consumerBaseURL,
  });

  const providerContext = await browser.newContext({
    baseURL: providerBaseURL,
  });

  return { consumerContext, providerContext, browser };
}
