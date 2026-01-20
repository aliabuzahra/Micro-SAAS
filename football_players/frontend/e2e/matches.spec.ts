/**
 * E2E tests for match management
 * Tests: create match, list matches, join match, complete match
 */
import { test, expect } from "@playwright/test";

test.describe("Match Management", () => {
  test.beforeEach(async ({ page }) => {
    // Mock authentication
    await page.goto("/login");
    await page.evaluate(() => {
      document.cookie = "access_token=test-token; path=/";
    });

    // Mock user data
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
  });

  test("should display matches list", async ({ page }) => {
    // Mock matches API
    await page.route("**/api/v1/matches**", async (route) => {
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify([
          {
            id: 1,
            creator_id: 1,
            creator_name: "Test User",
            city: "Test City",
            location: { lat: 51.5074, lng: -0.1278 },
            date_time: new Date().toISOString(),
            required_players: 10,
            status: "OPEN",
            current_players: 5,
            players: [],
            created_at: new Date().toISOString(),
          },
        ]),
      });
    });

    await page.goto("/matches");

    // Should see matches
    await expect(page.locator("text=Matches")).toBeVisible();
    await expect(page.locator("text=Test City")).toBeVisible();
  });

  test("should filter matches by city", async ({ page }) => {
    await page.route("**/api/v1/matches?city=London**", async (route) => {
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify([
          {
            id: 1,
            creator_id: 1,
            creator_name: "Test User",
            city: "London",
            location: { lat: 51.5074, lng: -0.1278 },
            date_time: new Date().toISOString(),
            required_players: 10,
            status: "OPEN",
            current_players: 5,
            players: [],
            created_at: new Date().toISOString(),
          },
        ]),
      });
    });

    await page.goto("/matches");

    // Filter by city
    await page.fill('input[placeholder*="Filter by city"]', "London");
    await page.waitForTimeout(500); // Wait for debounce

    await expect(page.locator("text=London")).toBeVisible();
  });

  test("should create a new match", async ({ page }) => {
    // Mock create match API
    await page.route("**/api/v1/matches", async (route) => {
      if (route.request().method() === "POST") {
        await route.fulfill({
          status: 201,
          contentType: "application/json",
          body: JSON.stringify({
            id: 1,
            creator_id: 1,
            creator_name: "Test User",
            city: "New City",
            location: { lat: 51.5074, lng: -0.1278 },
            date_time: new Date().toISOString(),
            required_players: 10,
            status: "OPEN",
            current_players: 1,
            players: [],
            created_at: new Date().toISOString(),
          }),
        });
      }
    });

    await page.goto("/matches/create");

    // Fill create match form
    await page.fill('input[placeholder*="City"]', "New City");
    await page.fill('input[placeholder*="Latitude"]', "51.5074");
    await page.fill('input[placeholder*="Longitude"]', "-0.1278");
    await page.fill('input[type="datetime-local"]', "2024-12-31T12:00");
    await page.fill('input[type="number"]', "10");

    // Submit
    await page.click('button:has-text("Create Match")');

    // Should redirect to matches list
    await expect(page).toHaveURL(/.*matches/);
  });

  test("should join a match", async ({ page }) => {
    const matchId = 1;

    // Mock get match API
    await page.route(`**/api/v1/matches/${matchId}`, async (route) => {
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          id: matchId,
          creator_id: 2,
          creator_name: "Other User",
          city: "Test City",
          location: { lat: 51.5074, lng: -0.1278 },
          date_time: new Date().toISOString(),
          required_players: 10,
          status: "OPEN",
          current_players: 5,
          players: [],
          created_at: new Date().toISOString(),
        }),
      });
    });

    // Mock join match API
    await page.route(`**/api/v1/matches/${matchId}/join`, async (route) => {
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          id: matchId,
          creator_id: 2,
          creator_name: "Other User",
          city: "Test City",
          location: { lat: 51.5074, lng: -0.1278 },
          date_time: new Date().toISOString(),
          required_players: 10,
          status: "OPEN",
          current_players: 6,
          players: [
            {
              user_id: 1,
              name: "Test User",
              joined_at: new Date().toISOString(),
            },
          ],
          created_at: new Date().toISOString(),
        }),
      });
    });

    await page.goto(`/matches/${matchId}`);

    // Click join button
    await page.click('button:has-text("Join Match")');

    // Should see success (player count increased)
    await expect(page.locator("text=6/10")).toBeVisible();
  });

  test("should complete match as creator", async ({ page }) => {
    const matchId = 1;

    // Mock match where user is creator
    await page.route(`**/api/v1/matches/${matchId}`, async (route) => {
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          id: matchId,
          creator_id: 1, // Current user is creator
          creator_name: "Test User",
          city: "Test City",
          location: { lat: 51.5074, lng: -0.1278 },
          date_time: new Date().toISOString(),
          required_players: 10,
          status: "OPEN",
          current_players: 10,
          players: [],
          created_at: new Date().toISOString(),
        }),
      });
    });

    // Mock complete match API
    await page.route(`**/api/v1/matches/${matchId}/complete`, async (route) => {
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          id: matchId,
          creator_id: 1,
          creator_name: "Test User",
          city: "Test City",
          location: { lat: 51.5074, lng: -0.1278 },
          date_time: new Date().toISOString(),
          required_players: 10,
          status: "COMPLETED",
          current_players: 10,
          players: [],
          created_at: new Date().toISOString(),
        }),
      });
    });

    await page.goto(`/matches/${matchId}`);

    // Click complete button
    await page.click('button:has-text("Mark as Completed")');

    // Should see completed status
    await expect(page.locator("text=COMPLETED")).toBeVisible();
  });
});
