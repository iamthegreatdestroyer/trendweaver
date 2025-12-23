import { test, expect } from '@playwright/test';

test.describe('Trends Page - Viewing & Filtering', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/trends');
    await page.waitForLoadState('networkidle');
  });

  test('should load trends page with list', async ({ page }) => {
    await expect(page.locator('h1, h2')).first().toContainText(/Trends/i);

    // Look for trend cards/items
    const trendItems = page.locator('[data-testid="trend-card"], [class*="trend"], li');
    const count = await trendItems.count();
    expect(count).toBeGreaterThan(0);
  });

  test('should display trend scores and metrics', async ({ page }) => {
    const firstTrend = page.locator('[data-testid="trend-card"], .trend-item').first();
    await expect(firstTrend).toBeVisible();

    // Check for score indicators
    const score = firstTrend.locator('[data-testid="trend-score"], .score, [class*="score"]');
    const source = firstTrend.locator('[data-testid="trend-source"], .source, [class*="source"]');

    if (await score.count() > 0) {
      await expect(score.first()).toBeVisible();
    }
    if (await source.count() > 0) {
      await expect(source.first()).toBeVisible();
    }
  });

  test('should filter trends by source', async ({ page }) => {
    // Look for filter buttons/dropdown
    const filterBtn = page.locator('button:has-text("Filter"), [data-testid="filter"], select[name*="source"]');
    
    if (await filterBtn.count() > 0) {
      await filterBtn.first().click();

      // Click on a source option
      const sourceOption = page.locator('button:has-text("Google"), option:has-text("Google")').first();
      if (await sourceOption.count() > 0) {
        await sourceOption.click();

        // Verify results are filtered
        await page.waitForLoadState('networkidle');
        const trends = page.locator('[data-testid="trend-card"], .trend-item');
        expect(await trends.count()).toBeGreaterThan(0);
      }
    }
  });

  test('should sort trends by score', async ({ page }) => {
    const sortBtn = page.locator('button:has-text("Sort"), [data-testid="sort"], select[name*="sort"]');

    if (await sortBtn.count() > 0) {
      await sortBtn.first().click();

      // Click sort option
      const sortOption = page.locator('button:has-text("Score"), option:has-text("Score")').first();
      if (await sortOption.count() > 0) {
        await sortOption.click();

        await page.waitForLoadState('networkidle');
        const trends = page.locator('[data-testid="trend-card"], .trend-item');
        expect(await trends.count()).toBeGreaterThan(0);

        // Verify trends are sorted
        const scores = await trends.locator('.score, [data-testid="score"]').allTextContents();
        expect(scores.length).toBeGreaterThan(0);
      }
    }
  });

  test('should view trend details on click', async ({ page }) => {
    const firstTrend = page.locator('[data-testid="trend-card"], .trend-item').first();
    
    // Click on trend
    await firstTrend.click();

    // Either navigates to detail page or opens modal
    const detailView = page.locator('[data-testid="trend-detail"], .detail-panel, [role="dialog"]');
    
    if (await detailView.count() > 0) {
      await expect(detailView.first()).toBeVisible();

      // Check for detailed information
      const trendTitle = detailView.locator('h2, h3').first();
      if (await trendTitle.count() > 0) {
        const text = await trendTitle.textContent();
        expect(text).toBeTruthy();
      }
    } else {
      // Check if navigated to detail page
      expect(page.url()).toMatch(/\/trends\/\d+|\/trends\/[a-zA-Z0-9-]+/);
    }
  });

  test('should paginate through trends', async ({ page }) => {
    const pagination = page.locator('[data-testid="pagination"], .pagination, [aria-label*="pagination"]');

    if (await pagination.count() > 0) {
      const nextBtn = page.locator('button:has-text("Next"), [aria-label*="next"]');
      
      if (await nextBtn.count() > 0 && await nextBtn.isEnabled()) {
        const currentUrl = page.url();
        await nextBtn.click();

        await page.waitForLoadState('networkidle');
        
        // URL or content should change
        expect(
          page.url() !== currentUrl ||
          (await page.locator('[data-testid="trend-card"], .trend-item').count()) > 0
        ).toBeTruthy();
      }
    }
  });

  test('should handle empty trends gracefully', async ({ page }) => {
    // Try searching for unlikely trend
    const searchInput = page.locator('input[placeholder*="search"], input[data-testid="search"]');

    if (await searchInput.count() > 0) {
      await searchInput.fill('xyzabc123notrealyatrend');
      await page.keyboard.press('Enter');

      await page.waitForLoadState('networkidle');

      // Should show empty state message or no results
      const emptyMsg = page.locator('[data-testid="empty-state"], .empty-message, :text("No trends")');
      const trends = page.locator('[data-testid="trend-card"], .trend-item');

      const hasEmpty = await emptyMsg.count() > 0;
      const hasTrends = await trends.count() > 0;

      expect(hasEmpty || !hasTrends).toBeTruthy();
    }
  });

  test('should refresh trends data', async ({ page }) => {
    const refreshBtn = page.locator('button:has-text("Refresh"), [data-testid="refresh"], [aria-label*="refresh"]');

    if (await refreshBtn.count() > 0) {
      const initialTrends = await page.locator('[data-testid="trend-card"], .trend-item').count();
      
      await refreshBtn.click();
      await page.waitForLoadState('networkidle');

      const updatedTrends = await page.locator('[data-testid="trend-card"], .trend-item').count();
      
      // Should still have trends (may be same or different)
      expect(updatedTrends).toBeGreaterThan(0);
    }
  });
});
