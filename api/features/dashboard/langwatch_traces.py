"""
LangWatch Traces Integration
Fetch and parse trace statistics from LangWatch API
"""
from fastapi import HTTPException
from fastapi.responses import JSONResponse
import logging
import os
import asyncio
import aiohttp
import requests
from datetime import datetime
import re
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

logger = logging.getLogger(__name__)

# LangWatch API configuration
LANGWATCH_API_URL = os.getenv("LANGWATCH_ENDPOINT")
API_KEY = os.getenv("LANGWATCH_API_KEY")

if not API_KEY:
    logger.warning("LANGWATCH_API_KEY not found in environment variables")

def get_headers():
    """Get headers for LangWatch API requests"""
    return {
        "Content-Type": "application/json",
        "X-Auth-Token": API_KEY
    }

def extract_final_output(output_text):
    """Extract the final output from RunResult text"""
    if isinstance(output_text, str):
        match = re.search(r'- Final output \([^)]+\):\s*(.+?)(?:\n-|\Z)', output_text, re.DOTALL)
        if match:
            return match.group(1).strip()
        return output_text
    return str(output_text)

async def fetch_trace_detail(session, trace_id):
    """Fetch details for a single trace asynchronously"""
    url = f"{LANGWATCH_API_URL}/api/trace/{trace_id}"
    headers = get_headers()
    
    try:
        async with session.get(url, headers=headers, ssl=False) as response:
            response.raise_for_status()
            data = await response.json()
            logger.debug(f"Fetched trace: {trace_id}")
            return {
                "trace_id": trace_id,
                "status": "success",
                "data": data
            }
    except Exception as e:
        logger.error(f"Error fetching trace {trace_id}: {e}")
        return {
            "trace_id": trace_id,
            "status": "error",
            "error": str(e)
        }

def get_all_traces_from_langwatch(start_date=None, end_date=None):
    """Fetch all traces from LangWatch API"""
    if not LANGWATCH_API_URL or not API_KEY:
        logger.error("LangWatch API URL or API Key not configured")
        return None
    
    url = f"{LANGWATCH_API_URL}/api/trace/search"
    headers = get_headers()
    
    # Get date range
    if not start_date:
        start_date = "2024-01-01"
    if not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d")
    
    end_time = datetime.now().strftime("%H:%M:%S")
    
    payload = {
        "startDate": f"{start_date}T00:00:00Z",
        "endDate": f"{end_date}T{end_time}Z"
    }
    
    try:
        logger.info(f"Fetching traces from LangWatch (from {start_date} to {end_date})...")
        response = requests.post(url, headers=headers, json=payload, verify=False, timeout=30)
        response.raise_for_status()
        
        traces_data = response.json()
        logger.info(f"Successfully retrieved traces from LangWatch")
        
        return traces_data
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching traces: {e}")
        return None

def parse_trace_info(trace_detail):
    """Parse individual trace detail into required format"""
    if trace_detail['status'] != 'success':
        return None
    
    trace_data = trace_detail['data']
    trace_id = trace_detail['trace_id']
    
    parsed_info = {
        "trace_id": trace_id,
        "input_message": None,
        "output_message": None,
        "model": None,
        "status": trace_detail['status'],
        "timestamp": None,
        "completion_time_ms": None,
        "prompt_tokens": None,
        "completion_tokens": None,
        "metadata": trace_data.get('metadata', {})
    }
    
    spans = trace_data.get('spans', [])
    root_span = None
    llm_span = None
    
    for span in spans:
        if span.get('name') == 'JD Agent Run' or (span.get('type') == 'span' and span.get('input') is not None):
            root_span = span
        
        if span.get('type') == 'llm' and span.get('model'):
            llm_span = span
    
    # Extract input from root span
    if root_span and root_span.get('input'):
        input_value = root_span['input'].get('value', {})
        if isinstance(input_value, dict):
            parsed_info['input_message'] = input_value.get('user_input', '')
        else:
            parsed_info['input_message'] = str(input_value)
    
    # Extract output from root span
    if root_span and root_span.get('output'):
        output_value = root_span['output'].get('value', '')
        parsed_info['output_message'] = extract_final_output(output_value)
    
    # Extract model from LLM span
    if llm_span:
        parsed_info['model'] = llm_span.get('model')
        metrics = llm_span.get('metrics', {})
        if metrics:
            parsed_info['prompt_tokens'] = metrics.get('prompt_tokens')
            parsed_info['completion_tokens'] = metrics.get('completion_tokens')
    
    # Extract timestamps
    if root_span and root_span.get('timestamps'):
        timestamps = root_span['timestamps']
        started_at = timestamps.get('started_at')
        finished_at = timestamps.get('finished_at')
        
        if started_at:
            parsed_info['timestamp'] = datetime.fromtimestamp(started_at / 1000).isoformat()
        
        if started_at and finished_at:
            parsed_info['completion_time_ms'] = finished_at - started_at
    
    return parsed_info

async def get_trace_statistics():
    """
    Get trace statistics from LangWatch
    
    Returns:
        dict: Contains trace_stats with success_rate, success_count, failure_count
    """
    logger.info("Fetching live trace data from LangWatch...")
    
    try:
        # Step 1: Fetch all traces from LangWatch
        traces_response = get_all_traces_from_langwatch()
        
        if not traces_response:
            logger.warning("No response from LangWatch, using fallback values")
            return {
                "success_rate": "0%",
                "success_count": 0,
                "failure_count": 0,
                "total_traces": 0
            }
        
        # Extract trace IDs
        traces = traces_response.get('traces', [])
        trace_ids = [trace['trace_id'] for trace in traces if 'trace_id' in trace]
        
        logger.info(f"Found {len(trace_ids)} traces")
        
        if not trace_ids:
            return {
                "success_rate": "0%",
                "success_count": 0,
                "failure_count": 0,
                "total_traces": 0
            }
        
        # Step 2: Fetch detailed information for each trace asynchronously
        async with aiohttp.ClientSession() as session:
            tasks = [fetch_trace_detail(session, trace_id) for trace_id in trace_ids]
            trace_details_raw = await asyncio.gather(*tasks)
        
        # Step 3: Calculate statistics
        success_count = len([t for t in trace_details_raw if t['status'] == 'success'])
        failure_count = len(trace_details_raw) - success_count
        total_traces = len(trace_details_raw)
        success_rate = (success_count / total_traces * 100) if total_traces > 0 else 0
        
        trace_stats = {
            "total_traces": total_traces,
            "success_count": success_count,
            "failure_count": failure_count,
            "success_rate": f"{round(success_rate, 2)}%"
        }
        
        logger.info(f"Trace statistics: {trace_stats}")
        return trace_stats
        
    except Exception as e:
        logger.error(f"Error getting trace statistics: {e}")
        return {
            "success_rate": "0%",
            "success_count": 0,
            "failure_count": 0,
            "total_traces": 0
        }

async def get_full_traces():
    """
    Get combined trace statistics and details (live from LangWatch)
    
    Returns:
        dict: Contains trace_stats and trace_details
    """
    logger.info("Fetching live trace data from LangWatch...")
    
    try:
        # Step 1: Fetch all traces from LangWatch
        traces_response = get_all_traces_from_langwatch()
        
        if not traces_response:
            return [{
                "trace_stats": {
                    "total_traces": 0,
                    "success_count": 0,
                    "failure_count": 0,
                    "success_rate": "0%"
                },
                "trace_details": []
            }]
        
        # Extract trace IDs
        traces = traces_response.get('traces', [])
        trace_ids = [trace['trace_id'] for trace in traces if 'trace_id' in trace]
        
        logger.info(f"Found {len(trace_ids)} traces")
        
        if not trace_ids:
            return [{
                "trace_stats": {
                    "total_traces": 0,
                    "success_count": 0,
                    "failure_count": 0,
                    "success_rate": "0%"
                },
                "trace_details": []
            }]
        
        # Step 2: Fetch detailed information for each trace asynchronously
        async with aiohttp.ClientSession() as session:
            tasks = [fetch_trace_detail(session, trace_id) for trace_id in trace_ids]
            trace_details_raw = await asyncio.gather(*tasks)
        
        # Step 3: Parse trace details
        parsed_traces = []
        for trace_detail in trace_details_raw:
            parsed = parse_trace_info(trace_detail)
            if parsed:
                parsed_traces.append(parsed)
        
        # Step 4: Calculate statistics
        success_count = len([t for t in trace_details_raw if t['status'] == 'success'])
        failure_count = len(trace_details_raw) - success_count
        total_traces = len(trace_details_raw)
        success_rate = (success_count / total_traces * 100) if total_traces > 0 else 0
        
        trace_stats = {
            "total_traces": total_traces,
            "success_count": success_count,
            "failure_count": failure_count,
            "success_rate": f"{round(success_rate, 2)}%"
        }
        
        # Return in requested format
        response = [
            {
                "trace_stats": trace_stats,
                "trace_details": parsed_traces
            }
        ]
        
        logger.info(f"Successfully returned {len(parsed_traces)} trace details with statistics")
        return response
        
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return [{
            "trace_stats": {
                "total_traces": 0,
                "success_count": 0,
                "failure_count": 0,
                "success_rate": "0%"
            },
            "trace_details": []
        }]

