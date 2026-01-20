# Frontend Testing Guide

## Overview

Comprehensive UI automation test suite for the Next.js frontend using:
- **Jest + React Testing Library** for component and integration tests
- **Playwright** for end-to-end (E2E) tests

## Test Structure

```
frontend/
├── __tests__/              # Component and integration tests
│   ├── components/         # Component tests
│   └── pages/             # Page integration tests
├── e2e/                   # E2E tests (Playwright)
│   ├── auth.spec.ts       # Authentication flows
│   ├── matches.spec.ts    # Match management flows
│   └── ratings.spec.ts    # Rating system flows
├── jest.config.js         # Jest configuration
├── jest.setup.js          # Jest setup file
└── playwright.config.ts   # Playwright configuration
```

## Quick Start

### Install Dependencies

```bash
cd frontend
npm install
```

### Run Component Tests (Jest)

```bash
# Run all tests
npm test

# Watch mode
npm run test:watch

# With coverage
npm run test:coverage
```

### Run E2E Tests (Playwright)

```bash
# Run all E2E tests
npm run test:e2e

# Run with UI mode (interactive)
npm run test:e2e:ui

# Run in headed mode (see browser)
npm run test:e2e:headed
```

## Test Types

### 1. Component Tests (Jest)

**Location:** `__tests__/components/`

Tests individual React components in isolation.

**Example:**
```typescript
// __tests__/components/Navbar.test.tsx
test('renders navbar with logo', () => {
  render(<Navbar />)
  expect(screen.getByText(/football players/i)).toBeInTheDocument()
})
```

**Coverage:**
- ✅ Navbar component
- ✅ Form components
- ✅ UI rendering
- ✅ User interactions

### 2. Integration Tests (Jest)

**Location:** `__tests__/pages/`

Tests page components with API mocking.

**Example:**
```typescript
// __tests__/pages/login.test.tsx
test('submits login form', async () => {
  render(<LoginPage />)
  await user.type(emailInput, 'test@example.com')
  await user.click(submitButton)
  expect(mockLogin).toHaveBeenCalled()
})
```

**Coverage:**
- ✅ Login page
- ✅ Register page
- ✅ Form validation
- ✅ API integration
- ✅ Error handling

### 3. E2E Tests (Playwright)

**Location:** `e2e/`

Tests complete user flows in real browser.

**Example:**
```typescript
// e2e/auth.spec.ts
test('should login successfully', async ({ page }) => {
  await page.goto('/login')
  await page.fill('input[type="email"]', 'test@example.com')
  await page.click('button:has-text("Sign in")')
  await expect(page).toHaveURL(/.*matches/)
})
```

**Coverage:**
- ✅ Authentication flows
- ✅ Match management flows
- ✅ Rating flows
- ✅ Navigation
- ✅ Cross-browser testing

## Test Coverage

### ✅ Component Tests
- Navbar rendering and navigation
- Form field rendering
- Button states
- Error message display

### ✅ Integration Tests
- Login form submission
- Registration form validation
- API error handling
- Form field validation

### ✅ E2E Tests
- User registration
- User login
- Create match
- Join match
- Complete match
- Rate players
- View user profiles

## Running Specific Tests

### Run Single Test File

```bash
# Component test
npm test -- Navbar.test.tsx

# E2E test
npm run test:e2e -- auth.spec.ts
```

### Run Tests Matching Pattern

```bash
# All auth tests
npm test -- auth

# All E2E tests
npm run test:e2e -- auth
```

## Configuration

### Jest Configuration (`jest.config.js`)

- Uses Next.js Jest preset
- Configured for TypeScript
- Path aliases (`@/*`) supported
- Coverage collection enabled

### Playwright Configuration (`playwright.config.ts`)

- Tests run on Chromium, Firefox, WebKit
- Auto-starts dev server
- HTML reporter enabled
- Screenshots on failure

## Mocking

### API Mocking

Tests mock API calls using:
- **Jest**: `jest.mock()` for component tests
- **Playwright**: `page.route()` for E2E tests

**Example:**
```typescript
// Mock API in Playwright
await page.route('**/api/v1/auth/login', async (route) => {
  await route.fulfill({
    status: 200,
    body: JSON.stringify({ access_token: 'test-token' }),
  })
})
```

### Next.js Router Mocking

Router is mocked in `jest.setup.js`:
```javascript
jest.mock('next/navigation', () => ({
  useRouter: () => ({ push: jest.fn() }),
}))
```

## Best Practices

1. **AAA Pattern**: Arrange-Act-Assert
2. **Test Isolation**: Each test is independent
3. **Realistic Data**: Use realistic test data
4. **Error Cases**: Test both success and failure paths
5. **Accessibility**: Test with screen readers in mind

## Continuous Integration

### GitHub Actions Example

```yaml
name: Frontend Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-node@v2
        with:
          node-version: '18'
      - run: |
          cd frontend
          npm install
          npm test
          npm run test:e2e
```

## Troubleshooting

### Tests Not Finding Components

- Ensure `@/*` path alias is configured
- Check `jest.config.js` moduleNameMapper

### Playwright Tests Failing

- Ensure dev server is running: `npm run dev`
- Check `baseURL` in `playwright.config.ts`
- Verify API mocks are correct

### Coverage Not Generating

- Run: `npm run test:coverage`
- Check `collectCoverageFrom` in `jest.config.js`

## Test Reports

### Jest Coverage

After running `npm run test:coverage`:
- HTML report: `coverage/lcov-report/index.html`
- Terminal summary shows coverage percentages

### Playwright Report

After running `npm run test:e2e`:
- HTML report: `playwright-report/index.html`
- Screenshots: `test-results/` (on failures)

## Next Steps

1. Add more component tests for all components
2. Add visual regression tests
3. Add accessibility tests (a11y)
4. Add performance tests
5. Set up CI/CD pipeline

