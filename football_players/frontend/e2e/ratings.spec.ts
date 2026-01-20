/**
 * E2E tests for rating system
 * Tests: rate players after match completion, view ratings
 */
import { test, expect } from '@playwright/test'

test.describe('Rating System', () => {
  test.beforeEach(async ({ page }) => {
    // Mock authentication
    await page.goto('/login')
    await page.evaluate(() => {
      document.cookie = 'access_token=test-token; path=/'
    })

    // Mock user data
    await page.route('**/api/v1/users/me', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          id: 1,
          name: 'Test User',
          email: 'test@example.com',
          city: 'Test City',
          avg_rating: 4.5,
          matches_count: 10,
          created_at: new Date().toISOString(),
        }),
      })
    })
  })

  test('should allow rating players after match completion', async ({ page }) => {
    const matchId = 1

    // Mock completed match
    await page.route(`**/api/v1/matches/${matchId}`, async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          id: matchId,
          creator_id: 1,
          creator_name: 'Test User',
          city: 'Test City',
          location: { lat: 51.5074, lng: -0.1278 },
          date_time: new Date().toISOString(),
          required_players: 3,
          status: 'COMPLETED',
          current_players: 3,
          players: [
            { user_id: 1, name: 'Test User', joined_at: new Date().toISOString() },
            { user_id: 2, name: 'Player 2', joined_at: new Date().toISOString() },
            { user_id: 3, name: 'Player 3', joined_at: new Date().toISOString() },
          ],
          created_at: new Date().toISOString(),
        }),
      })
    })

    // Mock create rating API
    await page.route('**/api/v1/ratings', async (route) => {
      await route.fulfill({
        status: 201,
        contentType: 'application/json',
        body: JSON.stringify({
          id: 1,
          match_id: matchId,
          from_user_id: 1,
          from_user_name: 'Test User',
          to_user_id: 2,
          to_user_name: 'Player 2',
          stars: 5,
          created_at: new Date().toISOString(),
        }),
      })
    })

    await page.goto(`/matches/${matchId}`)

    // Click rate player button
    await page.click('button:has-text("Rate Player")')

    // Click 5 stars
    const stars = page.locator('button:has-text("⭐")').nth(4)
    await stars.click()

    // Submit rating
    await page.click('button:has-text("Submit")')

    // Should see success (rating submitted)
    await expect(page.locator('text=Rating...')).toBeVisible()
  })

  test('should display user ratings on profile page', async ({ page }) => {
    const userId = 2

    // Mock user profile
    await page.route(`**/api/v1/users/${userId}`, async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          id: userId,
          name: 'Player 2',
          email: 'player2@example.com',
          city: 'Test City',
          avg_rating: 4.5,
          matches_count: 10,
          created_at: new Date().toISOString(),
        }),
      })
    })

    // Mock ratings
    await page.route(`**/api/v1/ratings/users/${userId}`, async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify([
          {
            id: 1,
            match_id: 1,
            from_user_id: 1,
            from_user_name: 'Test User',
            to_user_id: userId,
            to_user_name: 'Player 2',
            stars: 5,
            created_at: new Date().toISOString(),
          },
          {
            id: 2,
            match_id: 2,
            from_user_id: 3,
            from_user_name: 'Player 3',
            to_user_id: userId,
            to_user_name: 'Player 2',
            stars: 4,
            created_at: new Date().toISOString(),
          },
        ]),
      })
    })

    await page.goto(`/users/${userId}`)

    // Should see ratings
    await expect(page.locator('text=Ratings Received')).toBeVisible()
    await expect(page.locator('text=From Test User')).toBeVisible()
    await expect(page.locator('text=From Player 3')).toBeVisible()
  })
})

