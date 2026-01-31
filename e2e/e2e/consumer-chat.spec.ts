import { test, expect } from '@playwright/test';

test('Consumer Chat E2E Flow', async ({ page }) => {
    // 1. Login
    await page.goto('http://localhost:3100/');

    // Check if we need to login (might be redirected to keycloak or our own login)
    // Assuming direct access or keycloak redirect. 
    // Given the current state, let's try to navigate to /home directly to see if it redirects
    await page.goto('http://localhost:3100/home');

    // If we are redirected to Keycloak login page (standard behavior if not authenticated)
    if (await page.getByLabel('Username or email').isVisible()) {
        await page.getByLabel('Username or email').fill('demo.custom.user.bec9b037');
        await page.getByLabel('Password').fill('demo123');
        await page.getByRole('button', { name: 'Sign In' }).click();
    } else {
        // Maybe we are already logged in or there's a custom login page
        // Let's look for standard login inputs if keycloak ones aren't found
        const usernameInput = page.locator('input[name="username"]');
        if (await usernameInput.isVisible()) {
            await usernameInput.fill('demo.custom.user.bec9b037');
            await page.locator('input[name="password"]').fill('demo123');
            await page.getByRole('button').filter({ hasText: /sign in/i }).click();
        }
    }

    // 2. Navigation to Chat
    // Wait for home page to load
    await expect(page.locator('text=Hi Richard')).toBeVisible({ timeout: 15000 });

    // Click on "Talk to Genie" action or nav bar item
    // Trying the Nav Tab Bar first as it's more stable usually
    await page.goto('http://localhost:3100/chat');

    // 3. Chat Interaction
    // Wait for initial greeting
    await expect(page.locator('text=Hi! I\'m Genie')).toBeVisible({ timeout: 10000 });

    // Send message
    const chatInput = page.locator('input[type="text"]');
    await chatInput.fill('Hello Genie, are you working?');
    await chatInput.press('Enter');

    // 4. Verification
    // Check for thinking state or response
    // Assuming the response will contain text. 
    // We can wait for a new message bubble that isn't the greeting and isn't our message

    // Wait for AI response
    // This is a loose check, just looking for any response after ours
    await expect(page.locator('.bg-surface').last()).toContainText(/./, { timeout: 30000 });

    console.log('Chat test completed successfully');
});
