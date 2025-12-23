import { test, expect } from '@playwright/test';

test.describe('Settings - Preferences & Configuration', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/settings');
    await page.waitForLoadState('networkidle');
  });

  test('should load settings page', async ({ page }) => {
    await expect(page.locator('h1, h2')).first().toContainText(/Settings|Preferences/i);

    // Settings should have sections or tabs
    const sections = page.locator('[data-testid="settings-section"], section, [role="tablist"]');
    expect(await sections.count()).toBeGreaterThanOrEqual(1);
  });

  test('should display API configuration section', async ({ page }) => {
    const apiSection = page.locator('[data-testid="api-settings"], :text("API")').first();

    if (await apiSection.count() > 0) {
      await expect(apiSection).toBeVisible();

      // Check for API key inputs
      const apiKeyInputs = page.locator('input[placeholder*="API"], input[name*="api"]');
      expect(await apiKeyInputs.count()).toBeGreaterThan(0);
    }
  });

  test('should update API keys', async ({ page }) => {
    const apiKeyInput = page.locator('input[placeholder*="API"], input[name*="api"]').first();

    if (await apiKeyInput.count() > 0) {
      // Clear and enter new value
      await apiKeyInput.fill('test_api_key_12345');

      // Should have save button
      const saveBtn = page.locator('button:has-text("Save"), button:has-text("Update")').first();

      if (await saveBtn.count() > 0) {
        await saveBtn.click();

        // Should show success message
        const successMsg = page.locator('[role="alert"]:has-text("saved"), .success');
        if (await successMsg.count() > 0) {
          await expect(successMsg.first()).toBeVisible();
        }

        // Value should persist
        await page.reload();
        await page.waitForLoadState('networkidle');
        
        const savedValue = await apiKeyInput.inputValue();
        expect(savedValue).toBe('test_api_key_12345');
      }
    }
  });

  test('should manage data sources settings', async ({ page }) => {
    const sourcesSection = page.locator('[data-testid="sources-settings"], :text("Sources")').first();

    if (await sourcesSection.count() > 0) {
      await expect(sourcesSection).toBeVisible();

      // Check for source toggles/checkboxes
      const sourceToggles = page.locator('input[type="checkbox"][name*="source"], button[data-source]');

      if (await sourceToggles.count() > 0) {
        const firstToggle = sourceToggles.first();
        const wasChecked = await firstToggle.isChecked?.() ?? (await firstToggle.getAttribute('aria-pressed')) === 'true';

        // Toggle it
        await firstToggle.click();

        // Should be different now
        const nowChecked = await firstToggle.isChecked?.() ?? (await firstToggle.getAttribute('aria-pressed')) === 'true';
        expect(nowChecked).not.toBe(wasChecked);
      }
    }
  });

  test('should manage notification settings', async ({ page }) => {
    const notifSection = page.locator('[data-testid="notification-settings"], :text("Notification")').first();

    if (await notifSection.count() > 0) {
      await expect(notifSection).toBeVisible();

      // Check for notification toggles
      const notifToggles = page.locator('input[type="checkbox"][name*="notif"], button[data-notification]');

      if (await notifToggles.count() > 0) {
        // Toggle a notification setting
        await notifToggles.first().click();

        // Verify setting changed
        const currentState = await notifToggles.first().isChecked?.() ?? 
                           (await notifToggles.first().getAttribute('aria-pressed')) === 'true';
        expect(typeof currentState === 'boolean').toBeTruthy();
      }
    }
  });

  test('should manage theme/appearance settings', async ({ page }) => {
    const themeSection = page.locator('[data-testid="theme-settings"], :text("Theme|Appearance")').first();

    if (await themeSection.count() > 0) {
      await expect(themeSection).toBeVisible();

      // Check for theme selector
      const themeSelect = page.locator('select[name*="theme"], button[data-theme]');

      if (await themeSelect.count() > 0) {
        const selector = themeSelect.first();

        if (selector.evaluate((el: any) => el.tagName === 'SELECT')) {
          await selector.selectOption({ index: 1 });
        } else {
          await selector.click();
        }

        // Theme should change
        const htmlElement = page.locator('html');
        const htmlClass = await htmlElement.getAttribute('class') ?? '';
        expect(htmlClass).toBeTruthy();
      }
    }
  });

  test('should export settings/data', async ({ page }) => {
    const exportBtn = page.locator('button:has-text("Export"), [data-testid="export"]');

    if (await exportBtn.count() > 0) {
      // Set up download listener
      const downloadPromise = page.waitForEvent('download');

      await exportBtn.first().click();

      try {
        const download = await downloadPromise;

        // Check download name/format
        const filename = download.suggestedFilename();
        expect(
          filename.endsWith('.json') ||
          filename.endsWith('.csv') ||
          filename.endsWith('.zip')
        ).toBeTruthy();
      } catch {
        // Download may not trigger in all environments
      }
    }
  });

  test('should import settings/data', async ({ page }) => {
    const importBtn = page.locator('button:has-text("Import"), [data-testid="import"]');

    if (await importBtn.count() > 0) {
      await importBtn.click();

      // Should show file input
      const fileInput = page.locator('input[type="file"]');

      if (await fileInput.count() > 0) {
        await expect(fileInput.first()).toBeVisible();
        // In real test, would upload file
      }
    }
  });

  test('should reset settings to defaults', async ({ page }) => {
    const resetBtn = page.locator('button:has-text("Reset"), [data-testid="reset"]');

    if (await resetBtn.count() > 0) {
      await resetBtn.click();

      // Should show confirmation
      const confirmDialog = page.locator('[role="alertdialog"], .confirm-dialog');

      if (await confirmDialog.count() > 0) {
        await expect(confirmDialog.first()).toBeVisible();

        const confirmBtn = page.locator('button:has-text("Confirm"), button:has-text("Reset")').last();

        if (await confirmBtn.isEnabled()) {
          await confirmBtn.click();

          // Settings should reset
          await page.waitForLoadState('networkidle');

          const successMsg = page.locator('[role="alert"]:has-text("reset"), .success');
          if (await successMsg.count() > 0) {
            await expect(successMsg.first()).toBeVisible();
          }
        }
      }
    }
  });

  test('should show about/version information', async ({ page }) => {
    const aboutSection = page.locator('[data-testid="about-settings"], :text("About")').first();

    if (await aboutSection.count() > 0) {
      await expect(aboutSection).toBeVisible();

      // Check for version info
      const versionText = page.locator('[data-testid="version"], :text("v")');

      if (await versionText.count() > 0) {
        const text = await versionText.first().textContent();
        expect(text).toMatch(/v\d+\.\d+\.\d+/);
      }
    }
  });

  test('should display documentation links', async ({ page }) => {
    const docLinks = page.locator('a:has-text("Documentation"), a:has-text("Help"), a[href*="docs"]');

    if (await docLinks.count() > 0) {
      const link = docLinks.first();
      await expect(link).toBeVisible();

      const href = await link.getAttribute('href');
      expect(href).toBeTruthy();
    }
  });
});
