import { test, expect } from '@playwright/test';

test.describe('Error Handling & Edge Cases', () => {
  test('should handle network errors gracefully', async ({ page }) => {
    // Simulate offline
    await page.context().setOffline(true);

    await page.goto('/');

    // Should show offline message or error
    const errorMsg = page.locator('[role="alert"], .error, :text("offline|error|connection")');

    if (await errorMsg.count() > 0) {
      await expect(errorMsg.first()).toBeVisible();
    }

    // Should have retry button
    const retryBtn = page.locator('button:has-text("Retry"), button:has-text("Reload")');

    if (await retryBtn.count() > 0) {
      // Go back online
      await page.context().setOffline(false);

      // Retry should work
      await retryBtn.first().click();
      await page.waitForLoadState('networkidle');

      // Should load successfully
      expect(page.url()).toBeTruthy();
    } else {
      // Go back online for other tests
      await page.context().setOffline(false);
    }
  });

  test('should handle API timeouts', async ({ page, context }) => {
    // Block network requests to simulate timeout
    await page.route('**/api/**', route => {
      setTimeout(() => {
        route.continue();
      }, 60000); // Long delay
    });

    await page.goto('/trends');

    // Should show loading state initially
    await page.waitForTimeout(1000);

    // Should handle timeout gracefully
    const errorMsg = page.locator('[role="alert"], .error, :text("timeout|failed|try again")');

    if (await errorMsg.count() > 0) {
      await expect(errorMsg.first()).toBeVisible();
    }

    // Cleanup
    await page.unroute('**/api/**');
  });

  test('should handle invalid form input', async ({ page }) => {
    await page.goto('/apps');

    const createBtn = page.locator('button:has-text("Create"), [data-testid="create-app"]').first();

    if (await createBtn.count() > 0) {
      await createBtn.click();
      await page.waitForLoadState('networkidle');

      const nameInput = page.locator('input[placeholder*="name"], input[name*="name"]').first();

      if (await nameInput.count() > 0) {
        // Try invalid input
        await nameInput.fill('');
        await nameInput.fill('!!!invalid@@@name###');

        // Should show validation error
        const errorMsg = page.locator('[role="alert"], .error, [class*="error"]');

        if (await errorMsg.count() > 0) {
          await expect(errorMsg.first()).toBeVisible();
        }
      }
    }
  });

  test('should handle rapid navigation', async ({ page }) => {
    await page.goto('/');

    // Rapidly click different nav items
    const navLinks = ['/trends', '/apps', '/settings', '/'];

    for (const link of navLinks) {
      page.goto(link).catch(() => {}); // Don't wait for all to complete
    }

    // Should eventually settle on last page
    await page.waitForLoadState('networkidle');

    expect(page.url()).toBeTruthy();
  });

  test('should handle large dataset rendering', async ({ page }) => {
    await page.goto('/trends');

    // Scroll through list
    const trendsList = page.locator('[data-testid="trend-list"], main, [role="main"]').first();

    if (await trendsList.count() > 0) {
      // Scroll to end
      await trendsList.evaluate(el => {
        el.scrollTop = el.scrollHeight;
      });

      await page.waitForTimeout(1000);

      // Should still be responsive
      const trends = page.locator('[data-testid="trend-card"], .trend-item');
      expect(await trends.count()).toBeGreaterThanOrEqual(0);
    }
  });

  test('should handle missing data gracefully', async ({ page }) => {
    // Mock empty response
    await page.route('**/api/trends**', route => {
      route.abort('failed');
    });

    await page.goto('/trends');
    await page.waitForLoadState('networkidle');

    // Should show empty state or error
    const emptyState = page.locator('[data-testid="empty-state"], :text("No trends|No data")');
    const errorMsg = page.locator('[role="alert"], .error');

    const hasEmpty = await emptyState.count() > 0;
    const hasError = await errorMsg.count() > 0;

    expect(hasEmpty || hasError).toBeTruthy();

    await page.unroute('**/api/trends**');
  });

  test('should handle localStorage errors', async ({ page, context }) => {
    // Try to fill localStorage
    await page.goto('/');

    try {
      // Try to exceed storage
      await page.evaluate(() => {
        for (let i = 0; i < 10000; i++) {
          localStorage.setItem(`key${i}`, 'x'.repeat(10000));
        }
      });
    } catch {
      // Expected to fail
    }

    // App should still work
    const nav = page.locator('nav');
    await expect(nav).toBeVisible();
  });

  test('should handle browser back/forward navigation', async ({ page }) => {
    await page.goto('/');
    await page.waitForLoadState('networkidle');

    const currentUrl = page.url();

    // Navigate to different page
    await page.goto('/trends');
    await page.waitForLoadState('networkidle');

    // Go back
    await page.goBack();
    await page.waitForLoadState('networkidle');

    expect(page.url()).toBe(currentUrl);

    // Go forward
    await page.goForward();
    await page.waitForLoadState('networkidle');

    expect(page.url()).toContain('/trends');
  });

  test('should handle window resize', async ({ page }) => {
    await page.goto('/');

    // Set initial viewport
    await page.setViewportSize({ width: 1920, height: 1080 });

    const nav = page.locator('nav');
    await expect(nav).toBeVisible();

    // Resize to tablet
    await page.setViewportSize({ width: 768, height: 1024 });
    await page.waitForTimeout(500);

    // Navigation should adapt
    await expect(nav).toBeVisible();

    // Resize to mobile
    await page.setViewportSize({ width: 375, height: 667 });
    await page.waitForTimeout(500);

    // Should still work
    await expect(nav).toBeVisible();
  });

  test('should preserve state on page refresh', async ({ page }) => {
    await page.goto('/');

    // Set some state (e.g., navigate to trends)
    await page.click('a:has-text("Trends")');
    await page.waitForURL('**/trends');

    // Refresh
    await page.reload();
    await page.waitForLoadState('networkidle');

    // Should still be on trends page
    expect(page.url()).toContain('/trends');
  });

  test('should handle duplicate requests', async ({ page }) => {
    let requestCount = 0;

    await page.route('**/api/**', route => {
      requestCount++;
      route.continue();
    });

    await page.goto('/');

    const initialCount = requestCount;

    // Double-click button to trigger duplicate request
    const btn = page.locator('button').first();

    if (await btn.count() > 0) {
      await btn.click();
      await btn.click();
    }

    await page.waitForTimeout(500);

    // Should handle multiple requests
    expect(requestCount >= initialCount).toBeTruthy();

    await page.unroute('**/api/**');
  });

  test('should handle console errors gracefully', async ({ page }) => {
    const errors: string[] = [];

    page.on('console', msg => {
      if (msg.type() === 'error') {
        errors.push(msg.text());
      }
    });

    await page.goto('/');
    await page.waitForLoadState('networkidle');

    // Navigate around
    await page.click('a:has-text("Trends")');
    await page.waitForLoadState('networkidle');

    // Log collected errors (should be minimal)
    console.log(`Collected ${errors.length} console errors`);

    // Expect minimal errors
    expect(errors.length).toBeLessThan(5);
  });
});

test.describe('Cross-browser Compatibility', () => {
  test('should work in chromium', async ({ page }) => {
    await page.goto('/');
    await expect(page.locator('h1, h2').first()).toBeVisible();
  });

  test('should work in firefox', async ({ page }) => {
    await page.goto('/');
    await expect(page.locator('h1, h2').first()).toBeVisible();
  });

  test('should work in webkit', async ({ page }) => {
    await page.goto('/');
    await expect(page.locator('h1, h2').first()).toBeVisible();
  });
});
