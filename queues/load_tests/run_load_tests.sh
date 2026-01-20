#!/bin/bash
# Load test runner script for Queue Management SaaS

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
API_KEY="${API_KEY:-}"
BASE_URL="${BASE_URL:-http://localhost:8000}"
USERS="${USERS:-100}"
SPAWN_RATE="${SPAWN_RATE:-10}"
DURATION="${DURATION:-5m}"

if [ -z "$API_KEY" ]; then
    echo -e "${RED}Error: API_KEY environment variable is required${NC}"
    echo "Usage: API_KEY=your_key ./run_load_tests.sh"
    exit 1
fi

echo -e "${GREEN}Starting load tests...${NC}"
echo "Base URL: $BASE_URL"
echo "Users: $USERS"
echo "Spawn Rate: $SPAWN_RATE users/second"
echo "Duration: $DURATION"
echo ""

# Test 1: General Queue Operations
echo -e "${YELLOW}Test 1: General Queue Operations (Mixed Workload)${NC}"
locust -f locustfile.py QueueUser \
    --host="$BASE_URL" \
    --users="$USERS" \
    --spawn-rate="$SPAWN_RATE" \
    --run-time="$DURATION" \
    --headless \
    --html=reports/general_operations.html \
    --api-key="$API_KEY" \
    --loglevel=INFO

# Test 2: Mass Queue Joins (10k concurrent)
echo -e "${YELLOW}Test 2: Mass Queue Joins (10k concurrent)${NC}"
# First, create a shared queue
QUEUE_RESPONSE=$(curl -s -X POST "$BASE_URL/queues" \
    -H "Authorization: Bearer $(curl -s -X POST "$BASE_URL/auth/token?api_key=$API_KEY" | jq -r '.access_token')" \
    -H "Content-Type: application/json" \
    -d '{"name": "load_test_mass_join"}')

QUEUE_ID=$(echo $QUEUE_RESPONSE | jq -r '.id')

if [ "$QUEUE_ID" != "null" ] && [ ! -z "$QUEUE_ID" ]; then
    locust -f locustfile.py MassJoinUser \
        --host="$BASE_URL" \
        --users=10000 \
        --spawn-rate=100 \
        --run-time="2m" \
        --headless \
        --html=reports/mass_joins.html \
        --api-key="$API_KEY" \
        --queue-id="$QUEUE_ID" \
        --loglevel=INFO
    echo -e "${GREEN}Mass join test completed${NC}"
else
    echo -e "${RED}Failed to create queue for mass join test${NC}"
fi

# Test 3: Concurrent Status Checks
echo -e "${YELLOW}Test 3: Concurrent Status Checks${NC}"
if [ ! -z "$QUEUE_ID" ]; then
    locust -f locustfile.py StatusCheckUser \
        --host="$BASE_URL" \
        --users=5000 \
        --spawn-rate=50 \
        --run-time="3m" \
        --headless \
        --html=reports/concurrent_status.html \
        --api-key="$API_KEY" \
        --queue-id="$QUEUE_ID" \
        --loglevel=INFO
    echo -e "${GREEN}Concurrent status test completed${NC}"
fi

# Test 4: Release Burst
echo -e "${YELLOW}Test 4: Release Burst${NC}"
if [ ! -z "$QUEUE_ID" ]; then
    locust -f locustfile.py ReleaseBurstUser \
        --host="$BASE_URL" \
        --users=1000 \
        --spawn-rate=20 \
        --run-time="2m" \
        --headless \
        --html=reports/release_burst.html \
        --api-key="$API_KEY" \
        --queue-id="$QUEUE_ID" \
        --loglevel=INFO
    echo -e "${GREEN}Release burst test completed${NC}"
fi

# Test 5: Spike Scenario
echo -e "${YELLOW}Test 5: Spike Scenario (Realistic Traffic Pattern)${NC}"
if [ ! -z "$QUEUE_ID" ]; then
    # Simulate traffic spike: gradual increase, peak, then decrease
    locust -f locustfile.py MassJoinUser \
        --host="$BASE_URL" \
        --users=5000 \
        --spawn-rate=200 \
        --run-time="5m" \
        --headless \
        --html=reports/spike_scenario.html \
        --api-key="$API_KEY" \
        --queue-id="$QUEUE_ID" \
        --loglevel=INFO
    echo -e "${GREEN}Spike scenario test completed${NC}"
fi

echo -e "${GREEN}All load tests completed!${NC}"
echo "Reports available in: reports/"

