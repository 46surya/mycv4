"""
LangWatch Traces Integration
Fetch and parse trace statistics from LangWatch API
"""
import os
import re
import asyncio
import aiohttp
import urllib3
import logging
import requests
from requests.adapters import HTTPAdapter
try:
    from requests.packages.urllib3.util.retry import Retry
except ImportError:
    from urllib3.util.retry import Retry
from dotenv import load_dotenv
from datetime import datetime, timedelta

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# LangWatch API configuration
KONG_API_URL = os.getenv("KONG_ENDPOINT")
API_KEY = os.getenv("KONG_API_KEY")

if not API_KEY:
    logger.warning("LANGWATCH_API_KEY not found in environment variables")

def get_headers():
    """Get headers for LangWatch API requests"""
    return {
        "Content-Type": "application/json",
        "apikey": API_KEY,
        "User-Agent": "PHTN-Middleware/1.0 (Azure-App-Service)",
        "Accept": "application/json"
    }

def get_requests_session():
    """adding retry logic to Get requests session for Azure deployment"""
    
    session = requests.Session()
    
    # Handle different urllib3 versions
    try:
        retry_strategy = Retry(
            total=3,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "POST"],  # New parameter name
            backoff_factor=1
        )
    except TypeError:
        # Fallback for older urllib3 versions
        retry_strategy = Retry(
            total=3,
            status_forcelist=[429, 500, 502, 503, 504],
            method_whitelist=["HEAD", "GET", "POST"],  # Old parameter name
            backoff_factor=1
        )
    
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    
    return session


def fetch_langwatch_overview_metrics(startDate, endDate):
    """
    Fetch overview metrics from LangWatch including total cost, tokens, and requests.
    
    Returns:
        dict: Response data from LangWatch API
    """
    url = f"{KONG_API_URL}/langwatch/analytics"
    headers = get_headers()
    
    payload = {
        "startDate": startDate * 1000,  # Convert to milliseconds
        "endDate": endDate * 1000,  # Convert to milliseconds
        "series": [
            {
                "metric": "metadata.trace_id",
                "aggregation": "cardinality"  # Count unique traces (requests)
            },
            {
                "metric": "performance.prompt_tokens",
                "aggregation": "sum"
            },
            {
                "metric": "performance.completion_tokens",
                "aggregation": "sum"
            },
            {
                "metric": "performance.total_tokens",
                "aggregation": "sum"
            },
            {
                "metric": "performance.total_cost",
                "aggregation": "sum"
            }
        ],
        "timeZone": "UTC",
        "granularity": "day",
        "timeScale": 1
    }
    try:
        session = get_requests_session()
        response = session.post(url, headers=headers, json=payload, verify=False, timeout=30)
        logger.info(f"LangWatch overview response status: {response.status_code}")
        response.raise_for_status()
        
        data = response.json()
        logger.info("Successfully retrieved LangWatch overview metrics")
        return data
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching LangWatch overview metrics: {e}")
        if hasattr(e, 'response') and e.response is not None:
            logger.error(f"Response status: {e.response.status_code}")
            logger.error(f"Response content: {e.response.text}")
        raise Exception(f"Failed to fetch LangWatch overview metrics: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error fetching LangWatch overview metrics: {e}", exc_info=True)
        raise Exception(f"Failed to fetch LangWatch overview metrics: {str(e)}")


def fetch_langwatch_previous_month_metrics(startDate, endDate):
    """
    Fetch previous period metrics from LangWatch for percentage comparison.
    
    Returns:
        dict: Response data from LangWatch API
    """
    url = f"{KONG_API_URL}/langwatch/analytics"
    headers = get_headers()
    
    start_date = datetime.fromtimestamp(startDate)
    end_date = datetime.fromtimestamp(endDate)
    
    delta = end_date - start_date
    
    previous_start = start_date - delta
    previous_end = end_date - delta
    
    prev_start_ts = int(previous_start.timestamp())
    prev_end_ts = int(previous_end.timestamp())
    
    payload = {
        "startDate": int(prev_start_ts * 1000),  # Convert to milliseconds
        "endDate": int(prev_end_ts * 1000),  # Convert to milliseconds
        "series": [
                {
                    "metric": "metadata.trace_id",
                    "aggregation": "cardinality"  # Count unique traces (requests)
                },
                {
                    "metric": "performance.total_cost",
                    "aggregation": "sum"
                }
            ],
        "timeZone": "UTC",
        "granularity": "day",      # ← CHANGED TO "month"
        "timeScale": 1
    }
    
    try:
        session = get_requests_session()
        response = session.post(url, headers=headers, json=payload, verify=False, timeout=30)
        logger.info(f"LangWatch previous month response status: {response.status_code}")
        response.raise_for_status()
        
        data = response.json()
        logger.info("Successfully retrieved LangWatch previous month metrics")
        return data
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching LangWatch previous month metrics: {e}")
        if hasattr(e, 'response') and e.response is not None:
            logger.error(f"Response status: {e.response.status_code}")
            logger.error(f"Response content: {e.response.text}")
        raise Exception(f"Failed to fetch LangWatch previous month metrics: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error fetching LangWatch previous month metrics: {e}", exc_info=True)
        raise Exception(f"Failed to fetch LangWatch previous month metrics: {str(e)}")


def fetch_langwatch_spend_trend():
    """
    Fetch last 9 months spend trend from LangWatch.
    
    Returns:
        dict: Response data from LangWatch API with monthly spend data
    """
    url = f"{KONG_API_URL}/langwatch/analytics"
    headers = get_headers()
    
    # Get last 9 months data
    end_date = datetime.now()
    start_date = end_date - timedelta(days=270)  # Approximately 9 months
    
    payload = {
        "startDate": int(start_date.timestamp() * 1000),  # Convert to milliseconds
        "endDate": int(end_date.timestamp() * 1000),  # Convert to milliseconds
        "series": [
            {
                "metric": "performance.total_cost",
                "aggregation": "sum"
            }
        ],
        "timeZone": "UTC",
        "granularity": "month",
        "timeScale": 1
    }
    
    try:
        logger.info(f"Fetching LangWatch spend trend from {start_date} to {end_date}...")
        logger.info(f"LangWatch URL: {url}")
        logger.info(f"LangWatch Headers: {headers}")
        logger.info(f"LangWatch Payload: {payload}")
        
        session = get_requests_session()
        response = session.post(url, headers=headers, json=payload, verify=False, timeout=30)
        logger.info(f"LangWatch Response Status: {response.status_code}")
        logger.info(f"LangWatch Response Headers: {dict(response.headers)}")
        
        response.raise_for_status()
        
        data = response.json()
        logger.info("Successfully retrieved LangWatch spend trend data")
        return data
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching LangWatch spend trend: {e}")
        if hasattr(e, 'response') and e.response is not None:
            logger.error(f"Response status: {e.response.status_code}")
            logger.error(f"Response content: {e.response.text}")
            logger.error(f"Response headers: {dict(e.response.headers)}")
        raise Exception(f"Failed to fetch LangWatch spend trend: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error fetching LangWatch spend trend: {e}", exc_info=True)
        raise Exception(f"Failed to fetch LangWatch spend trend: {str(e)}")


def fetch_langwatch_request_trend():
    """
    Fetch last 7 days request trend from LangWatch.
    
    Returns:
        dict: Response data from LangWatch API with daily request data
    """
    url = f"{KONG_API_URL}/langwatch/analytics"
    headers = get_headers()
    
    # Get last 7 days data
    end_date = datetime.now()
    start_date = end_date - timedelta(days=6)  # Last 7 days including today
    
    payload = {
        "startDate": int(start_date.timestamp() * 1000),  # Convert to milliseconds
        "endDate": int(end_date.timestamp() * 1000),  # Convert to milliseconds
        "series": [
            {
                "metric": "metadata.trace_id",
                "aggregation": "cardinality"  # Count unique traces (requests)
            }
        ],
        "timeZone": "UTC",
        "granularity": "day",
        "timeScale": 1
    }
    
    try:
        logger.info(f"Fetching LangWatch request trend from {start_date} to {end_date}...")
        response = requests.post(url, headers=headers, json=payload, verify=False)
        response.raise_for_status()
        
        data = response.json()
        logger.info("Successfully retrieved LangWatch request trend data")
        return data
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching LangWatch request trend: {e}")
        raise Exception(f"Failed to fetch LangWatch request trend: {str(e)}")


def fetch_langwatch_api_model_usage(startDate, endDate):
    """
    Fetch API model usage data from LangWatch showing model-wise requests and costs for a specific date.
    Uses the analytics endpoint with filters to get model breakdown.
    """
    url = f"{KONG_API_URL}/langwatch/analytics"
    headers = get_headers()
    
    payload = {
        "startDate": int(startDate * 1000),
        "endDate": int(endDate * 1000),
        "series": [
            {
                "metric": "metadata.trace_id",
                "aggregation": "cardinality"
            },
            {
                "metric": "performance.total_cost",
                "aggregation": "sum"
            }
        ],
        "groupBy": "metadata.model",  # Group by model to get per-model breakdown
        "timeZone": "UTC",
        "granularity": "day",
        "timeScale": 1
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, verify=False)
        response.raise_for_status()        
        data = response.json()
        # logger.info(f"LangWatch response: {json.dumps(data, indent=2)}")
        
        # Parse the response - the currentPeriod should contain data
        current_period = data.get("currentPeriod", [])
        model_aggregates = {}
        
        if current_period:
            for item in current_period:
                
                # Check if metadata.model field exists (contains model breakdown)
                model_breakdown = item.get("metadata.model", {})               
              
                if model_breakdown and isinstance(model_breakdown, dict):
                    # Iterate through each model in the breakdown
                    for model_name, model_data in model_breakdown.items():
                        request_count = model_data.get("metadata.trace_id/cardinality", 0)
                        cost = model_data.get("performance.total_cost/sum", 0.0)                       
                        
                        if model_name not in model_aggregates:
                            model_aggregates[model_name] = {"requests": 0, "cost": 0.0}
                        
                        model_aggregates[model_name]["requests"] += int(request_count) if request_count else 0
                        model_aggregates[model_name]["cost"] += float(cost) if cost else 0.0
                else:
                    logger.warning(f"No metadata.model breakdown found in item. Keys in item: {list(item.keys())}")
                    request_count = 0
                    cost = 0.0
                    
                    for key, value in item.items():
                        if "metadata.trace_id/cardinality" in key and value is not None:
                            request_count = int(value)
                        elif "performance.total_cost/sum" in key and value is not None:
                            cost = float(value)
                    
                    if request_count > 0 or cost > 0:
                        if "unknown" not in model_aggregates:
                            model_aggregates["unknown"] = {"requests": 0, "cost": 0.0}
                        model_aggregates["unknown"]["requests"] += request_count
                        model_aggregates["unknown"]["cost"] += cost
        
        logger.info(f"Aggregated data for {len(model_aggregates)} models: {model_aggregates}")
        return {"models": model_aggregates}
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching LangWatch API model usage: {e}")
        logger.error(f"Response content: {e.response.text if hasattr(e, 'response') else 'No response'}")
        raise Exception(f"Failed to fetch LangWatch API model usage: {str(e)}")


def fetch_langwatch_chat_completions(days=7):
    """
    Fetch daily chat completions data from LangWatch for chart visualization.
    
    Args:
        days: Number of days to fetch (default: 7)
    
    Returns:
        dict: Response data from LangWatch API with daily completions data
    """
    url = f"{KONG_API_URL}/langwatch/analytics"
    headers = get_headers()
    
    # Set date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days - 1)
    
    payload = {
        "startDate": int(start_date.timestamp() * 1000),  # Convert to milliseconds
        "endDate": int(end_date.timestamp() * 1000),  # Convert to milliseconds
        "series": [
            {
                "metric": "metadata.trace_id",
                "aggregation": "cardinality"
            },
            {
                "metric": "performance.prompt_tokens",
                "aggregation": "sum"
            },
            {
                "metric": "performance.completion_tokens",
                "aggregation": "sum"
            },
            {
                "metric": "performance.total_tokens",
                "aggregation": "sum"
            },
            {
                "metric": "performance.total_cost",
                "aggregation": "sum"
            }
        ],
        "timeZone": "UTC",
        "granularity": "day",
        "timeScale": 1
    }
    
    try:
        logger.info(f"Fetching LangWatch chat completions data from {start_date.date()} to {end_date.date()}...")
        response = requests.post(url, headers=headers, json=payload, verify=False)
        response.raise_for_status()
        
        data = response.json()
        logger.info("Successfully retrieved LangWatch chat completions data")
        
        # Return data along with date range for formatting
        return {
            "api_response": data,
            "start_date": start_date,
            "end_date": end_date,
            "days": days
        }
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching LangWatch chat completions: {e}")
        raise Exception(f"Failed to fetch LangWatch chat completions: {str(e)}")