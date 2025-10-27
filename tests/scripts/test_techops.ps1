# TechOps API Test Script using PowerShell
# Usage: .\test_techops.ps1

$BaseUrl = "http://127.0.0.1:8080/api/v1"

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "TechOps API Test Script" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Test 1: TechOps Dashboard Metrics
Write-Host "1. Testing TechOps Dashboard Metrics..." -ForegroundColor Yellow
$body1 = @{
    agents = "All Agents"
    startDate = 1760511937
    endDate = 1760598337
    dateRange = "Last 24 Hours"
    dataView = "model"
} | ConvertTo-Json

try {
    $response1 = Invoke-RestMethod -Uri "$BaseUrl/dashboard/techOps" `
        -Method Post `
        -ContentType "application/json" `
        -Body $body1
    
    Write-Host "✅ Success!" -ForegroundColor Green
    $response1 | ConvertTo-Json -Depth 10
} catch {
    Write-Host "❌ Error: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Test 2: TechOps Traces Table
Write-Host "2. Testing TechOps Traces Table..." -ForegroundColor Yellow
$body2 = @{
    agents = "All Agents"
    startDate = 1760511937
    endDate = 1760598337
    dateRange = "Last 24 Hours"
    dataView = "table"
    offset = 0
    pageSize = 25
} | ConvertTo-Json

try {
    $response2 = Invoke-RestMethod -Uri "$BaseUrl/dashboard/tracesTable" `
        -Method Post `
        -ContentType "application/json" `
        -Body $body2
    
    Write-Host "✅ Success!" -ForegroundColor Green
    $response2 | ConvertTo-Json -Depth 10
} catch {
    Write-Host "❌ Error: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Test 3: Get TechOps Filters
Write-Host "3. Testing TechOps Filters..." -ForegroundColor Yellow
try {
    $response3 = Invoke-RestMethod -Uri "$BaseUrl/dashboard/techOpsFilters" -Method Get
    
    Write-Host "✅ Success!" -ForegroundColor Green
    $response3 | ConvertTo-Json -Depth 10
} catch {
    Write-Host "❌ Error: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Test 4: Health Check
Write-Host "4. Testing Health Check..." -ForegroundColor Yellow
try {
    $response4 = Invoke-RestMethod -Uri "$BaseUrl/health" -Method Get
    
    Write-Host "✅ Success!" -ForegroundColor Green
    $response4 | ConvertTo-Json -Depth 10
} catch {
    Write-Host "❌ Error: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Test 5: Root Endpoint
Write-Host "5. Testing Root Endpoint..." -ForegroundColor Yellow
try {
    $response5 = Invoke-RestMethod -Uri "$BaseUrl/" -Method Get
    
    Write-Host "✅ Success!" -ForegroundColor Green
    $response5 | ConvertTo-Json -Depth 10
} catch {
    Write-Host "❌ Error: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "All tests completed!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan


