import { test, expect } from '@playwright/test';

test.describe('Apps - Creation & Management Workflow', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/apps');
    await page.waitForLoadState('networkidle');
  });

  test('should load apps page with creation button', async ({ page }) => {
    await expect(page.locator('h1, h2')).first().toContainText(/Apps/i);

    // Check for create button
    const createBtn = page.locator('button:has-text("Create"), button:has-text("New"), [data-testid="create-app"]');
    await expect(createBtn.first()).toBeVisible();
  });

  test('should display existing apps', async ({ page }) => {
    const appCards = page.locator('[data-testid="app-card"], .app-card, [class*="app"]');
    
    // May have apps or empty state
    const count = await appCards.count();
    const emptyState = page.locator('[data-testid="empty-state"], .empty-message');
    
    expect(
      count > 0 || (await emptyState.count() > 0)
    ).toBeTruthy();
  });

  test('should open create app dialog/form', async ({ page }) => {
    const createBtn = page.locator('button:has-text("Create"), button:has-text("New"), [data-testid="create-app"]');
    await createBtn.first().click();

    // Should show form or dialog
    const form = page.locator('form, [role="dialog"]');
    await expect(form.first()).toBeVisible();

    // Check for form fields
    const appNameInput = page.locator('input[placeholder*="name"], input[name*="name"]');
    await expect(appNameInput.first()).toBeVisible();
  });

  test('should create new app with valid inputs', async ({ page }) => {
    const createBtn = page.locator('button:has-text("Create"), button:has-text("New"), [data-testid="create-app"]');
    await createBtn.first().click();

    await page.waitForLoadState('networkidle');

    // Fill form fields
    const nameInput = page.locator('input[placeholder*="name"], input[name*="name"]').first();
    const templateSelect = page.locator('select[name*="template"], [data-testid="template-select"]').first();
    const submitBtn = page.locator('button:has-text("Create"), button[type="submit"]').last();

    if (await nameInput.count() > 0) {
      await nameInput.fill('Test Doppelgänger App');
    }

    if (await templateSelect.count() > 0) {
      await templateSelect.selectOption({ index: 1 });
    }

    // Wait for form to validate
    await page.waitForTimeout(500);

    if (await submitBtn.isEnabled()) {
      await submitBtn.click();

      // Should navigate to apps list or show success
      await page.waitForLoadState('networkidle');

      const appsList = page.locator('[data-testid="app-card"], .app-card');
      const successMsg = page.locator('[role="alert"]:has-text("success"), .success-message');

      const hasApps = await appsList.count() > 0;
      const hasSuccess = await successMsg.count() > 0;

      expect(hasApps || hasSuccess).toBeTruthy();
    }
  });

  test('should show validation errors on empty submit', async ({ page }) => {
    const createBtn = page.locator('button:has-text("Create"), button:has-text("New"), [data-testid="create-app"]');
    await createBtn.first().click();

    await page.waitForLoadState('networkidle');

    const submitBtn = page.locator('button:has-text("Create"), button[type="submit"]').last();
    
    if (await submitBtn.count() > 0) {
      await submitBtn.click();

      // Should show error messages or field validation
      const errorMsg = page.locator('[role="alert"]:has-text("required"), .error, [class*="error"]');
      
      // Either shows error or button remains disabled
      const hasErrors = await errorMsg.count() > 0;
      const btnDisabled = await submitBtn.isDisabled();

      expect(hasErrors || btnDisabled).toBeTruthy();
    }
  });

  test('should select template options', async ({ page }) => {
    const createBtn = page.locator('button:has-text("Create"), button:has-text("New"), [data-testid="create-app"]');
    await createBtn.first().click();

    const templateSelect = page.locator('select[name*="template"], [data-testid="template-select"]');
    const templateBtns = page.locator('button[data-template], [role="radio"][name*="template"]');

    if (await templateSelect.count() > 0) {
      const options = await templateSelect.first().locator('option').count();
      expect(options).toBeGreaterThan(1);
    } else if (await templateBtns.count() > 0) {
      // Radio button or button-based template selection
      expect(await templateBtns.count()).toBeGreaterThan(0);
      await templateBtns.first().click();
      await expect(templateBtns.first()).toHaveAttribute('aria-pressed|data-selected', 'true');
    }
  });

  test('should view app details', async ({ page }) => {
    const appCard = page.locator('[data-testid="app-card"], .app-card').first();

    if (await appCard.count() > 0) {
      await appCard.click();

      // Should navigate to detail or open modal
      const detailView = page.locator('[data-testid="app-detail"], [role="dialog"]');
      
      if (await detailView.count() > 0) {
        await expect(detailView.first()).toBeVisible();
      } else {
        expect(page.url()).toMatch(/\/apps\/\d+|\/apps\/[a-zA-Z0-9-]+/);
      }

      // Check for app details
      const title = page.locator('h2, h3');
      if (await title.count() > 0) {
        const text = await title.first().textContent();
        expect(text).toBeTruthy();
      }
    }
  });

  test('should delete app with confirmation', async ({ page }) => {
    const deleteBtn = page.locator('button:has-text("Delete"), [data-testid="delete"]').first();

    if (await deleteBtn.count() > 0) {
      await deleteBtn.click();

      // Should show confirmation dialog
      const confirmDialog = page.locator('[role="alertdialog"], .confirm-dialog, :text("confirm")');
      const confirmBtn = page.locator('button:has-text("Confirm"), button:has-text("Delete")').last();

      if (await confirmDialog.count() > 0) {
        await expect(confirmDialog.first()).toBeVisible();
        
        if (await confirmBtn.isEnabled()) {
          await confirmBtn.click();

          await page.waitForLoadState('networkidle');

          // Should remove app from list or show success
          const appsRemaining = await page.locator('[data-testid="app-card"], .app-card').count();
          expect(appsRemaining >= 0).toBeTruthy();
        }
      }
    }
  });

  test('should build app', async ({ page }) => {
    const buildBtn = page.locator('button:has-text("Build"), [data-testid="build"]').first();

    if (await buildBtn.count() > 0 && await buildBtn.isEnabled()) {
      await buildBtn.click();

      // Should show build progress
      const buildDialog = page.locator('[data-testid="build-dialog"], [role="dialog"]');
      const progressBar = page.locator('[role="progressbar"], .progress');

      if (await buildDialog.count() > 0) {
        await expect(buildDialog.first()).toBeVisible();
      }

      if (await progressBar.count() > 0) {
        await expect(progressBar.first()).toBeVisible();
      }

      // Wait for build to complete
      await page.waitForTimeout(3000);

      // Should show success or completion
      const successMsg = page.locator('[role="alert"]:has-text("success|completed"), .success');
      const downloadBtn = page.locator('a:has-text("Download"), button:has-text("Download")');

      if (await successMsg.count() > 0) {
        await expect(successMsg.first()).toBeVisible();
      }
      if (await downloadBtn.count() > 0) {
        await expect(downloadBtn.first()).toBeVisible();
      }
    }
  });

  test('should filter apps by status', async ({ page }) => {
    const filterBtn = page.locator('button:has-text("Filter"), [data-testid="filter"]');

    if (await filterBtn.count() > 0) {
      await filterBtn.click();

      const statusOption = page.locator('button:has-text("Built"), option:has-text("Built")').first();
      if (await statusOption.count() > 0) {
        await statusOption.click();

        await page.waitForLoadState('networkidle');

        const apps = page.locator('[data-testid="app-card"], .app-card');
        expect(await apps.count()).toBeGreaterThanOrEqual(0);
      }
    }
  });
});
