from typing import Union
from unittest import result
import requests
import json
import os
import sys
import re
import logging
import urllib3
import ssl
from dotenv import load_dotenv
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
from fastapi import FastAPI, HTTPException, Request, Query, APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import utils.techops_utils as c
from core.config import get_settings
from utils.telemetry import get_logger
import redis.asyncio as redis
from utils.techops_utils import traces_payload
from api.features.dashboard.techops_api_metrics import (
    get_traces_with_stats,
    parse_complete_trace_data_async,
    thread_detail_parsing_async
)

logger = get_logger(__name__)

settings = get_settings()

# Redis Configuration
def parse_redis_url(redis_url: str = None):
    """
    Parse REDIS_URL to extract connection parameters
    Supports formats like:
    - redis://localhost:6379/0
    - redis://username:password@host:port/db
    - redis://host:port/db
    - redis://azure-cache.redis.cache.windows.net (Azure Redis Cache)
    """
    if not redis_url:
        print("INSIDE")
        # Fallback to individual environment variables
        return {
            'host': os.getenv('REDIS_HOST', 'localhost'),
            'port': int(os.getenv('REDIS_PORT', 6389)),
            'password': os.getenv('REDIS_PASSWORD'),
            'db': int(os.getenv('REDIS_DB', 0))
        }
    
    try:
        from urllib.parse import urlparse
        parsed = urlparse(redis_url)
        
        # Extract hostname
        host = parsed.hostname or 'localhost'
        
        # Determine port - Azure Redis Cache defaults to 6380 for SSL
        if parsed.port:
            port = parsed.port
        elif 'redis.cache.windows.net' in host:
            # Azure Redis Cache - use SSL port 6380
            port = 6380
        else:
            # Default Redis port
            port = 6379
        
        # Extract password
        password = parsed.password
        
        # Extract database number
        if parsed.path and parsed.path.strip('/'):
            db = int(parsed.path.lstrip('/'))
        else:
            db = 0
        
        logger.info(f"🔍 Parsed Redis URL: host={host}, port={port}, db={db}, has_password={bool(password)}")
        
        return {
            'host': host,
            'port': port,
            'password': password,
            'db': db
        }
    except Exception as e:
        logger.warning(f"Failed to parse REDIS_URL '{redis_url}': {e}. Using defaults.")
        return {
            'host': 'localhost',
            'port': 6379,
            'password': None,
            'db': 0
        }

# Get Redis configuration
REDIS_URL = os.getenv('REDIS_URL')
redis_config = parse_redis_url(REDIS_URL)

REDIS_HOST = redis_config['host']
REDIS_PORT = redis_config['port']
REDIS_PASSWORD = redis_config['password']
REDIS_DB = redis_config['db']
DECODE_RESPONSE = True

# ============================================
# REDIS CONNECTION - Azure Redis Cache with SSL
# ============================================
# Connect to Redis instance (supports both local and Azure Redis Cache)
# For Azure Redis Cache: Use REDIS_URL format with SSL port 6380
# Example: redis://:password@your-redis-cache.redis.cache.windows.net:6380/0

# Create SSL context for Azure Redis Cache
ssl_context = ssl.create_default_context()
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE

# Define Redis connection client with SSL support
redis_client = redis.Redis(
    host=REDIS_HOST, 
    port=REDIS_PORT,  # Use 6380 for Azure Redis
    password=REDIS_PASSWORD,
    db=REDIS_DB,
    ssl=True if REDIS_PORT == 6380 else False,  # Enable SSL for Azure Redis
    ssl_cert_reqs='none',  # For Azure Redis Cache
    decode_responses=DECODE_RESPONSE
)

logger.info(f"✅ Connecting to Redis at {REDIS_HOST}:{REDIS_PORT} (db={REDIS_DB}, SSL={'enabled' if REDIS_PORT == 6380 else 'disabled'})")

async def close_redis_connection():
    """Close Redis connection gracefully during shutdown"""
    try:
        await redis_client.aclose()  # Use aclose() for async redis client
        logger.info("✅ Redis connection closed")
    except Exception as e:
        logger.warning(f"⚠️ Error closing Redis connection: {str(e)}")


env_file = f"config/{settings.environment}.env"
if os.path.exists(env_file):
    load_dotenv(env_file, override=True)
    logger.info(f"Loaded environment from {env_file}")
else:
    logger.warning(f"Environment file {env_file} not found, using system environment")


TRACE_TABLE_COLUMNS = [
    {"key": "ID", "header": "ID"},
    {"key": "Timestamp", "header": "Timestamp"},
    {"key": "Input", "header": "Input"},
    {"key": "Output", "header": "Output"},
    {"key": "Labels", "header": "Labels"},
    {"key": "First Token", "header": "First Token"},
    {"key": "Completion Time", "header": "Completion Time"},
    {"key": "Completion Token", "header": "Completion Token"},
    {"key": "Prompt Tokens", "header": "Prompt Tokens"},
    {"key": "Total Cost", "header": "Total Cost"},
    {"key": "Meta Data", "header": "Meta Data"},
    {"key": "Agent Name", "header": "Agent Name"},
    {"key": "Service Name", "header": "Service Name"},
    {"key": "Topic", "header": "Topic"},
    {"key": "Subtopic", "header": "Subtopic"},
    {"key": "Events", "header": "Events"}
]


app = FastAPI(
    title="OpenAI Usage API",
    description="API endpoint to get OpenAI usage statistics",
    version="1.0.0"
)

router = APIRouter()
class techOpsCard(BaseModel):
    agents:Union[str, List[str]]
    teams:Optional[Union[str, List[str]]] = None
    projects:Optional[Union[str, List[str]]] = None
    models:Optional[Union[str, List[str]]] = None
    startDate:int
    endDate:int
    dateRange:Optional[str] = None
    dataView:Optional[str] = None


class tracesTable(BaseModel):
    agents:Union[str, List[str]]
    teams:Optional[Union[str, List[str]]] = None
    projects:Optional[Union[str, List[str]]] = None
    models:Optional[Union[str, List[str]]] = None
    startDate:int
    endDate:int
    dateRange:Optional[str] = None
    dataView:Optional[str] = None   
    offset:int
    pageSize:int

class traceDetails(BaseModel):
    traceId:str
    
def sanitize_string(value):
    """Remove emojis and special characters that break JSON"""
    if not isinstance(value, str):
        value = str(value)
    
    # Remove emoji and non-printable characters
    # Keep letters, numbers, punctuation, spaces, newlines
    cleaned = re.sub(r'[^\w\s.,!?;:()\[\]{}\-\'\"\/\\@#$%^&*+=<>`~\n\r\t]', '', value, flags=re.UNICODE)
    return cleaned


async def threadntrace_detail_to_redis(trace_id: str):
    """
    Fetch trace details from API and store thread conversations in Redis
    Falls back to direct API call if Redis fails
    """
    try:
        logger.info(f"🔍 Fetching thread details for trace: {trace_id}")
        
        # Try to check cache first (but don't fail if Redis is down)
        cached_data = None
        try:
            cache_key = f"trace:thread:{trace_id}"
            cached_data = await redis_client.get(cache_key)
            
            if cached_data:
                await redis_client.delete(cache_key)
                logger.info(f"✅ Found trace and delete {trace_id} in Redis cache")
        except (redis.RedisError, redis.ConnectionError, redis.TimeoutError) as redis_err:
            logger.warning(f"⚠️ Redis error checking cache (will fetch from API): {str(redis_err)}")
            cached_data = None
                    
        # Fetch from API
        logger.info(f"📡 Fetching from LangWatch API: {trace_id}")
        detail_json = await parse_complete_trace_data_async(source=trace_id, is_trace_id=True)
                
        if not detail_json:
            logger.error(f"❌ Failed to fetch trace data for {trace_id}")
            return None
        
        # Extract thread_details
        thread_details = detail_json.get('thread_details', {})
        span_conversations = thread_details.get('span_conversations', [])
        
        logger.info(f"✅ Parsed {len(span_conversations)} conversations from trace {trace_id}")
        
        # Prepare response data with metadata and trace details
        response_data = {
            "trace_id": trace_id,
            "span_conversations": span_conversations,
            "metadata": {
                "trace_id": trace_id,
                "total_tokens": detail_json.get('total_tokens', 0),
                "total_cost": f"${detail_json.get('total_cost', 0):.5f}",
                "total_completion_time": f"{detail_json.get('total_completion_time', 0)}s",
                "telemetry.sdk.language": "python",
                "telemetry.sdk.name": "opentelemetry",
                "telemetry.sdk.version": "1.37.0",
                "langwatch.sdk.name": "langwatch-observability-sdk",
                "langwatch.sdk.language": "python",
                "langwatch.sdk.version": "0.4.1",
                "service.name": "unknown_service"
            },
            "span_details": detail_json.get('span_details', {}),
            "ascii_tree": detail_json.get('ascii_tree', '')
        }
        
        # Try to store in Redis cache (but don't fail if Redis is down)
        try:
            await redis_client.setex(
                cache_key,
                7776000,  # 90 days in seconds
                json.dumps(response_data)
            )
            logger.info(f"✅ Cached thread details in Redis: {cache_key}")
        except (redis.RedisError, redis.ConnectionError, redis.TimeoutError) as redis_err:
            logger.warning(f"⚠️ Redis error caching data (continuing without cache): {str(redis_err)}")
        
        return response_data
            
    except Exception as e:
        logger.error(f"❌ Error fetching thread details for {trace_id}: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return None
        

async def store_traces_in_redis_with_key(trace_details, cache_key):
    """
    Store traces in Redis with a specific cache key prefix
    Includes automatic expiration (1 hour TTL)
    Returns 0 if Redis fails (graceful degradation)
    """
    stored_count = 0
    
    try:
        for trace in trace_details:
            trace_id = trace.get('trace_id', '')
            if not trace_id:
                continue
            
            # Use cache_key as prefix
            redis_key = f"{cache_key}:trace:{trace_id}"
            
            # Format timestamp
            timestamp_ms = trace.get('timestamp', 0)
            formatted_timestamp = ""
            if timestamp_ms:
                try:
                    dt = datetime.fromtimestamp(timestamp_ms / 1000)
                    formatted_timestamp = dt.strftime("%m/%d/%Y, %I:%M:%S %p")
                except:
                    pass
            
            # Calculate cost (handle None values)
            prompt_tokens = trace.get('prompt_tokens') or 0
            completion_tokens = trace.get('completion_tokens') or 0
            total_cost = (prompt_tokens * 0.00001) + (completion_tokens * 0.00003)
            # Map to table columns
            mapping = {
                'ID': trace_id,
                'Timestamp': formatted_timestamp,
                'Input': sanitize_string(str(trace.get('input', '')))[:200],
                'Output': sanitize_string(str(trace.get('output', '')))[:200],
                'Labels': '',
                'First Token': '',
                'Completion Time': f"{trace.get('completion_time_seconds', 0)} seconds",
                'Completion Token': str(completion_tokens),
                'Prompt Tokens': str(prompt_tokens),
                'Total Cost': f"${total_cost:.5f}",
                'Meta Data': sanitize_string(json.dumps(trace.get('metadata', {})))[:500],
                'Topic': '',
                'Subtopic': '',
                'Events': '',
            }
            
            # Store in Redis with expiration
            await redis_client.hset(redis_key, mapping=mapping)
            await redis_client.expire(redis_key, 3600)  # 1 hour TTL
            
            # Add to sorted set with cache_key prefix
            score = -timestamp_ms if timestamp_ms else 0
            await redis_client.zadd(f"{cache_key}:sorted_ids", {trace_id: score})
            await redis_client.expire(f"{cache_key}:sorted_ids", 3600)  # 1 hour TTL
            
            stored_count += 1
    
    except (redis.RedisError, redis.ConnectionError, redis.TimeoutError) as e:
        logger.warning(f"⚠️ Redis error while storing traces: {str(e)}")
        return 0  # Return 0 to indicate caching failed
    except Exception as e:
        logger.error(f"❌ Unexpected error storing traces in Redis: {str(e)}")
        return 0
    
    return stored_count


async def get_traces_from_redis_by_key(cache_key, offset, limit):
    """
    Get paginated traces from Redis using cache key
    Returns empty list if Redis fails (graceful degradation)
    """
    try:
        # Get trace IDs from sorted set (already sorted by timestamp)
        trace_ids = await redis_client.zrange(
            f"{cache_key}:sorted_ids",
            offset,
            offset + limit - 1
        )
        
        logger.info(f"📄 Fetching traces from Redis: key={cache_key}, offset={offset}, limit={limit}, found={len(trace_ids)}")
        
        traces = []
        for trace_id in trace_ids:
            redis_key = f"{cache_key}:trace:{trace_id}"
            trace_data = await redis_client.hgetall(redis_key)
            if trace_data:
                traces.append(trace_data)
        
        return traces
    
    except (redis.RedisError, redis.ConnectionError, redis.TimeoutError) as e:
        logger.warning(f"⚠️ Redis error while fetching traces: {str(e)}")
        return []  # Return empty list to trigger fallback
    except Exception as e:
        logger.error(f"❌ Unexpected error fetching traces from Redis: {str(e)}")
        return []


async def get_total_traces_count_by_key(cache_key):
    """
    Get total count of traces for a specific cache key
    Returns 0 if Redis fails (graceful degradation)
    """
    try:
        count = await redis_client.zcard(f"{cache_key}:sorted_ids")
        return count
    except (redis.RedisError, redis.ConnectionError, redis.TimeoutError) as e:
        logger.warning(f"⚠️ Redis error while getting trace count: {str(e)}")
        return 0
    except Exception as e:
        logger.error(f"❌ Unexpected error getting trace count: {str(e)}")
        return 0

async def get_trace_table_row_from_redis(trace_id: str) -> Dict[str, str]:
    """
    Retrieve a trace table row from Redis
    """
    redis_key = trace_id
    data = await redis_client.hgetall(redis_key)
    
    if not data:
        return None
    
    # Return only the table columns
    return {
        "ID": data.get('ID', ''),
        "Timestamp": data.get('Timestamp', ''),
        "Input": data.get('Input', ''),
        "Output": data.get('Output', ''),
        "Labels": data.get('Labels', ''),
        "First Token": data.get('First Token', ''),
        "Completion Time": data.get('Completion Time', ''),
        "Completion Token": data.get('Completion Token', ''),
        "Prompt Tokens": data.get('Prompt Tokens', ''),
        "Total Cost": data.get('Total Cost', ''),
        "Meta Data": data.get('Meta Data', ''),
        "Topic": data.get('Topic', ''),
        "Subtopic": data.get('Subtopic', ''),
        "Events": data.get('Events', '')
    }


async def get_trace_metrics_detail(payload):
    """
    Fetch ONLY the requested page, but get total count from LangWatch API
    """
    if hasattr(payload, 'dict'):
        payload_dict = payload.dict()  # Pydantic v1
    elif hasattr(payload, 'model_dump'):
        payload_dict = payload.model_dump()  # Pydantic v2
    elif isinstance(payload, dict):
        payload_dict = payload  # Already a dict
    else:
        # Handle dynamic object created with type()
        payload_dict = {
            'agents': getattr(payload, 'agents', 'All Agents'),
            'startDate': getattr(payload, 'startDate'),
            'endDate': getattr(payload, 'endDate'),
            'dateRange': getattr(payload, 'dateRange', ''),
            'offset': getattr(payload, 'offset', 0),
            'pageSize': getattr(payload, 'pageSize', 25)
        }

    start_timestamp = payload_dict['startDate']
    end_timestamp = payload_dict['endDate']
    
    start_dt = datetime.fromtimestamp(start_timestamp)
    end_dt = datetime.fromtimestamp(end_timestamp)
    
    # Get pagination params from request
    offset = payload_dict.get('offset', 0)
    page_size = payload_dict.get('pageSize', 25)
    
    logger.info(f"🔄 Fetching page: offset={offset}, pageSize={page_size}")
    
    # Prepare API payload for THIS PAGE ONLY
    api_payload = {
        'startDate': start_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        'endDate': end_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        'agents': payload_dict.get('agents', 'All Agents'),
        'offset': offset,
        'pageSize': page_size
    }
    
    # Make ONE API call - this returns:
    # - Current page traces
    # - TOTAL count of all traces
    logger.info(f"🔍 Calling get_traces_with_stats with pageSize={page_size}, fetch_all=True")
    traces_metrics = await get_traces_with_stats(api_payload, fetch_all = True)
    
    if not traces_metrics:
        return {
            'trace_details': [],
            'trace_stats': {},
            'pagination': {
                'total_records': 0,      # Total across all pages
                'page_offset': offset,
                'page_size': page_size,
                'returned_records': 0     # Current page only
            }
        }
    
    trace_details = traces_metrics.get('trace_details', [])
    trace_stats = traces_metrics.get('trace_stats', {})
    pagination = traces_metrics.get('pagination', {})
    
    # pagination['total_records'] contains the OVERALL count
    # trace_details contains only the current page
    
    logger.info(f"✅ Page {offset//page_size + 1}: {len(trace_details)} traces")
    logger.info(f"📊 Total traces available: {pagination.get('total_records', 0)}")
    
    return {
        'trace_details': trace_details,
        'trace_stats': trace_stats,
        'pagination': pagination
    }

def update_techops_cards(val, daterange):
    """
    Update the card metrices using imported config and return full payload
    """
    try:
        # Get the payload from imported config
        payload = c.payload.copy()  # Create a copy to avoid modifying original

        success_description = f"{val['success_count']} successful / {val['failure_count']} failed"

        
        # Update the totalRequests value
        payload['dashboarddata']['cards'][0]['totalRequests']['value'] = val["total_requests"]
        payload['dashboarddata']['cards'][0]['totalRequests']['description'] = daterange
        payload['dashboarddata']['cards'][0]['successRate']['value'] = val["success_rate"]
        payload['dashboarddata']['cards'][0]['successRate']['description'] = success_description
        payload['dashboarddata']['cards'][0]['avgLatency']['value'] = val["avg_latency_seconds"]
        
    
        logger.info(f"Successfully updated card metrics value to {val}")
       
        
        # Return formatted JSON string
        return payload
        
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return None

def update_trace_details(traces_list, pagination):
    """
    Update the totalRequests value using imported config and return full payload
    """
    try:
        # Get the payload from imported config
        payload = c.traces_payload.copy()  # Create a copy to avoid modifying original

               
        payload['data']['headers'] = TRACE_TABLE_COLUMNS
        payload['data']['data'] = traces_list
        payload['data']['pagination']['offset'] = pagination.get('page_offset', 0)
        payload['data']['pagination']['pageSize'] = pagination.get('page_size', 25)
        payload['data']['pagination']['totalTraces'] = pagination.get('total_records', 0)
        
        logger.info(f"Successfully updated traces table")
       
        # Return formatted JSON string
        # return json.dumps(payload, indent=2)
        return payload
        
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return None

def update_thread_details(data):
    """
    Update the Thread details using imported config and return full payload with metadata
    """
    try:
        # Get the payload from imported config
        payload = c.thread_payload.copy()  # Create a copy to avoid modifying original

        trace_id = data.get("trace_id", "")
        thread_data = {trace_id: data.get("span_conversations", [])}       
        
        payload['data']['messageThreadDetails']['data'] = thread_data
        
        # Add metadata section
        metadata = data.get("metadata", {})
        if metadata:
            payload['data']['messageTracesDetails']['metadata'] = {
                trace_id: metadata
            }
        
        # Add span details section
        span_details = data.get("span_details", [])
        if span_details:
            payload['data']['messageTracesDetails']['data'] = {
                trace_id: span_details
            }
        
        logger.info(f"Successfully updated thread details with metadata")
       
        
        return payload
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return None

async def fetch_traces_directly(request: tracesTable, use_mock_fallback: bool = True):
    """
    Direct fetch from LangWatch API without Redis caching
    Used as fallback when Redis is unavailable
    Returns: (table_data, total_count)
    """
    try:
        # Fetch traces from LangWatch API for the requested page
        single_request_payload = {
            'startDate': request.startDate,
            'endDate': request.endDate,
            'agents': request.agents[0] if len(request.agents) == 1 else "All Agents",
            'offset': request.offset,
            'pageSize': request.pageSize
        }
        
        result = await get_trace_metrics_detail(single_request_payload)
        
        if not result:
            # API returned no data - try mock fallback if enabled
            if use_mock_fallback:
                logger.warning("⚠️ API returned no data - falling back to mock data")
                return fetch_mock_traces(request)
            return [], 0
        
        all_traces = result.get('trace_details', [])
        pagination = result.get('pagination', {})
        total_count = pagination.get('total_records', len(all_traces))
        
        # Limit traces to the requested pageSize (in case API returns more)
        start_idx = request.offset
        end_idx = request.offset + request.pageSize
        limited_traces = all_traces[start_idx:end_idx]
                
        logger.info(f"📊 API returned {len(all_traces)} traces, limiting to {len(limited_traces)} for page size {request.pageSize}")
        
        # Format traces to match Redis format
        formatted_traces = []
        for trace in limited_traces:
            timestamp_ms = trace.get('timestamp', 0)
            formatted_timestamp = ""
            if timestamp_ms:
                try:
                    dt = datetime.fromtimestamp(timestamp_ms / 1000)
                    formatted_timestamp = dt.strftime("%m/%d/%Y, %I:%M:%S %p")
                except:
                    pass
            
            prompt_tokens = trace.get('prompt_tokens') or 0
            completion_tokens = trace.get('completion_tokens') or 0
            total_cost = (prompt_tokens * 0.00001) + (completion_tokens * 0.00003)
            
            formatted_traces.append({
                'ID': trace.get('trace_id', ''),
                'Timestamp': formatted_timestamp,
                'Input': sanitize_string(str(trace.get('input', '')))[:200],
                'Output': sanitize_string(str(trace.get('output', '')))[:200],
                'Labels': '',
                'First Token': '',
                'Completion Time': f"{trace.get('completion_time_seconds', 0)} seconds",
                'Completion Token': str(completion_tokens),
                'Prompt Tokens': str(prompt_tokens),
                'Total Cost': f"${total_cost:.5f}",
                'Meta Data': sanitize_string(json.dumps(trace.get('metadata', {})))[:500],
                'Topic': '',
                'Subtopic': '',
                'Events': '',
            })
        
        return formatted_traces, total_count
        
    except Exception as e:
        logger.error(f"❌ Error in fetch_traces_directly: {str(e)}")
        # Final fallback to mock data
        if use_mock_fallback:
            logger.warning("⚠️ API failed - falling back to mock data")
            return fetch_mock_traces(request)
        return [], 0


def fetch_mock_traces(request: tracesTable):
    """
    Fetch mock traces data as final fallback
    Returns: (table_data, total_count)
    """
    try:
        logger.info("⚠️ Loading mock data from traces_payload")
        
        # Load mock data from imported traces_payload
        mock_data = traces_payload
        
        # Extract data from mock
        mock_traces = mock_data.get('data', {}).get('data', [])
        
        if not mock_traces:
            logger.warning("⚠️ Mock data is empty")
            return [], 0
        
        # Apply pagination to mock data
        start_idx = request.offset
        end_idx = request.offset + request.pageSize
        paginated_traces = mock_traces[start_idx:end_idx]
        
        total_traces = len(mock_traces)
        
        logger.info(f"✅ Returning {len(paginated_traces)} mock traces (total: {total_traces})")
        
        return paginated_traces, total_traces
        
    except Exception as e:
        logger.error(f"❌ Error loading mock data: {str(e)}")
        return [], 0

@router.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "OpenAI Usage API",
        "endpoints": {
            "POST /dashboard/techOps": "Get total requests count for last 24 hours (default)",
            "GET /health": "Health check",
            "GET /docs": "API documentation"
        }
    }

@router.post("/dashboard/techOps")
async def get_dashboard_metrics(request: techOpsCard):
    """
    Get card Metrics for Techops Dashboard from langwatch
    Fetches ALL traces for accurate statistics
    Falls back to mock data if API is unavailable
    """
    try:
        logger.info(f"📥 Received request: agents={request.agents}, dateRange={request.dateRange}")
        logger.info(f"📅 Timestamps: startDate={request.startDate}, endDate={request.endDate}")
        
        # Convert timestamps for API call
        start_dt = datetime.fromtimestamp(request.startDate)
        end_dt = datetime.fromtimestamp(request.endDate)
        
        payload = {
            'startDate': start_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            'endDate': end_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            'agents': request.agents[0] if len(request.agents) == 1 else "All Agents",
            'offset': 0,
            'pageSize': 25
        }
        
        # Try to fetch from API
        try:
            # ✅ Fetch ALL traces for accurate statistics
            result = await get_traces_with_stats(payload, fetch_all=True)
            
            if result and result.get('trace_stats'):
                trace_stats = result.get('trace_stats', {})
                logger.info(f"📊 Trace stats (from ALL traces): {trace_stats}")
                
                metrics_response = update_techops_cards(trace_stats, request.dateRange)
                
                if metrics_response:
                    logger.info(f"✅ Successfully generated metrics response from API")
                    return metrics_response
            
            # API returned empty data - fall back to mock
            logger.warning("⚠️ API returned no data - falling back to mock metrics")
            
        except Exception as api_error:
            logger.warning(f"⚠️ API error: {str(api_error)} - falling back to mock metrics")
        
        # Fallback to mock data
        logger.info("📦 Returning mock dashboard metrics")
        mock_payload = c.payload.copy()
        
        # Update the description with the requested date range
        if mock_payload.get('dashboarddata', {}).get('cards'):
            cards = mock_payload['dashboarddata']['cards'][0]
            if 'totalRequests' in cards:
                cards['totalRequests']['description'] = request.dateRange or "Mock Data"
        
        return mock_payload
    
    except Exception as e:
        logger.error(f"❌ Unexpected error in get_dashboard_metrics: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        
        # Last resort - return mock data even on unexpected errors
        logger.info("📦 Returning mock dashboard metrics (error fallback)")
        return c.payload.copy()
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Unexpected error in get_dashboard_metrics: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

@router.post("/dashboard/tracesTable")
async def get_dashboard_traces_metrics(request: tracesTable):
    """
    Get paginated traces for Techops Dashboard
    Uses Redis cache with unique keys per date range/agent
    Falls back to direct API call if Redis is unavailable
    """
    try:
        logger.info(f"📥 Received tracesTable request: agents={request.agents}, dateRange={request.dateRange}")
        logger.info(f"📅 Timestamps: start={request.startDate}, end={request.endDate}, offset={request.offset}, pageSize={request.pageSize}")
        
        # Create a unique cache key for this date range + agent
        agents_str = "_".join(sorted(request.agents)) if request.agents else "all"
        cache_key = f"traces:{agents_str}:{request.startDate}:{request.endDate}"
        
        # Try Redis cache first
        use_cache = False
        cached_metadata = None
        
        try:
            cached_metadata = await redis_client.get(f"{cache_key}:metadata")
            use_cache = cached_metadata is not None
            if use_cache:
                logger.info(f"🎯 Cache hit! Using cached data: {cache_key}")
        except (redis.RedisError, redis.ConnectionError, redis.TimeoutError) as redis_err:
            logger.warning(f"⚠️ Redis error (will use direct fetch): {str(redis_err)}")
            use_cache = False
        
        # Fetch data
        table_data = []
        total_count = 0
        
        if use_cache and cached_metadata:
            # Try to get from Redis cache
            try:
                total_count = int(cached_metadata)
                table_data = await get_traces_from_redis_by_key(
                    cache_key,
                    request.offset,
                    request.pageSize
                )
                
                if not table_data:
                    # Cache might be corrupted or expired
                    logger.warning("⚠️ Redis cache returned no data. Falling back to direct API call")
                    table_data, total_count = await fetch_traces_directly(request, use_mock_fallback=True)
                else:
                    logger.info(f"📄 Retrieved {len(table_data)} traces from Redis cache")
                    
            except (redis.RedisError, redis.ConnectionError, redis.TimeoutError, Exception) as e:
                logger.warning(f"⚠️ Failed to retrieve from Redis cache: {str(e)}. Falling back to direct API call")
                # Fallback: Fetch directly from API
                table_data, total_count = await fetch_traces_directly(request, use_mock_fallback=True)
        else:
            # Cache miss or Redis unavailable - fetch from API
            logger.info(f"⚠️ Cache miss or Redis unavailable. Fetching from LangWatch API")
            
            # Try to fetch and cache all traces
            redis_available = False
            try:
                await redis_client.ping()
                redis_available = True
                logger.info("✅ Redis is available - will fetch all traces and cache")
            except (redis.RedisError, redis.ConnectionError, redis.TimeoutError):
                logger.warning("⚠️ Redis unavailable - will fetch only requested page")
                redis_available = False
            
            if redis_available:
            # If Redis is available, fetch all and cache
                try:
                    # Create single request for ALL traces
                    single_request_payload = {
                        'startDate':  request.startDate,
                        'endDate': request.endDate,
                        'agents': request.agents[0] if len(request.agents) == 1 else "All Agents",
                        'offset': 0,
                        'pageSize': 10000  # Fetch all at once
                    }
                    
                    result = await get_trace_metrics_detail(single_request_payload)
                    
                    if not result:
                        logger.warning("⚠️ No traces found in LangWatch")
                        # Fallback to paginated fetch
                        table_data, total_count = await fetch_traces_directly(request, use_mock_fallback=True)
                    else:
                        all_traces = result.get('trace_details', [])
                        total_count = len(all_traces)
                        logger.info(f"✅ Fetched {total_count} traces from LangWatch")
                        
                        # Try to cache the results
                        try:
                            stored_count = await store_traces_in_redis_with_key(all_traces, cache_key)
                            if stored_count > 0:
                                await redis_client.setex(
                                    f"{cache_key}:metadata",
                                    3600,  # 1 hour TTL
                                    str(total_count)
                                )
                                logger.info(f"💾 Cached {stored_count} traces in Redis")
                                
                                # Now get the requested page from cache
                                table_data = await get_traces_from_redis_by_key(
                                    cache_key,
                                    request.offset,
                                    request.pageSize
                                )
                            else:
                                # Caching failed, but we have all traces - paginate manually
                                logger.warning("⚠️ Failed to cache traces. Paginating from fetched data")
                                start_idx = request.offset
                                end_idx = request.offset + request.pageSize
                                
                                # Format the requested page
                                table_data = []
                                for trace in all_traces[start_idx:end_idx]:
                                    # Use same formatting as fetch_traces_directly
                                    timestamp_ms = trace.get('timestamp', 0)
                                    formatted_timestamp = ""
                                    if timestamp_ms:
                                        try:
                                            dt = datetime.fromtimestamp(timestamp_ms / 1000)
                                            formatted_timestamp = dt.strftime("%m/%d/%Y, %I:%M:%S %p")
                                        except:
                                            pass
                                    
                                    prompt_tokens = trace.get('prompt_tokens') or 0
                                    completion_tokens = trace.get('completion_tokens') or 0
                                    total_cost = (prompt_tokens * 0.00001) + (completion_tokens * 0.00003)
                                    
                                    table_data.append({
                                        'ID': trace.get('trace_id', ''),
                                        'Timestamp': formatted_timestamp,
                                        'Input': sanitize_string(str(trace.get('input', '')))[:200],
                                        'Output': sanitize_string(str(trace.get('output', '')))[:200],
                                        'Labels': '',
                                        'First Token': '',
                                        'Completion Time': f"{trace.get('completion_time_seconds', 0)} seconds",
                                        'Completion Token': str(completion_tokens),
                                        'Prompt Tokens': str(prompt_tokens),
                                        'Total Cost': f"${total_cost:.5f}",
                                        'Meta Data': sanitize_string(json.dumps(trace.get('metadata', {})))[:500],
                                        'Topic': '',
                                        'Subtopic': '',
                                        'Events': '',
                                    })
                                
                        except (redis.RedisError, redis.ConnectionError, redis.TimeoutError) as redis_err:
                            logger.warning(f"⚠️ Failed to cache in Redis: {str(redis_err)}. Using direct pagination")
                            # If caching failed, fall back to direct paginated fetch
                            table_data, total_count = await fetch_traces_directly(request, use_mock_fallback=True)
                            
                except Exception as e:
                    logger.error(f"❌ Error fetching traces: {str(e)}")
                    # Final fallback - fetch only requested page
                    table_data, total_count = await fetch_traces_directly(request, use_mock_fallback=True)
            else:
                # Redis is down - fetch only the requested page directly (no caching attempt)
                logger.info("⚠️ Skipping cache attempt - fetching only requested page")
                table_data, total_count = await fetch_traces_directly(request, use_mock_fallback=True)
        
        # If still no data, return empty result
        if not table_data:
            logger.info("📄 No trace data available")
            return {
                "status": "success",
                "statuscode": 200,
                "message": "No traces found",
                "data": {
                    "headers": TRACE_TABLE_COLUMNS,
                    "data": [],
                    "pagination": {
                        "offset": request.offset,
                        "pageSize": request.pageSize,
                        "totalTraces": 0
                    }
                }
            }
        
        logger.info(f"📄 Retrieved {len(table_data)} traces for page {request.offset//request.pageSize + 1}")
        
        # Format response
        trace_table = update_trace_details(table_data, {
            'total_records': total_count,
            'page_offset': request.offset,
            'page_size': request.pageSize,
            'returned_records': len(table_data)
        })
        
        if trace_table:
            logger.info(f"✅ Successfully returning traces table")
            return trace_table
        else:
            logger.error("❌ update_trace_details returned None")
            raise HTTPException(status_code=400, detail="Failed to format traces table")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Unexpected error in get_dashboard_traces_metrics: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.post("/dashboard/techOps/traces")
async def get_threadntrace_details(request: traceDetails):

    data = await threadntrace_detail_to_redis(request.traceId)
    if data:
        thread_detail = update_thread_details(data)
        if thread_detail:
            logger.info(f"✅ Returning response with {len(thread_detail)} traces")
            
            # ✅ Return combined response
            return thread_detail
        else:
            raise HTTPException(status_code=400, detail="Failed to get usage data")
        
    else:
        raise HTTPException(status_code=404, detail="Trace not found")
            
@router.get("/dashboard/techOpsFilters")
def get_tech_ops_filters():
    try:
        get_payload = c.get_payload.copy()
        if get_payload:
            return get_payload
        else:
            return {"error": "No payload found"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@router.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler for techops router"""
    logger.info("Shutting down TechOps module")
    await close_redis_connection()


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

# if __name__ == "__main__":
#     import uvicorn    
#     uvicorn.run(app, host="localhost", port=8022)
