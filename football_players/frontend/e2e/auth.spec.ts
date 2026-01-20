/**
 * E2E tests for authentication flows
 * Tests: registration, login, logout, protected routes
 */
import { test, expect } from "@playwright/test";

test.describe("Authentication Flow", () => {
  test.beforeEach(async ({ page }) => {
    await page.goto("/");
  });

  test("should redirect to login when not authenticated", async ({ page }) => {
    await page.goto("/matches");
    await expect(page).toHaveURL(/.*login/);
  });

  test("should register new user successfully", async ({ page }) => {
    // Mock API response
    await page.route("**/api/v1/auth/register", async (route) => {
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          access_token: "test-token-123",
          token_type: "bearer",
        }),
      });
    });

    await page.goto("/register");

    // Fill registration form
    await page.fill('input[type="text"]', "Test User");
    await page.fill('input[type="email"]', "test@example.com");
    await page.fill('input[type="password"]', "password123");
    await page.fill('input[placeholder*="city"]', "Test City");
    await page.fill('input[placeholder*="OTP"]', "123456");

    // Submit form
    await page.click('button:has-text("Create account")');

    // Should redirect to matches page
    await expect(page).toHaveURL(/.*matches/);
  });

  test("should show error on duplicate email registration", async ({
    page,
  }) => {
    // Mock API error response
    await page.route("**/api/v1/auth/register", async (route) => {
      await route.fulfill({
        status: 400,
        contentType: "application/json",
        body: JSON.stringify({
          detail: "Email already registered",
        }),
      });
    });

    await page.goto("/register");

    await page.fill('input[type="text"]', "Test User");
    await page.fill('input[type="email"]', "existing@example.com");
    await page.fill('input[type="password"]', "password123");
    await page.fill('input[placeholder*="city"]', "Test City");
    await page.fill('input[placeholder*="OTP"]', "123456");

    await page.click('button:has-text("Create account")');

    // Should show error message
    await expect(page.locator("text=Email already registered")).toBeVisible();
  });

  test("should login with valid credentials", async ({ page }) => {
    // Mock API response
    await page.route("**/api/v1/auth/login", async (route) => {
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          access_token: "test-token-123",
          token_type: "bearer",
        }),
      });
    });

    await page.goto("/login");

    await page.fill('input[type="email"]', "test@example.com");
    await page.fill('input[type="password"]', "password123");
    await page.fill('input[placeholder*="OTP"]', "123456");

    await page.click('button:has-text("Sign in")');

    // Should redirect to matches
    await expect(page).toHaveURL(/.*matches/);
  });

  test("should show error on invalid login", async ({ page }) => {
    // Mock API error response
    await page.route("**/api/v1/auth/login", async (route) => {
      await route.fulfill({
        status: 401,
        contentType: "application/json",
        body: JSON.stringify({
          detail: "Incorrect email or password",
        }),
      });
    });

    await page.goto("/login");

    await page.fill('input[type="email"]', "test@example.com");
    await page.fill('input[type="password"]', "wrongpassword");
    await page.fill('input[placeholder*="OTP"]', "123456");

    await page.click('button:has-text("Sign in")');

    // Should show error
    await expect(
      page.locator("text=Incorrect email or password")
    ).toBeVisible();
  });

  test("should logout successfully", async ({ page }) => {
    // Mock authenticated state
    await page.goto("/login");
    await page.evaluate(() => {
      document.cookie = "access_token=test-token; path=/";
    });

    // Mock API to return user data
    await page.route("**/api/v1/users/me", async (route) => {
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          id: 1,
          name: "Test User",
          email: "test@example.com",
          city: "Test City",
          avg_rating: 4.5,
          matches_count: 10,
          created_at: new Date().toISOString(),
        }),
      });
    });

    await page.goto("/matches");
    await page.click('button:has-text("Logout")');

    // Should redirect to login
    await expect(page).toHaveURL(/.*login/);
  });
});
