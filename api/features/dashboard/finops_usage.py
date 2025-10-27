"""
FinOps Usage API - OpenAI Organization Usage Integration
Provides cost analytics and usage monitoring for OpenAI API consumption
"""

import httpx
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel, Field
import os
from utils.telemetry import get_logger, get_tracer
from core.config import get_settings

# Import auth dependencies
from api.features.auth.dependencies import get_current_user, require_permission
from api.features.auth.models import UserInfo

logger = get_logger(__name__)
tracer = get_tracer(__name__)
settings = get_settings()

router = APIRouter(
    prefix="/finops",
    tags=["FinOps - Usage Analytics"]
)

# Pydantic models for FinOps usage
class UsageResult(BaseModel):
    """Usage result model."""
    project_id: Optional[str] = None
    num_model_requests: int = Field(..., description="Number of model requests")
    user_id: Optional[str] = None
    api_key_id: Optional[str] = None
    model: Optional[str] = None
    input_tokens: int = Field(..., description="Input tokens used")
    output_tokens: int = Field(..., description="Output tokens generated")
    input_cached_tokens: int = Field(0, description="Cached input tokens")
    input_uncached_tokens: int = Field(..., description="Uncached input tokens")

class UsageBucket(BaseModel):
    """Usage bucket model for time-based aggregation."""
    start_time: int = Field(..., description="Start time as Unix timestamp")
    end_time: int = Field(..., description="End time as Unix timestamp")
    start_time_iso: str = Field(..., description="Start time in ISO format")
    end_time_iso: str = Field(..., description="End time in ISO format")
    results: List[UsageResult] = Field(..., description="Usage results for this time bucket")

class UsageResponse(BaseModel):
    """OpenAI usage response model."""
    object: str = Field(..., description="Response object type")
    has_more: bool = Field(..., description="Whether there are more results")
    next_page: Optional[str] = Field(None, description="Next page token")
    data: List[UsageBucket] = Field(..., description="Usage data buckets")

class UsageSummary(BaseModel):
    """Usage summary with cost estimates."""
    total_requests: int = Field(..., description="Total API requests")
    total_input_tokens: int = Field(..., description="Total input tokens")
    total_output_tokens: int = Field(..., description="Total output tokens")
    total_tokens: int = Field(..., description="Total tokens (input + output)")
    estimated_cost_usd: float = Field(..., description="Estimated cost in USD")
    period_start: str = Field(..., description="Period start time")
    period_end: str = Field(..., description="Period end time")
    daily_breakdown: List[Dict[str, Any]] = Field(..., description="Daily usage breakdown")

# =============================================================================
# OPENAI API INTEGRATION
# =============================================================================

async def get_openai_usage(
    start_time: int,
    bucket_width: str = "1d",
    limit: int = 7
) -> UsageResponse:
    """
    Get OpenAI organization usage data.
    """
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        raise HTTPException(
            status_code=500,
            detail="OpenAI API key not configured"
        )
    
    url = "https://api.openai.com/v1/organization/usage/completions"
    params = {
        "start_time": start_time,
        "bucket_width": bucket_width,
        "limit": limit
    }
    headers = {
        "Authorization": f"Bearer {openai_api_key}",
        "Content-Type": "application/json"
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, headers=headers, timeout=30.0)
            response.raise_for_status()
            
            data = response.json()
            return UsageResponse(**data)
            
    except httpx.HTTPStatusError as e:
        logger.error("OpenAI API error", status_code=e.response.status_code, response=e.response.text)
        raise HTTPException(
            status_code=e.response.status_code,
            detail=f"OpenAI API error: {e.response.text}"
        )
    except Exception as e:
        logger.error("Failed to fetch OpenAI usage", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch usage data: {str(e)}"
        )

def calculate_estimated_cost(input_tokens: int, output_tokens: int, model: str = "gpt-4") -> float:
    """
    Calculate estimated cost based on token usage.
    Pricing as of 2024 (update as needed).
    """
    # GPT-4 pricing (per 1K tokens)
    pricing = {
        "gpt-4": {"input": 0.03, "output": 0.06},
        "gpt-4-turbo": {"input": 0.01, "output": 0.03},
        "gpt-3.5-turbo": {"input": 0.0015, "output": 0.002},
        "default": {"input": 0.03, "output": 0.06}  # Default to GPT-4 pricing
    }
    
    model_pricing = pricing.get(model, pricing["default"])
    
    input_cost = (input_tokens / 1000) * model_pricing["input"]
    output_cost = (output_tokens / 1000) * model_pricing["output"]
    
    return round(input_cost + output_cost, 4)

# =============================================================================
# FINOPS USAGE ENDPOINTS
# =============================================================================

@router.get("/usage/completions",
    summary="OpenAI Completions Usage",
    description="Get OpenAI organization completions usage with cost analysis",
    response_model=UsageResponse)
async def get_completions_usage(
    days: int = Query(7, description="Number of days to retrieve", ge=1, le=30),
    bucket_width: str = Query("1d", description="Time bucket width (1h, 1d)"),
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_FINOPS"))
):
    """
    Get OpenAI completions usage data for the specified number of days.
    Requires CAN_VIEW_FINOPS permission.
    """
    with tracer.start_as_current_span("get_completions_usage"):
        logger.info(
            "FinOps usage requested",
            user_id=current_user.id,
            days=days,
            bucket_width=bucket_width
        )
        
        # Calculate start time (X days ago)
        start_date = datetime.now(timezone.utc) - timedelta(days=days)
        start_time = int(start_date.timestamp())
        
        usage_data = await get_openai_usage(start_time, bucket_width, days)
        
        logger.info(
            "Usage data retrieved",
            buckets=len(usage_data.data),
            has_more=usage_data.has_more
        )
        
        return usage_data

@router.get("/usage/summary",
    summary="Usage Cost Summary",
    description="Get usage summary with cost estimates and analytics",
    response_model=UsageSummary)
async def get_usage_summary(
    days: int = Query(7, description="Number of days to analyze", ge=1, le=30),
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_FINOPS"))
):
    """
    Get comprehensive usage summary with cost estimates.
    Requires CAN_VIEW_FINOPS permission.
    """
    with tracer.start_as_current_span("get_usage_summary"):
        logger.info(
            "Usage summary requested",
            user_id=current_user.id,
            days=days
        )
        
        # Get usage data
        start_date = datetime.now(timezone.utc) - timedelta(days=days)
        start_time = int(start_date.timestamp())
        
        usage_data = await get_openai_usage(start_time, "1d", days)
        
        # Calculate totals and costs
        total_requests = 0
        total_input_tokens = 0
        total_output_tokens = 0
        daily_breakdown = []
        
        for bucket in usage_data.data:
            daily_requests = 0
            daily_input = 0
            daily_output = 0
            
            for result in bucket.results:
                daily_requests += result.num_model_requests
                daily_input += result.input_tokens
                daily_output += result.output_tokens
            
            total_requests += daily_requests
            total_input_tokens += daily_input
            total_output_tokens += daily_output
            
            daily_cost = calculate_estimated_cost(daily_input, daily_output)
            
            daily_breakdown.append({
                "date": bucket.start_time_iso[:10],  # YYYY-MM-DD
                "requests": daily_requests,
                "input_tokens": daily_input,
                "output_tokens": daily_output,
                "total_tokens": daily_input + daily_output,
                "estimated_cost_usd": daily_cost
            })
        
        total_cost = calculate_estimated_cost(total_input_tokens, total_output_tokens)
        
        summary = UsageSummary(
            total_requests=total_requests,
            total_input_tokens=total_input_tokens,
            total_output_tokens=total_output_tokens,
            total_tokens=total_input_tokens + total_output_tokens,
            estimated_cost_usd=total_cost,
            period_start=start_date.isoformat(),
            period_end=datetime.now(timezone.utc).isoformat(),
            daily_breakdown=daily_breakdown
        )
        
        logger.info(
            "Usage summary calculated",
            total_requests=total_requests,
            total_tokens=total_input_tokens + total_output_tokens,
            estimated_cost=total_cost
        )
        
        return summary

@router.get("/usage/trends",
    summary="Usage Trends Analysis",
    description="Get usage trends and forecasting analytics")
async def get_usage_trends(
    days: int = Query(30, description="Number of days for trend analysis", ge=7, le=90),
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_COST_OPTIMIZATION_INSIGHTS"))
):
    """
    Get usage trends and cost optimization insights.
    Requires CAN_VIEW_COST_OPTIMIZATION_INSIGHTS permission.
    """
    with tracer.start_as_current_span("get_usage_trends"):
        logger.info(
            "Usage trends requested",
            user_id=current_user.id,
            days=days
        )
        
        # Get usage data
        start_date = datetime.now(timezone.utc) - timedelta(days=days)
        start_time = int(start_date.timestamp())
        
        usage_data = await get_openai_usage(start_time, "1d", days)
        
        # Calculate trends
        daily_costs = []
        daily_requests = []
        daily_tokens = []
        
        for bucket in usage_data.data:
            bucket_requests = sum(r.num_model_requests for r in bucket.results)
            bucket_input = sum(r.input_tokens for r in bucket.results)
            bucket_output = sum(r.output_tokens for r in bucket.results)
            bucket_cost = calculate_estimated_cost(bucket_input, bucket_output)
            
            daily_costs.append(bucket_cost)
            daily_requests.append(bucket_requests)
            daily_tokens.append(bucket_input + bucket_output)
        
        # Calculate trends (simple moving averages and growth)
        avg_daily_cost = sum(daily_costs) / len(daily_costs) if daily_costs else 0
        avg_daily_requests = sum(daily_requests) / len(daily_requests) if daily_requests else 0
        avg_daily_tokens = sum(daily_tokens) / len(daily_tokens) if daily_tokens else 0
        
        # Calculate growth rate (last 7 days vs previous 7 days)
        if len(daily_costs) >= 14:
            recent_avg = sum(daily_costs[-7:]) / 7
            previous_avg = sum(daily_costs[-14:-7]) / 7
            cost_growth_rate = ((recent_avg - previous_avg) / previous_avg * 100) if previous_avg > 0 else 0
        else:
            cost_growth_rate = 0
        
        # Forecast next 7 days (simple linear projection)
        if len(daily_costs) >= 7:
            recent_trend = (daily_costs[-1] - daily_costs[-7]) / 7
            forecast_daily = max(0, daily_costs[-1] + recent_trend)
            forecast_weekly = forecast_daily * 7
        else:
            forecast_daily = avg_daily_cost
            forecast_weekly = forecast_daily * 7
        
        return {
            "period_days": days,
            "analysis_date": datetime.now(timezone.utc).isoformat(),
            "averages": {
                "daily_cost_usd": round(avg_daily_cost, 4),
                "daily_requests": round(avg_daily_requests, 1),
                "daily_tokens": round(avg_daily_tokens, 1)
            },
            "trends": {
                "cost_growth_rate_percent": round(cost_growth_rate, 2),
                "peak_daily_cost": max(daily_costs) if daily_costs else 0,
                "lowest_daily_cost": min(daily_costs) if daily_costs else 0
            },
            "forecasting": {
                "predicted_daily_cost_usd": round(forecast_daily, 4),
                "predicted_weekly_cost_usd": round(forecast_weekly, 4),
                "confidence": "low" if len(daily_costs) < 14 else "medium" if len(daily_costs) < 30 else "high"
            },
            "optimization_insights": [
                {
                    "category": "cost_efficiency",
                    "insight": f"Average daily cost: ${avg_daily_cost:.4f}",
                    "recommendation": "Monitor token usage patterns for optimization opportunities"
                },
                {
                    "category": "usage_pattern",
                    "insight": f"Daily request volume: {avg_daily_requests:.1f} requests",
                    "recommendation": "Consider batching requests during low-usage periods"
                }
            ]
        }

@router.get("/cost/breakdown",
    summary="Cost Breakdown Analysis",
    description="Get detailed cost breakdown by model and time period")
async def get_cost_breakdown(
    days: int = Query(7, description="Number of days to analyze", ge=1, le=30),
    group_by: str = Query("day", description="Group by: day, model, project"),
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_FINOPS"))
):
    """
    Get detailed cost breakdown with multiple grouping options.
    Requires CAN_VIEW_FINOPS permission.
    """
    with tracer.start_as_current_span("get_cost_breakdown"):
        logger.info(
            "Cost breakdown requested",
            user_id=current_user.id,
            days=days,
            group_by=group_by
        )
        
        # Get usage data
        start_date = datetime.now(timezone.utc) - timedelta(days=days)
        start_time = int(start_date.timestamp())
        
        usage_data = await get_openai_usage(start_time, "1d", days)
        
        breakdown = []
        total_cost = 0
        
        for bucket in usage_data.data:
            bucket_cost = 0
            bucket_requests = 0
            bucket_input = 0
            bucket_output = 0
            
            for result in bucket.results:
                cost = calculate_estimated_cost(
                    result.input_tokens, 
                    result.output_tokens, 
                    result.model or "gpt-4"
                )
                bucket_cost += cost
                bucket_requests += result.num_model_requests
                bucket_input += result.input_tokens
                bucket_output += result.output_tokens
            
            total_cost += bucket_cost
            
            if group_by == "day":
                breakdown.append({
                    "period": bucket.start_time_iso[:10],
                    "requests": bucket_requests,
                    "input_tokens": bucket_input,
                    "output_tokens": bucket_output,
                    "cost_usd": round(bucket_cost, 4),
                    "cost_percentage": 0  # Will calculate after total is known
                })
        
        # Calculate percentages
        for item in breakdown:
            if total_cost > 0:
                item["cost_percentage"] = round((item["cost_usd"] / total_cost) * 100, 2)
        
        return {
            "period_days": days,
            "group_by": group_by,
            "total_cost_usd": round(total_cost, 4),
            "breakdown": breakdown,
            "analysis_date": datetime.now(timezone.utc).isoformat()
        }

@router.get("/alerts/budget",
    summary="Budget Alerts",
    description="Get budget alerts and cost monitoring notifications")
async def get_budget_alerts(
    budget_limit_usd: float = Query(100.0, description="Monthly budget limit in USD"),
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_FINOPS"))
):
    """
    Get budget alerts based on current usage patterns.
    Requires CAN_VIEW_FINOPS permission.
    """
    with tracer.start_as_current_span("get_budget_alerts"):
        logger.info(
            "Budget alerts requested",
            user_id=current_user.id,
            budget_limit=budget_limit_usd
        )
        
        # Get current month usage
        start_of_month = datetime.now(timezone.utc).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        start_time = int(start_of_month.timestamp())
        
        usage_data = await get_openai_usage(start_time, "1d", 31)
        
        # Calculate month-to-date cost
        mtd_cost = 0
        for bucket in usage_data.data:
            for result in bucket.results:
                mtd_cost += calculate_estimated_cost(
                    result.input_tokens,
                    result.output_tokens,
                    result.model or "gpt-4"
                )
        
        # Calculate projections
        days_elapsed = (datetime.now(timezone.utc) - start_of_month).days + 1
        days_in_month = 30  # Approximate
        projected_monthly_cost = (mtd_cost / days_elapsed) * days_in_month
        
        # Generate alerts
        alerts = []
        
        budget_usage_percent = (mtd_cost / budget_limit_usd) * 100
        projected_usage_percent = (projected_monthly_cost / budget_limit_usd) * 100
        
        if budget_usage_percent > 80:
            alerts.append({
                "severity": "critical",
                "type": "budget_exceeded",
                "message": f"Current usage (${mtd_cost:.2f}) is {budget_usage_percent:.1f}% of monthly budget",
                "action_required": "Immediate review of usage patterns recommended"
            })
        elif budget_usage_percent > 60:
            alerts.append({
                "severity": "warning",
                "type": "budget_approaching",
                "message": f"Usage is {budget_usage_percent:.1f}% of monthly budget",
                "action_required": "Monitor usage closely"
            })
        
        if projected_usage_percent > 100:
            alerts.append({
                "severity": "warning",
                "type": "budget_projection",
                "message": f"Projected monthly cost (${projected_monthly_cost:.2f}) exceeds budget by {projected_usage_percent - 100:.1f}%",
                "action_required": "Consider usage optimization"
            })
        
        return {
            "budget_limit_usd": budget_limit_usd,
            "current_usage_usd": round(mtd_cost, 4),
            "budget_usage_percent": round(budget_usage_percent, 2),
            "projected_monthly_cost_usd": round(projected_monthly_cost, 4),
            "projected_usage_percent": round(projected_usage_percent, 2),
            "days_elapsed": days_elapsed,
            "alerts": alerts,
            "analysis_date": datetime.now(timezone.utc).isoformat()
        }

@router.get("/optimization/recommendations",
    summary="Cost Optimization Recommendations",
    description="Get AI-powered cost optimization recommendations")
async def get_optimization_recommendations(
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_COST_OPTIMIZATION_INSIGHTS"))
):
    """
    Get cost optimization recommendations based on usage patterns.
    Requires CAN_VIEW_COST_OPTIMIZATION_INSIGHTS permission.
    """
    with tracer.start_as_current_span("get_optimization_recommendations"):
        logger.info(
            "Optimization recommendations requested",
            user_id=current_user.id
        )
        
        # Get recent usage for analysis
        start_date = datetime.now(timezone.utc) - timedelta(days=14)
        start_time = int(start_date.timestamp())
        
        usage_data = await get_openai_usage(start_time, "1d", 14)
        
        # Analyze patterns and generate recommendations
        total_input = sum(r.input_tokens for bucket in usage_data.data for r in bucket.results)
        total_output = sum(r.output_tokens for bucket in usage_data.data for r in bucket.results)
        total_requests = sum(r.num_model_requests for bucket in usage_data.data for r in bucket.results)
        
        avg_input_per_request = total_input / total_requests if total_requests > 0 else 0
        avg_output_per_request = total_output / total_requests if total_requests > 0 else 0
        
        recommendations = []
        
        # Token optimization recommendations
        if avg_input_per_request > 1000:
            recommendations.append({
                "category": "token_optimization",
                "priority": "high",
                "title": "Optimize Input Token Usage",
                "description": f"Average input tokens per request: {avg_input_per_request:.0f}",
                "recommendation": "Consider prompt optimization, context trimming, or using more efficient models",
                "potential_savings_percent": 15
            })
        
        if avg_output_per_request > 500:
            recommendations.append({
                "category": "token_optimization", 
                "priority": "medium",
                "title": "Optimize Output Length",
                "description": f"Average output tokens per request: {avg_output_per_request:.0f}",
                "recommendation": "Use max_tokens parameter to limit response length where appropriate",
                "potential_savings_percent": 10
            })
        
        # Model selection recommendations
        if total_requests > 100:
            recommendations.append({
                "category": "model_selection",
                "priority": "medium",
                "title": "Consider Model Alternatives",
                "description": "High usage volume detected",
                "recommendation": "Evaluate using GPT-3.5-turbo for simpler tasks (up to 95% cost savings)",
                "potential_savings_percent": 50
            })
        
        # Usage pattern recommendations
        recommendations.append({
            "category": "usage_patterns",
            "priority": "low",
            "title": "Batch Processing",
            "description": "Optimize request timing",
            "recommendation": "Consider batching multiple requests or using async processing",
            "potential_savings_percent": 5
        })
        
        return {
            "analysis_period_days": 14,
            "usage_summary": {
                "total_requests": total_requests,
                "avg_input_tokens_per_request": round(avg_input_per_request, 1),
                "avg_output_tokens_per_request": round(avg_output_per_request, 1),
                "total_estimated_cost_usd": calculate_estimated_cost(total_input, total_output)
            },
            "recommendations": recommendations,
            "analysis_date": datetime.now(timezone.utc).isoformat()
        }
