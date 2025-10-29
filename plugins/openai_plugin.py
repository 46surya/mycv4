import os
import json
import logging
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv
from utils.telemetry import get_logger

# --- Logging setup ---
logger = get_logger(__name__)

# Load environment variables from .env file (optional)
load_dotenv()

completions_url = "https://api.openai.com/v1/organization/usage/completions"
costs_url = "https://api.openai.com/v1/organization/costs"

admin_api_key = os.getenv("OPENAI_API_KEY_ADMIN")
api_key = os.getenv("OPENAI_API_KEY")

# Track if OpenAI features are enabled
OPENAI_ENABLED = bool(admin_api_key and api_key)

if not admin_api_key:
    logger.warning("OPENAI_API_KEY_ADMIN not found in environment variables. OpenAI features will be disabled.")

if not api_key:
    logger.warning("OPENAI_API_KEY not found in environment variables. OpenAI features will be disabled.")

# Only create headers if keys are available
admin_headers = {
    "Authorization": f"Bearer {admin_api_key}" if admin_api_key else None,
    "Content-Type": "application/json"
} if admin_api_key else None

api_headers = {
    "Authorization": f"Bearer {api_key}" if api_key else None,
    "Content-Type": "application/json"
} if api_key else None

def _check_openai_enabled():
    """Check if OpenAI is enabled, raise informative error if not."""
    if not OPENAI_ENABLED:
        error_msg = "OpenAI features are disabled. Please set OPENAI_API_KEY_ADMIN and OPENAI_API_KEY environment variables."
        logger.error(error_msg)
        return json.dumps({"error": error_msg, "enabled": False})

def fetch_completions_usage(start_ts, end_ts):
    if not OPENAI_ENABLED:
        logger.warning("OpenAI features are disabled, returning empty data")
        return []
    
    start_date = datetime.fromtimestamp(start_ts)
    end_date = datetime.fromtimestamp(end_ts)
        
    end_date = end_date or datetime.now()
    start_date = start_date or (end_date - timedelta(days=1))

    max_days = 31
    current_start = start_date
    all_data = []

    while current_start < end_date:
        current_end = min(current_start + timedelta(days=max_days), end_date)

        # Format dates as required by the API (usually ISO 8601 or YYYY-MM-DD)
        # start_str = current_start.strftime("%Y-%m-%d")
        # end_str = current_end.strftime("%Y-%m-%d")

        # completions_url = "https://api.openai.com/v1/organization/usage/completions"
        
        
        params = {
            "start_time": int(current_start.timestamp()),
            "end_time": int(current_end.timestamp()),
            "limit": 31,
            # "project_ids":"proj_Zod7t90B2UhKHivRghelQt95"
        }
        response = requests.get(completions_url, headers=admin_headers, params=params)
        
        if response.status_code != 200:
            raise Exception(f"Failed to fetch usage data for range {current_start} to {current_end}: {response.text}")
        
        data = response.json()
        all_data.append(data)

        # Move the window forward
        current_start = current_end

    return all_data


def percentage_calc_total_spend(start_ts, end_ts):
    """
    Calculates previous period spend for percentage comparison.
    Handles large date ranges by splitting into chunks.
    """
    if not OPENAI_ENABLED:
        logger.warning("OpenAI features are disabled, returning empty data")
        return {"data": []}, []
    
    try:
        start_date = datetime.fromtimestamp(start_ts)
        end_date = datetime.fromtimestamp(end_ts)
        
        delta = end_date - start_date
        
        previous_start = start_date - delta
        previous_end = end_date - delta
        
        prev_start_ts = int(previous_start.timestamp())
        prev_end_ts = int(previous_end.timestamp())
        
        # Calculate total days for the previous period
        total_days = (previous_end - previous_start).days
        
        # Use chunking for large date ranges
        max_days = 31
        all_costs_data = []
        
        if total_days <= max_days:
            # Single request for small date ranges
            cost_params = {
                "start_time": prev_start_ts,
                "end_time": prev_end_ts,
                "bucket_width": "1d",
                "limit": min(total_days + 1, 31),
                "project_ids": "proj_Zod7t90B2UhKHivRghelQt95"
            }
            
            costs_response = requests.get(costs_url, headers=admin_headers, params=cost_params)
            costs_response.raise_for_status()
            cost_data = costs_response.json()
            all_costs_data = cost_data.get("data", [])
        else:
            # Split into chunks for large date ranges
            current_start = previous_start
            
            while current_start < previous_end:
                current_end = min(current_start + timedelta(days=max_days), previous_end)
                days_in_chunk = (current_end - current_start).days
                
                cost_params = {
                    "start_time": int(current_start.timestamp()),
                    "end_time": int(current_end.timestamp()),
                    "bucket_width": "1d",
                    "limit": min(days_in_chunk + 1, 31),
                    "project_ids": "proj_Zod7t90B2UhKHivRghelQt95"
                }
                
                try:
                    costs_response = requests.get(costs_url, headers=admin_headers, params=cost_params)
                    costs_response.raise_for_status()
                    chunk_data = costs_response.json()
                    all_costs_data.extend(chunk_data.get("data", []))
                    logger.info(f"Successfully fetched previous period costs for {current_start.date()} to {current_end.date()}")
                except requests.exceptions.RequestException as e:
                    logger.error(f"Error fetching costs for {current_start.date()} to {current_end.date()}: {e}")
                    # Continue to next chunk
                
                current_start = current_end
        
        # Reconstruct cost_data in the same format
        cost_data = {"data": all_costs_data}
        
        # Fetch completions for previous period
        completions_response = fetch_completions_usage(prev_start_ts, prev_end_ts)
        
        return cost_data, completions_response
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching cost data: {e}")
        raise
    
    
def openai_service(start_date, end_date):
    """
    Fetches cost and usage data from OpenAI's API for the given date range.
    Handles large date ranges by splitting into chunks to avoid timeouts.
    Returns:
        Tuple (cost_response_json: str, completions_response_json: list, percentage_cost_json: str, percentage_completion: list)
    """
    disabled_response = _check_openai_enabled()
    if disabled_response:
        return disabled_response, [], disabled_response, []
    
    # Calculate total days
    start_datetime = datetime.fromtimestamp(start_date)
    end_datetime = datetime.fromtimestamp(end_date)
    
    # Add one day if date_range is specified
    # if date_range:
    end_datetime = end_datetime + timedelta(days=1)
    end_date = int(end_datetime.timestamp())
    
    total_days = (end_datetime - start_datetime).days
    
    # Fetch costs data with chunking for large date ranges
    max_days = 31
    all_costs_data = []
    
    if total_days <= max_days:
        # Single request for small date ranges
        costs_params = {
            "start_time": start_date,
            "end_time": end_date,
            "bucket_width": "1d",
            "limit": min(total_days + 1, 31)
        }
        
        try:
            costs_response = requests.get(costs_url, headers=admin_headers, params=costs_params)
            costs_response.raise_for_status()
            cost_data = costs_response.json()
            all_costs_data = cost_data.get("data", [])
            logger.info(f"Successfully fetched cost data")
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching cost data: {e}")
            raise
    else:
        # Split into chunks for large date ranges
        current_start = start_datetime
        
        while current_start < end_datetime:
            current_end = min(current_start + timedelta(days=max_days), end_datetime)
            days_in_chunk = (current_end - current_start).days
            
            costs_params = {
                "start_time": int(current_start.timestamp()),
                "end_time": int(current_end.timestamp()),
                "bucket_width": "1d",
                "limit": min(days_in_chunk + 1, 31)
            }
            
            try:
                costs_response = requests.get(costs_url, headers=admin_headers, params=costs_params)
                costs_response.raise_for_status()
                chunk_data = costs_response.json()
                all_costs_data.extend(chunk_data.get("data", []))
                logger.info(f"Successfully fetched costs for range {current_start.date()} to {current_end.date()}")
            except requests.exceptions.RequestException as e:
                logger.error(f"Error fetching costs for range {current_start.date()} to {current_end.date()}: {e}")
                # Continue to next chunk even if this one fails
            
            current_start = current_end
    
    # Reconstruct cost_data in the same format
    cost_data = {"data": all_costs_data}
    
    # Fetch completions data (already handles chunking)
    completions_response = fetch_completions_usage(start_date, end_date)
    
    # Fetch percentage data for comparison (already handles chunking now)
    percentage_cost_data, percentage_completion_data = percentage_calc_total_spend(start_date, end_date)
    
    return json.dumps(cost_data, indent=2), completions_response, json.dumps(percentage_cost_data, indent=2), percentage_completion_data


def request_trend_weekly_usage():
    end_date = datetime.now()
    start_date = end_date - timedelta(days=6)

    start_ts = int(start_date.timestamp())
    end_ts = int(end_date.timestamp())
    params = {
        "start_time": start_ts,
        "end_time": end_ts,
    }

    try:
        response = requests.get(completions_url, headers=admin_headers, params=params)
        response.raise_for_status()
        data = response.json()
        return json.dumps(data, indent=2)

    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching completion usage data: {e}")
        raise
    

def spend_trend_usage(start_date=None, end_date=None):
    """
    Fetches spend trend data with dynamic granularity based on date range.
    Handles large date ranges by splitting into chunks to avoid timeouts.
    
    Args:
        start_date: Start timestamp
        end_date: End timestamp
    
    Returns:
        JSON response with spend data at appropriate granularity
    """
    if not end_date:
        end_date = datetime.now()
        end_ts = int(end_date.timestamp())
    else:
        end_ts = end_date
        end_date = datetime.fromtimestamp(end_date)
        
    if not start_date:
        start_date = end_date - timedelta(days=180)
        start_ts = int(start_date.timestamp())
    else:
        start_ts = start_date
        start_date = datetime.fromtimestamp(start_date)
    
    # Calculate the date range in days
    date_diff = (end_date - start_date).total_seconds() / 86400  # Convert to days
    
    # Determine granularity based on date range
    if date_diff <= 30:  # 1-30 days - daily
        granularity = "daily"
    else:  # 31-180 days - weekly
        granularity = "weekly"
    
    # Fetch data with chunking for large date ranges (max 31 days per request)
    max_days = 31
    all_costs_data = []
    
    if date_diff <= max_days:
        # Single request for small date ranges
        params = {
            "start_time": start_ts,
            "end_time": end_ts,
            "bucket_width": "1d",
            "limit": min(int(date_diff) + 1, 31)
        }
        
        try:
            response = requests.get(costs_url, headers=admin_headers, params=params)
            response.raise_for_status()
            data = response.json()
            all_costs_data = data.get("data", [])
            logger.info(f"Successfully fetched spend trend data")
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching spend trend data: {e}")
            raise
    else:
        # Split into chunks for large date ranges
        current_start = start_date
        
        while current_start < end_date:
            current_end = min(current_start + timedelta(days=max_days), end_date)
            days_in_chunk = (current_end - current_start).days
            
            params = {
                "start_time": int(current_start.timestamp()),
                "end_time": int(current_end.timestamp()),
                "bucket_width": "1d",
                "limit": min(days_in_chunk + 1, 31)
            }
            
            try:
                response = requests.get(costs_url, headers=admin_headers, params=params)
                response.raise_for_status()
                chunk_data = response.json()
                all_costs_data.extend(chunk_data.get("data", []))
                logger.info(f"Successfully fetched spend trend for range {current_start.date()} to {current_end.date()}")
            except requests.exceptions.RequestException as e:
                logger.error(f"Error fetching spend trend for range {current_start.date()} to {current_end.date()}: {e}")
                # Continue to next chunk even if this one fails
            
            current_start = current_end
    
    # Reconstruct data in the same format
    costs_data = {"data": all_costs_data}
    
    # Add metadata for the formatter
    result = {
        "costs": costs_data,
        "granularity": granularity,
        "start_date": start_ts,
        "end_date": end_ts,
        "date_range_days": date_diff
    }
    
    return json.dumps(result, indent=2)
    
def fetch_chat_completion(start_date=None, end_date=None):
    """
    Fetches chat completion data including token usage by date.
    Returns daily breakdown for ≤30 days, weekly for >30 days.
    
    Args:
        start_date: Start timestamp (optional, defaults to 30 days ago)
        end_date: End timestamp (optional, defaults to now)
    
    Returns:
        JSON response with daily or weekly token usage based on date range
    """
    if not end_date:
        end_date = datetime.now()
        end_ts = int(end_date.timestamp())
    else:
        end_ts = end_date
        end_date = datetime.fromtimestamp(end_date)
        
    if not start_date:
        start_date = end_date - timedelta(days=30)
        start_ts = int(start_date.timestamp())
    else:
        start_ts = start_date
        start_date = datetime.fromtimestamp(start_date)
    
    # Calculate the date range in days
    date_diff = (end_date - start_date).total_seconds() / 86400  # Convert to days
    
    # Determine granularity based on date range
    if date_diff <= 30:  # 1-30 days - daily
        granularity = "daily"
    else:  # 31+ days - weekly
        granularity = "weekly"
    
    # Use fetch_completions_usage which handles date ranges properly
    completions_data = fetch_completions_usage(start_ts, end_ts)
    
    combined_data = {
        "completions": completions_data,
        "start_date": start_ts,
        "end_date": end_ts,
        "granularity": granularity,
        "date_range_days": date_diff
    }
    
    return json.dumps(combined_data, indent=2)
    

def fetch_openai_models():
    """
    Fetches all available models from OpenAI API.
    Returns:
        JSON response with list of models
    Raises:
        Exception: If API request fails with proper error message
    """
    models_url = "https://api.openai.com/v1/models"
    
    try:
        response = requests.get(models_url, headers=api_headers)
        response.raise_for_status()
        data = response.json()
        logger.info(f"Successfully fetched {len(data.get('data', []))} models from OpenAI")
        return json.dumps(data, indent=2)
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 403:
            error_msg = (
                "403 Forbidden: Your API key doesn't have permission to access the models endpoint. "
                "Please use an API key with proper permissions. "
                "Note: Project-scoped API keys may not have access to /v1/models. "
                "Try using an organization-level API key or ensure your key has 'Model capabilities' permission."
            )
            logger.error(error_msg)
            raise Exception(error_msg) from e
        else:
            logger.error(f"HTTP error fetching OpenAI models: {e}")
            raise
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching OpenAI models: {e}")
        raise

def fetch_spend_categories(start_date=None, end_date=None):
    """
    Fetches model-wise spending data including cost and requests for each model.
    Handles large date ranges by splitting into chunks to avoid timeouts.
    
    Args:
        start_date: Start timestamp (required)
        end_date: End timestamp (required)
    
    Returns:
        JSON response with model-wise cost and request data
    """
    # Fetch completions data (contains model-wise requests and tokens)
    completions_data = fetch_completions_usage(start_date, end_date)
    
    # Fetch costs data with chunking for large date ranges
    start_datetime = datetime.fromtimestamp(start_date)
    end_datetime = datetime.fromtimestamp(end_date)
    total_days = (end_datetime - start_datetime).days
    
    # For group_by=line_item, use smaller chunks to avoid timeouts (30 days max)
    max_days = 30
    all_costs_data = []
    
    if total_days <= max_days:
        # Single request for small date ranges
        costs_params = {
            "start_time": start_date,
            "end_time": end_date,
            "bucket_width": "1d",
            "limit": min(total_days + 1, 31),
            "group_by": "line_item"
        }
        
        try:
            costs_response = requests.get(costs_url, headers=admin_headers, params=costs_params)
            costs_response.raise_for_status()
            costs_data = costs_response.json()
            all_costs_data = costs_data.get("data", [])
            logger.info(f"Successfully fetched spend categories data")
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching spend categories: {e}")
            raise
    else:
        # Split into chunks for large date ranges
        current_start = start_datetime
        
        while current_start < end_datetime:
            current_end = min(current_start + timedelta(days=max_days), end_datetime)
            days_in_chunk = (current_end - current_start).days
            
            costs_params = {
                "start_time": int(current_start.timestamp()),
                "end_time": int(current_end.timestamp()),
                "bucket_width": "1d",
                "limit": min(days_in_chunk + 1, 31),
                "group_by": "line_item"
            }
            
            try:
                costs_response = requests.get(costs_url, headers=admin_headers, params=costs_params)
                costs_response.raise_for_status()
                chunk_data = costs_response.json()
                all_costs_data.extend(chunk_data.get("data", []))
                logger.info(f"Successfully fetched spend categories for range {current_start.date()} to {current_end.date()}")
            except requests.exceptions.RequestException as e:
                logger.error(f"Error fetching spend categories for range {current_start.date()} to {current_end.date()}: {e}")
                # Continue to next chunk even if this one fails
            
            current_start = current_end
    
    # Reconstruct costs_data in the same format
    costs_data = {"data": all_costs_data}
    
    # Combine both datasets
    combined_data = {
        "completions": completions_data,
        "costs": costs_data,
        "start_date": start_date,
        "end_date": end_date
    }
    
    # Write combined data to dedicated log file
    try:
        log_file_path = "spendcategories_combined_data.log"
        with open(log_file_path, "a", encoding="utf-8") as log_file:
            log_file.write(f"\n{'='*80}\n")
            log_file.write(f"Timestamp: {datetime.now().isoformat()}\n")
            log_file.write(f"Start Date: {start_date}\n")
            log_file.write(f"End Date: {end_date}\n")
            log_file.write(f"{'='*80}\n")
            log_file.write(json.dumps(combined_data, indent=2))
            log_file.write(f"\n{'='*80}\n\n")
        logger.info(f"Combined data logged to {log_file_path}")
    except Exception as log_error:
        logger.warning(f"Failed to write to spend categories log file: {log_error}")
    
    return json.dumps(combined_data, indent=2)

def fetch_agent_analytics_endpoint(url, endpoint_name, start_ts, end_ts):
    """
    Helper function to fetch data from a single analytics endpoint, handling date ranges > 31 days.
    
    Args:
        url: The endpoint URL
        endpoint_name: Name of the endpoint for logging
        start_ts: Start timestamp
        end_ts: End timestamp
    
    Returns:
        Aggregated data from the endpoint
    """
    start_date = datetime.fromtimestamp(start_ts)
    end_date = datetime.fromtimestamp(end_ts)
    
    # Calculate total days
    total_days = (end_date - start_date).days
    
    # If date range is within 31 days, make a single request
    if total_days <= 31:
        params = {
            "start_time": start_ts,
            "end_time": end_ts,
            "bucket_width": "1d",
            "limit": min(total_days + 1, 31)
        }
        
        try:
            response = requests.get(url, headers=admin_headers, params=params)
            response.raise_for_status()
            data = response.json()
            logger.info(f"Successfully fetched {endpoint_name} data")
            return data
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching {endpoint_name} data: {e}")
            return {"data": []}
    
    # If date range exceeds 31 days, split into multiple requests
    max_days = 31
    current_start = start_date
    all_data = []
    
    while current_start < end_date:
        current_end = min(current_start + timedelta(days=max_days), end_date)
        
        # Calculate the actual number of days for this chunk
        days_in_chunk = (current_end - current_start).days
        limit = min(days_in_chunk + 1, 31)  # +1 to be inclusive, max 31
        
        params = {
            "start_time": int(current_start.timestamp()),
            "end_time": int(current_end.timestamp()),
            "bucket_width": "1d",
            "limit": limit
        }
        
        try:
            response = requests.get(url, headers=admin_headers, params=params)
            response.raise_for_status()
            data = response.json()
            all_data.extend(data.get("data", []))
            logger.info(f"Successfully fetched {endpoint_name} data for range {current_start.date()} to {current_end.date()}")
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching {endpoint_name} data for range {current_start.date()} to {current_end.date()}: {e}")
            # Continue to next chunk even if this one fails
        
        # Move the window forward
        current_start = current_end
    
    # Return aggregated data in the same format as OpenAI API
    return {"data": all_data}

def fetch_agent_analytics(start_date=None, end_date=None):
    """
    Fetches agent analytics from OpenAI API endpoints for embeddings, moderations, 
    web searches, file searches, audio speeches, code interpreter sessions, audio transcriptions,
    vector stores, and images. Returns daily breakdown for ≤30 days, weekly for >30 days.
    Handles date ranges > 31 days by splitting requests.
    
    Args:
        start_date: Start timestamp (required)
        end_date: End timestamp (required)
    
    Returns:
        JSON response with all nine analytics data
    """
    if not start_date or not end_date:
        raise ValueError("Both start_date and end_date are required")
    
    # Calculate the date range in days
    start_datetime = datetime.fromtimestamp(start_date)
    end_datetime = datetime.fromtimestamp(end_date)
    date_diff = (end_datetime - start_datetime).total_seconds() / 86400  # Convert to days
    
    # Determine granularity based on date range
    if date_diff <= 30:  # 1-30 days - daily
        granularity = "daily"
    else:  # 31+ days - weekly
        granularity = "weekly"
    
    # Define the nine endpoints
    embeddings_url = "https://api.openai.com/v1/organization/usage/embeddings"
    moderations_url = "https://api.openai.com/v1/organization/usage/moderations"
    web_searches_url = "https://api.openai.com/v1/dashboard/organization/usage/web_searches"
    file_searches_url = "https://api.openai.com/v1/dashboard/organization/usage/file_searches"
    audio_speeches_url = "https://api.openai.com/v1/organization/usage/audio_speeches"
    code_interpreter_url = "https://api.openai.com/v1/organization/usage/code_interpreter_sessions"
    audio_transcriptions_url = "https://api.openai.com/v1/organization/usage/audio_transcriptions"
    vector_stores_url = "https://api.openai.com/v1/organization/usage/vector_stores"
    images_url = "https://api.openai.com/v1/organization/usage/images"
    
    combined_data = {
        "embeddings": None,
        "moderations": None,
        "web_searches": None,
        "file_searches": None,
        "audio_speeches": None,
        "code_interpreter_sessions": None,
        "audio_transcriptions": None,
        "vector_stores": None,
        "images": None,
        "start_date": start_date,
        "end_date": end_date,
        "granularity": granularity,
        "date_range_days": date_diff
    }
    
    # Fetch embeddings data
    try:
        combined_data["embeddings"] = fetch_agent_analytics_endpoint(
            embeddings_url, "embeddings", start_date, end_date
        )
        logger.info(f"Successfully completed embeddings data fetch")
    except Exception as e:
        logger.error(f"Error fetching embeddings data: {e}")
        combined_data["embeddings"] = {"data": []}
    
    # Fetch moderations data
    try:
        combined_data["moderations"] = fetch_agent_analytics_endpoint(
            moderations_url, "moderations", start_date, end_date
        )
        logger.info(f"Successfully completed moderations data fetch")
    except Exception as e:
        logger.error(f"Error fetching moderations data: {e}")
        combined_data["moderations"] = {"data": []}
    
    # Fetch web searches data
    try:
        combined_data["web_searches"] = fetch_agent_analytics_endpoint(
            web_searches_url, "web_searches", start_date, end_date
        )
        logger.info(f"Successfully completed web searches data fetch")
    except Exception as e:
        logger.error(f"Error fetching web searches data: {e}")
        combined_data["web_searches"] = {"data": []}
    
    # Fetch file searches data
    try:
        combined_data["file_searches"] = fetch_agent_analytics_endpoint(
            file_searches_url, "file_searches", start_date, end_date
        )
        logger.info(f"Successfully completed file searches data fetch")
    except Exception as e:
        logger.error(f"Error fetching file searches data: {e}")
        combined_data["file_searches"] = {"data": []}
    
    # Fetch audio speeches data
    try:
        combined_data["audio_speeches"] = fetch_agent_analytics_endpoint(
            audio_speeches_url, "audio_speeches", start_date, end_date
        )
        logger.info(f"Successfully completed audio speeches data fetch")
    except Exception as e:
        logger.error(f"Error fetching audio speeches data: {e}")
        combined_data["audio_speeches"] = {"data": []}
    
    # Fetch code interpreter sessions data
    try:
        combined_data["code_interpreter_sessions"] = fetch_agent_analytics_endpoint(
            code_interpreter_url, "code_interpreter_sessions", start_date, end_date
        )
        logger.info(f"Successfully completed code interpreter sessions data fetch")
    except Exception as e:
        logger.error(f"Error fetching code interpreter sessions data: {e}")
        combined_data["code_interpreter_sessions"] = {"data": []}
    
    # Fetch audio transcriptions data
    try:
        combined_data["audio_transcriptions"] = fetch_agent_analytics_endpoint(
            audio_transcriptions_url, "audio_transcriptions", start_date, end_date
        )
        logger.info(f"Successfully completed audio transcriptions data fetch")
    except Exception as e:
        logger.error(f"Error fetching audio transcriptions data: {e}")
        combined_data["audio_transcriptions"] = {"data": []}
    
    # Fetch vector stores data
    try:
        combined_data["vector_stores"] = fetch_agent_analytics_endpoint(
            vector_stores_url, "vector_stores", start_date, end_date
        )
        logger.info(f"Successfully completed vector stores data fetch")
    except Exception as e:
        logger.error(f"Error fetching vector stores data: {e}")
        combined_data["vector_stores"] = {"data": []}
    
    # Fetch images data
    try:
        combined_data["images"] = fetch_agent_analytics_endpoint(
            images_url, "images", start_date, end_date
        )
        logger.info(f"Successfully completed images data fetch")
    except Exception as e:
        logger.error(f"Error fetching images data: {e}")
        combined_data["images"] = {"data": []}
    
    return json.dumps(combined_data, indent=2)

def fetch_agent_artifacts(startDate, endDate):
    pass

