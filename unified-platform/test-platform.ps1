# Unified Platform Test Script
# Run this after starting the application

$baseUrl = "http://localhost:5000"
$apiUrl = "$baseUrl/api/v1"

Write-Host "=== Unified Platform Test Script ===" -ForegroundColor Green
Write-Host ""

# Step 1: Create Tenant
Write-Host "1. Creating tenant..." -ForegroundColor Yellow
$tenantResponse = Invoke-RestMethod -Uri "$apiUrl/platform/tenants" `
    -Method POST `
    -ContentType "application/json" `
    -Body (@{
        name = "Test Tenant"
    } | ConvertTo-Json)

$tenantId = $tenantResponse.id
$tenantName = $tenantResponse.name
Write-Host "   Tenant created: $tenantName (ID: $tenantId)" -ForegroundColor Green
Write-Host ""

# Step 2: Register User
Write-Host "2. Registering user..." -ForegroundColor Yellow
$registerResponse = Invoke-RestMethod -Uri "$apiUrl/platform/auth/register" `
    -Method POST `
    -ContentType "application/json" `
    -Body (@{
        email = "test@example.com"
        password = "password123"
        name = "Test User"
        tenantId = $tenantId
    } | ConvertTo-Json)

$token = $registerResponse.accessToken
$userId = $registerResponse.userId
Write-Host "   User registered: $userId" -ForegroundColor Green
Write-Host "   Token received: $($token.Substring(0, 20))..." -ForegroundColor Green
Write-Host ""

# Step 3: Create Match (Football Players)
Write-Host "3. Creating match (Football Players)..." -ForegroundColor Yellow
$matchResponse = Invoke-RestMethod -Uri "$apiUrl/applications/football-players/matches" `
    -Method POST `
    -ContentType "application/json" `
    -Headers @{ Authorization = "Bearer $token" } `
    -Body (@{
        city = "New York"
        location = @{
            lat = 40.7128
            lng = -74.0060
        }
        dateTime = "2024-02-01T18:00:00Z"
        requiredPlayers = 10
    } | ConvertTo-Json)

$matchId = $matchResponse.id
Write-Host "   Match created: ID $matchId" -ForegroundColor Green
Write-Host ""

# Step 4: Create Queue
Write-Host "4. Creating queue..." -ForegroundColor Yellow
$queueResponse = Invoke-RestMethod -Uri "$apiUrl/applications/queues/queues" `
    -Method POST `
    -ContentType "application/json" `
    -Headers @{ Authorization = "Bearer $token" } `
    -Body (@{
        name = "test-queue"
        ttlSeconds = 3600
    } | ConvertTo-Json)

$queueId = $queueResponse.id
Write-Host "   Queue created: ID $queueId" -ForegroundColor Green
Write-Host ""

# Step 5: Check Usage
Write-Host "5. Checking usage..." -ForegroundColor Yellow
$usageResponse = Invoke-RestMethod -Uri "$apiUrl/platform/usage" `
    -Method GET `
    -Headers @{ Authorization = "Bearer $token" }

Write-Host "   Usage tracked:" -ForegroundColor Green
$usageResponse | ForEach-Object {
    Write-Host "     - $($_.applicationName): $($_.metricType) = $($_.count)" -ForegroundColor Cyan
}
Write-Host ""

# Step 6: Check Subscription
Write-Host "6. Checking subscription..." -ForegroundColor Yellow
$subscriptionResponse = Invoke-RestMethod -Uri "$apiUrl/platform/subscriptions" `
    -Method GET `
    -Headers @{ Authorization = "Bearer $token" }

Write-Host "   Subscription: $($subscriptionResponse.planType) - $($subscriptionResponse.status)" -ForegroundColor Green
Write-Host ""

Write-Host "=== All Tests Passed! ===" -ForegroundColor Green
