#!/bin/bash

# TechOps API Test Script using cURL
# Usage: bash test_techops_curl.sh

BASE_URL="http://127.0.0.1:8080/api/v1"

echo "=========================================="
echo "TechOps API Test Script"
echo "=========================================="
echo ""

# Test 1: TechOps Dashboard Metrics
echo "1. Testing TechOps Dashboard Metrics..."
curl -X POST "${BASE_URL}/dashboard/techOps" \
  -H "Content-Type: application/json" \
  -d '{
    "agents": "All Agents",
    "startDate": 1760511937,
    "endDate": 1760598337,
    "dateRange": "Last 24 Hours",
    "dataView": "model"
  }' | jq .

echo ""
echo "=========================================="
echo ""

# Test 2: TechOps Traces Table
echo "2. Testing TechOps Traces Table..."
curl -X POST "${BASE_URL}/dashboard/tracesTable" \
  -H "Content-Type: application/json" \
  -d '{
    "agents": "All Agents",
    "startDate": 1760511937,
    "endDate": 1760598337,
    "dateRange": "Last 24 Hours",
    "dataView": "table",
    "offset": 0,
    "pageSize": 25
  }' | jq .

echo ""
echo "=========================================="
echo ""

# Test 3: Get TechOps Filters
echo "3. Testing TechOps Filters..."
curl -X GET "${BASE_URL}/dashboard/techOpsFilters" | jq .

echo ""
echo "=========================================="
echo ""

# Test 4: Health Check
echo "4. Testing Health Check..."
curl -X GET "${BASE_URL}/health" | jq .

echo ""
echo "=========================================="
echo ""

# Test 5: Root Endpoint
echo "5. Testing Root Endpoint..."
curl -X GET "${BASE_URL}/" | jq .

echo ""
echo "=========================================="
echo "All tests completed!"
echo "=========================================="


