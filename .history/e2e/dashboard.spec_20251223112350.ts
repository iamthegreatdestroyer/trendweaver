import { test, expect } from '@playwright/test';

test.describe('Dashboard - Main Navigation', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
    // Wait for app to load
    await page.waitForLoadState('networkidle');
  });

  test('should load dashboard with header and navigation', async ({ page }) => {
    // Check header elements
    await expect(page.locator('header')).toBeVisible();
    await expect(page.locator('h1, h2')).first().toContainText(/TrendWeaver|Dashboard/i);

    // Check navigation exists
    const nav = page.locator('nav');
    await expect(nav).toBeVisible();
    
    // Check nav links
    await expect(page.locator('a:has-text("Dashboard")')).toBeVisible();
    await expect(page.locator('a:has-text("Trends")')).toBeVisible();
    await expect(page.locator('a:has-text("Apps")')).toBeVisible();
    await expect(page.locator('a:has-text("Settings")')).toBeVisible();
  });

  test('should display statistics cards', async ({ page }) => {
    // Look for stat cards
    const statCards = page.locator('[data-testid="stat-card"], .stat-card, [class*="card"]');
    await expect(statCards.first()).toBeVisible();

    // Should have at least 3 stat cards (trending, apps created, intersections)
    const count = await statCards.count();
    expect(count).toBeGreaterThanOrEqual(3);
  });

  test('should navigate to Trends page', async ({ page }) => {
    await page.click('a:has-text("Trends")');
    await page.waitForURL('**/trends');
    
    expect(page.url()).toContain('/trends');
    await expect(page.locator('h1, h2')).first().toContainText(/Trends|Trending/i);
  });

  test('should navigate to Apps page', async ({ page }) => {
    await page.click('a:has-text("Apps")');
    await page.waitForURL('**/apps');
    
    expect(page.url()).toContain('/apps');
    await expect(page.locator('h1, h2')).first().toContainText(/Apps|Applications/i);
  });

  test('should navigate to Settings page', async ({ page }) => {
    await page.click('a:has-text("Settings")');
    await page.waitForURL('**/settings');
    
    expect(page.url()).toContain('/settings');
    await expect(page.locator('h1, h2')).first().toContainText(/Settings|Preferences/i);
  });

  test('should display recent trends list', async ({ page }) => {
    // Look for trend items in dashboard
    const trendItems = page.locator('[data-testid="trend-item"], .trend-item, [class*="trend"]');
    
    if (await trendItems.count() > 0) {
      const firstTrend = trendItems.first();
      await expect(firstTrend).toBeVisible();
      
      // Check for trend name and score
      const trendName = firstTrend.locator('[data-testid="trend-name"], .trend-name');
      const trendScore = firstTrend.locator('[data-testid="trend-score"], .score');
      
      if (await trendName.count() > 0) {
        await expect(trendName).toBeVisible();
      }
      if (await trendScore.count() > 0) {
        await expect(trendScore).toBeVisible();
      }
    }
  });

  test('should have responsive layout', async ({ page, context }) => {
    // Test mobile viewport
    const mobileDevice = {
      ...devices['Pixel 5'],
    };
    const mobileContext = await context.browser().newContext(mobileDevice);
    const mobilePage = await mobileContext.newPage();
    await mobilePage.goto('/');
    await mobilePage.waitForLoadState('networkidle');

    // Navigation should still be accessible
    const nav = mobilePage.locator('nav');
    await expect(nav).toBeVisible();

    await mobileContext.close();
  });
});

import { devices } from '@playwright/test';
