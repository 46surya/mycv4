from datetime import datetime
from utils.telemetry import get_logger
from fastapi import APIRouter, HTTPException
from schemas.finops_schemas import RequestTrendFullResponse
from schemas.finops_schemas import ChatCompletionsResponse, LangWatchFilterRequest, LangWatchOverviewResponse, LangWatchRequestTrendResponse, LangWatchSpendTrendResponse, UserFilterRequest
from utils.finops_utils import filterPayload
from plugins.langwatch_plugin import fetch_langwatch_api_model_usage, fetch_langwatch_chat_completions, fetch_langwatch_overview_metrics, fetch_langwatch_previous_month_metrics, fetch_langwatch_request_trend, fetch_langwatch_spend_trend
from services.langwatch_services import format_langwatch_api_model_usage_response, format_langwatch_chat_completions_response, format_langwatch_overview_response, format_langwatch_request_trend_response, format_langwatch_spend_trend_response
from services.openai_services import format_agent_analytics, format_agent_artifacts, format_chat_completion, format_openai_finops_response, format_openai_models_response, format_request_trend_response, format_spend_categories_response, format_spend_trend_response
from plugins.openai_plugin import fetch_agent_analytics, fetch_agent_artifacts, fetch_chat_completion, fetch_completions_usage, fetch_openai_models, fetch_spend_categories, openai_service, request_trend_weekly_usage, spend_trend_usage

logger = get_logger(__name__)

router = APIRouter(
    prefix= "/dashboard",
    tags=["FinOps Dashboard"]
)

@router.post("/finops", summary="Get OpenAI FinOps Data")
def get_openai_finops_data(request: UserFilterRequest):
    """
    Fetches and returns cost and usage data from OpenAI for the FinOps dashboard.
    
    Returns:
        A formatted JSON response with cost and usage metrics.
    """
    try:
        start_date = request.startDate
        end_date = request.endDate
        # date_range = request.dateRange

        cost_response, completion_response, percentage_cost_response, percentage_completion_response = openai_service(start_date, end_date)
        response = format_openai_finops_response(cost_response, completion_response, percentage_cost_response, percentage_completion_response)
        return response
    except Exception as e:
        # Log here if you have centralized logging
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to fetch FinOps data: {str(e)}"
        )

@router.get("/request-trend", response_model = RequestTrendFullResponse) 
def fetch_request_trend():
    try:
        request_trend_response = request_trend_weekly_usage()
        response = format_request_trend_response(request_trend_response)
        return response
    except Exception as e:
        # Log here if you have centralized logging
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to fetch FinOps request trend data: {str(e)}"
        )
    
    
@router.post("/spend-trend")
def fetch_spend_trend(request: UserFilterRequest):
    """
    Fetches spend trend data with dynamic granularity based on date range.
    
    - 1 day (24 hours) -> Hourly breakdown
    - 1-30 days -> Daily breakdown  
    - 31-180 days -> Weekly breakdown
    
    Args:
        request: Filter request with start date and end date
    
    Returns:
        A formatted JSON response with spend trend at appropriate granularity.
    """
    try:
        start_date = request.startDate
        end_date = request.endDate
        
        spend_trend_response = spend_trend_usage(start_date, end_date)
        response = format_spend_trend_response(spend_trend_response)
        return response 
    except Exception as e:       
        logger.exception("Error occurred while fetching spend trend data.")
        raise HTTPException(
            status_code=500,
            detail=f"An unexpected error occurred while retrieving spend trend data: {str(e)}"
        )


@router.post("/chat-completions")
def perform_agent_chat_completion(request: UserFilterRequest):
    """
    Fetches chat completion data with date-wise token breakdown.
    
    Args:
        request: Filter request with start date and end date
    
    Returns:
        A formatted JSON response with daily token usage (input, output, total) and summary.
    """
    try:
        start_date = request.startDate
        end_date = request.endDate
        
        chat_completion_data = fetch_chat_completion(start_date, end_date)
        response = format_chat_completion(chat_completion_data)
        return response
    except Exception as e:       
        logger.exception("Error occurred while fetching chat completions data.")
        raise HTTPException(
            status_code=500,
            detail=f"An unexpected error occurred while retrieving chat completions data: {str(e)}"
        )
        

@router.post("/agent-analytics")
def analyzeAgentOperations(request: UserFilterRequest):
    """
    Fetches agent analytics data from OpenAI for embeddings, moderations, 
    web searches, and file searches.
    
    Args:
        request: Filter request with start date and end date
    
    Returns:
        A formatted JSON response with all four API capabilities in a single response.
    """
    try:
        start_date = request.startDate
        end_date = request.endDate
        
        analytics_data = fetch_agent_analytics(start_date, end_date)
        response = format_agent_analytics(analytics_data)
        return response
    except Exception as e:       
        logger.exception("Error occurred while fetching agent analytics data.")
        raise HTTPException(
            status_code=500,
            detail=f"An unexpected error occurred while retrieving agent analytics data: {str(e)}"
        )
        

@router.get("/")
def generateAgentArtifacts():
    try:
        artifacts_data = fetch_agent_artifacts()
        response = format_agent_artifacts(artifacts_data)
        return response
    except Exception as e:       
        logger.exception("Error occurred while fetching spend trend data.")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while retrieving spend trend data."
        )
@router.post("/spendcategories")
def get_spend_categories(request: UserFilterRequest):
    """
    Fetches model-wise spending data including cost and requests from OpenAI.
    
    Args:
        request: Filter request with start date, end date, and date range
    
    Returns:
        A formatted JSON response with model-wise cost, requests, and token usage.
    """
    try:
        start_date = request.startDate
        end_date = request.endDate
        
        spend_data = fetch_spend_categories(start_date, end_date)
        response = format_spend_categories_response(spend_data)
        return response
    except Exception as e:
        logger.exception("Error occurred while fetching spend categories data.")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch spend categories data: {str(e)}"
        )

@router.get("/finopsFilters")
def finopsFilter():
    """
    Fetches all available models from OpenAI and returns filters for FinOps dashboard.
    
    Returns:
        A formatted JSON response with models and agents for filter dropdowns.
    """
    try:
        models_data = fetch_openai_models()
        response = format_openai_models_response(models_data)
        return response
    except Exception as e:
        logger.exception("Error occurred while fetching FinOps filters data.")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch FinOps filters data: {str(e)}"
        )

@router.post("/langwatch/finops", response_model=LangWatchOverviewResponse, summary="Get LangWatch Overview Metrics")
def get_langwatch_overview(request: LangWatchFilterRequest):
    """
    Fetches overview metrics from LangWatch including:
    - Total cost
    - Total tokens
    - Prompt tokens
    - Completion tokens
    - Total requests
    
    Returns:
        A formatted JSON response with LangWatch metrics.
    """
    try:
        start_date = request.startDate
        end_date = request.endDate
        date_range = request.dateRange
        current_metrics = fetch_langwatch_overview_metrics(start_date, end_date)
        previous_metrics = fetch_langwatch_previous_month_metrics(start_date, end_date)
        
        response = format_langwatch_overview_response(date_range, current_metrics, previous_metrics)
        return response
    except Exception as e:
        logger.exception("Error occurred while fetching LangWatch overview data.")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch LangWatch overview data: {str(e)}"
        )


@router.get("/langwatch/spend-trend", response_model=LangWatchSpendTrendResponse, summary="Get LangWatch Spend Trend")
def get_langwatch_spend_trend():
    """
    Fetches last 9 months spend trend from LangWatch.
    
    Returns:
        A formatted JSON response with monthly spend trend data.
    """
    try:
        spend_trend_data = fetch_langwatch_spend_trend()
        response = format_langwatch_spend_trend_response(spend_trend_data)
        return response
    except Exception as e:
        logger.exception("Error occurred while fetching LangWatch spend trend data.")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch LangWatch spend trend: {str(e)}"
        )


@router.get("/langwatch/request-trend", response_model=LangWatchRequestTrendResponse, summary="Get LangWatch Request Trend")
def get_langwatch_request_trend():
    """
    Fetches last 7 days request trend from LangWatch.
    
    Returns:
        A formatted JSON response with daily request trend data.
    """
    try:
        request_trend_data = fetch_langwatch_request_trend()
        response = format_langwatch_request_trend_response(request_trend_data)
        return response
    except Exception as e:
        logger.exception("Error occurred while fetching LangWatch request trend data.")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch LangWatch request trend: {str(e)}"
        )


@router.post("/langwatch/apimodelusage", summary="Get API Model Usage by Date")
def get_api_model_usage(request: LangWatchFilterRequest):
    """
    Fetches API/Model usage data showing requests and costs per model for a specific date.
    
    """
    try:
        start_date = request.startDate
        end_date = request.endDate
        
        # Fetch data for the specific date
        model_usage_data = fetch_langwatch_api_model_usage(start_date, end_date)
        response = format_langwatch_api_model_usage_response(model_usage_data, start_date, end_date)
        return response
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Error occurred while fetching API model usage data.")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch API model usage: {str(e)}"
        )


@router.get("/langwatch/chat-completions", response_model=ChatCompletionsResponse, summary="Get Chat Completions Chart Data")
def get_chat_completions():
    """
    Fetches daily chat completions data from LangWatch for chart visualization.
    Returns last 15 days of chat completion data.
    
    Returns:
        A formatted JSON response with daily completions data including:
        - Requests per day
        - Input/output tokens per day
        - Cost per day
        - Summary statistics
    """
    try:
        completions_data = fetch_langwatch_chat_completions(days=15)
        response = format_langwatch_chat_completions_response(completions_data)
        return response
    except Exception as e:
        logger.exception("Error occurred while fetching chat completions data.")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch chat completions data: {str(e)}"
        )
        
@router.get("/langwatch/finopsFilters")
def finopsFilter():
    try:
        return filterPayload
    except Exception as e:
        logger.exception("Error occurred while fetching chat completions data.")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch chat completions data: {str(e)}"
        )