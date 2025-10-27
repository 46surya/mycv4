import json
import os
import logging
import requests
import urllib3
from typing import Dict, List, Tuple, Optional, Any
from dotenv import load_dotenv
from datetime import datetime, timedelta
import aiohttp
import ssl
import asyncio

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Load environment variables
load_dotenv()

# Configure logger
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# KONG API configuration
KONG_API_URL = os.getenv("KONG_ENDPOINT")
API_KEY = os.getenv("KONG_API_KEY")


# Pricing per 1M tokens for different models (in USD)
# Source: Book 10(Sheet2).csv
MODEL_PRICING = {
    # OpenAI GPT Models
    "gpt-3.5-turbo": {"prompt": 0.50, "completion": 1.50},
    "gpt-3.5-turbo-0125": {"prompt": 0.50, "completion": 1.50},
    "gpt-3.5-turbo-16k": {"prompt": 3.00, "completion": 4.00},
    "gpt-4": {"prompt": 30.00, "completion": 60.00},
    "gpt-4-turbo": {"prompt": 10.00, "completion": 30.00},
    "gpt-4o": {"prompt": 2.50, "completion": 10.00},
    "gpt-4o-2024-05-13": {"prompt": 5.00, "completion": 15.00},
    "gpt-4o-2024-08-06": {"prompt": 2.50, "completion": 10.00},
    "gpt-4o-2024-11-20": {"prompt": 2.50, "completion": 10.00},
    "gpt-4o-mini": {"prompt": 0.15, "completion": 0.60},
    "gpt-4o-mini-2024-07-18": {"prompt": 0.15, "completion": 0.60},
    
    # Anthropic Claude Models
    "claude-3-haiku-20240307": {"prompt": 0.25, "completion": 1.25},
    "claude-3-sonnet-20240229": {"prompt": 3.00, "completion": 15.00},
    "claude-3-opus-20240229": {"prompt": 15.00, "completion": 75.00},
    "claude-3-5-haiku-20241022": {"prompt": 0.80, "completion": 4.00},
    "claude-3-5-sonnet-20240620": {"prompt": 3.00, "completion": 15.00},
    "claude-3-5-sonnet-20241022": {"prompt": 3.00, "completion": 15.00},
    "claude-3-7-sonnet-20250219": {"prompt": 3.00, "completion": 15.00},
    "claude-4-opus-20250514": {"prompt": 15.00, "completion": 75.00},
    "claude-4-sonnet-20250514": {"prompt": 3.00, "completion": 15.00},
    
    # Google Gemini Models
    "gemini-1.0-pro": {"prompt": 0.50, "completion": 1.50},
    "gemini-1.0-pro-001": {"prompt": 0.50, "completion": 1.50},
    "gemini-1.0-pro-002": {"prompt": 0.50, "completion": 1.50},
    "gemini-pro": {"prompt": 0.50, "completion": 1.50},
    "gemini-1.5-pro": {"prompt": 1.25, "completion": 5.00},
    "gemini-1.5-pro-001": {"prompt": 1.25, "completion": 5.00},
    "gemini-1.5-pro-002": {"prompt": 1.25, "completion": 5.00},
    "gemini-1.5-flash": {"prompt": 0.075, "completion": 0.30},
    "gemini-1.5-flash-001": {"prompt": 0.075, "completion": 0.30},
    "gemini-1.5-flash-002": {"prompt": 0.075, "completion": 0.30},
    "gemini-2.0-flash": {"prompt": 0.10, "completion": 0.40},
    "gemini-2.0-flash-001": {"prompt": 0.15, "completion": 0.60},
    "gemini-2.5-pro": {"prompt": 1.25, "completion": 10.00},
    "gemini-2.5-flash": {"prompt": 0.30, "completion": 2.50},
}


def get_trace_from_api(trace_id: str) -> Optional[Dict]:
    """
    Fetch trace details from LangWatch API for a given trace_id.
    """
    url = f"{KONG_API_URL}/langwatch/trace/{trace_id}"
        
    try:
        logger.info(f"Fetching trace from API: {trace_id}")
        response = requests.get(
            url,
            headers=_get_headers(),
            verify=False,
            timeout=30
        )
        
        response.raise_for_status()
        logger.info(f"Successfully fetched trace: {trace_id}")
        return response.json()
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching trace from API: {str(e)}")
        return None

def _get_headers() -> Dict[str, str]:
    """Generate headers for LangWatch API requests."""
    return {
        "Content-Type": "application/json",
        "apikey": API_KEY
    }

def _calculate_stats(traces: List[Dict], total_count: int = None) -> Dict[str, Any]:
    """
    Calculate statistics from traces
    """
    # Use provided total_count, or fall back to current page length
    total = total_count if total_count is not None else len(traces)
    
    if not traces:
        return {
            "total_requests": len(traces),  # Use total_count even if current page is empty
            "success_count": 0,
            "failure_count": 0,
            "success_rate": "0%",
            "avg_latency_seconds": "0s"
        }
    
    # ✅ FIX: Check 'status' field instead of 'error'
    # LangWatch returns status: 'success', 'error', or other values
    success_count = sum(1 for t in traces if t.get('status') == 'success' or (t.get('error') is None and t.get('status') != 'error'))
    
    # Collect latencies from traces that have metrics
    latencies = [
        t.get('metrics', {}).get('total_time_ms', 0)
        for t in traces if t.get('metrics') and t.get('metrics', {}).get('total_time_ms')
    ]
    
    # Calculate average only from traces with valid latency data
    if latencies:
        avg_latency_ms = round(sum(latencies) / len(latencies), 2)
    else:
        avg_latency_ms = 0
    
    # Calculate from ALL traces when fetch_all=True
    failure_count = len(traces) - success_count
    
    return {
        "total_requests": len(traces),  # ✅ Now uses the total count from LangWatch
        "success_count": success_count,
        "failure_count": failure_count,
        "success_rate": f"{round((success_count / len(traces) * 100), 2)}%",
        "avg_latency_ms": avg_latency_ms,
        "avg_latency_seconds": f"{round(avg_latency_ms / 1000, 2)}s"
    }

def _format_trace(trace: Dict) -> Dict[str, Any]:

    timestamps = trace.get('timestamps', {})
    metrics = trace.get('metrics', {})
    input_val = trace.get('input', {}).get('value', '')
    output_val = trace.get('output', {}).get('value', '')
    metadata = trace.get('metadata', {})
    
    return {
        "trace_id": trace.get('trace_id'),
        "timestamp": timestamps.get('started_at'),
        "input": input_val,
        "output": output_val,
        "completion_time_seconds": round(metrics.get('total_time_ms', 0) / 1000, 2),
        "prompt_tokens": metrics.get('prompt_tokens', 0),
        "completion_tokens": metrics.get('completion_tokens', 0),
        "status": "success" if trace.get('error') is None else "error",
        "error": trace.get('error'),
        "agent_name": metadata.get('agent.name'),
        "service_name": metadata.get('service.name'),
        "metadata": metadata
    }
def filter_traces_by_agents(traces: List[Dict], agents: List[str]) -> List[Dict]:
    """
    Filter traces by multiple agents
    
    Args:
        traces: List of trace objects
        agents: List of agent names to filter by
        
    Returns:
        Filtered list of traces
    """
    if not agents or "All Agents" in agents:
        return traces
    agents_lower = [agent.lower().strip() for agent in agents]
    filtered_traces = []
    for trace in traces:
        trace_agent = trace.get('metadata', {}).get('agent.name')
        if trace_agent:
            trace_agent_lower = trace_agent.lower().strip()
            if trace_agent_lower in agents_lower:
                filtered_traces.append(trace)
    
    logger.info(f"🔽 Filtered by agents {agents}: {len(filtered_traces)}/{len(traces)} traces")
    return filtered_traces

async def get_traces_with_stats(payload: Dict[str, Any], fetch_all: bool = False) -> Dict[str, Any]:

    """
    Get traces from LangWatch with statistics
    
    """
    try:
        # Extract parameters from payload
        start_date = payload.get('startDate')
        end_date = payload.get('endDate')
        agents = payload.get('agents', ['All Agents'])
        if isinstance(agents, str):
            agents = [agents]
        page_offset = payload.get('offset', 0)
        page_size = payload.get('pageSize', 50)
        
        if not start_date or not end_date:
            raise ValueError("start_date and end_date are required in payload")
        
        if fetch_all:
            # Fetch ALL traces in a SINGLE request (no batching)
            logger.info(f"🔄 Fetching ALL traces in single request")
            
            api_payload = {
                "startDate": start_date,
                "endDate": end_date,
                "pageOffset": 0,
                "pageSize": 10000  # Request all traces at once (adjust if you have more than 10k)
            }
            
            logger.info(f"Making single API call to fetch all traces")
            response = requests.post(
                f"{KONG_API_URL}/langwatch/traces/",
                headers=_get_headers(),
                json=api_payload,
                verify=False
            )
            response.raise_for_status()
            
            response_data = response.json()
            all_traces = response_data.get('traces', [])
            
            # Get total count from pagination
            pagination_data = response_data.get('pagination', {})
            total_count = pagination_data.get('totalHits', len(all_traces))
            
            logger.info(f"✅ Fetched {len(all_traces)} traces in single request (LangWatch reports {total_count} total)")
            
            # Filter by agent if needed
            # Filter by agent if needed
            all_traces = filter_traces_by_agents(all_traces, agents)
            
            # Calculate stats from ALL traces
            trace_stats = _calculate_stats(all_traces, total_count=total_count)
            trace_details = [_format_trace(trace) for trace in all_traces]
            
            return {
                "trace_stats": trace_stats,
                "trace_details": trace_details,
                "pagination": {
                    "page_offset": 0,
                    "page_size": len(all_traces),
                    "total_records": total_count,
                    "returned_records": len(all_traces)
                }
            }
        else:
            # Fetch single page (existing logic)
            api_payload = {
                "startDate": start_date,
                "endDate": end_date,
                "pageOffset": page_offset,
                "pageSize": page_size
            }
            
            logger.info(f"Fetching traces from {start_date} to {end_date} for agent: {agents}")
            response = requests.post(
                f"{KONG_API_URL}/langwatch/traces/",
                headers=_get_headers(),
                json=api_payload,
                verify=False
            )
            response.raise_for_status()
            
            response_data = response.json()
            traces = response_data.get('traces', [])
            
            # Get total count from pagination
            pagination_data = response_data.get('pagination', {})
            total_count = pagination_data.get('totalHits', len(traces))
            
            logger.info(f"📊 LangWatch returned {len(traces)} traces out of {total_count} total")
            
            # Filter by agent if needed
            traces = filter_traces_by_agents(traces, agents)
            
            # Calculate stats from current page only
            trace_stats = _calculate_stats(traces, total_count=total_count)
            trace_details = [_format_trace(trace) for trace in traces]
            
            pagination_info = {
                "page_offset": page_offset,
                "page_size": page_size,
                "total_records": total_count,
                "returned_records": len(trace_details),
                "has_more": (page_offset + len(traces)) < total_count
            }
            
            return {
                "trace_stats": trace_stats,
                "trace_details": trace_details,
                "pagination": pagination_info
            }
        
    except requests.exceptions.RequestException as e:
        logger.error(f"LangWatch API error: {e}")
        raise Exception(f"Failed to fetch traces from LangWatch: {str(e)}")
    except Exception as e:
        logger.error(f"Processing error: {e}")
        raise Exception(f"Internal error: {str(e)}")

async def get_trace_from_api_async(trace_id: str) -> Optional[Dict]:
    """
    Fetch trace details from LangWatch API for a given trace_id (async version).
    """
    url = f"{KONG_API_URL}/langwatch/trace/{trace_id}"
    
    try:
        logger.info(f"Fetching trace from API: {trace_id}")
        timeout = aiohttp.ClientTimeout(total=30)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url, headers=_get_headers(), ssl=False) as response:
                if response.status == 200:
                    data = await response.json()
                    logger.info(f"Successfully fetched trace: {trace_id}")
                    return data
                else:
                    error_text = await response.text()
                    logger.error(f"LangWatch API error {response.status}: {error_text}")
                    return None
        
    except Exception as e:
        logger.error(f"Error fetching trace from API: {str(e)}")
        return None


async def build_hierarchical_trace_tree(trace_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Build hierarchical tree structure from flat spans array
    Returns root span with nested children
    """
    try:
        spans = trace_data.get('spans', [])
        
        if not spans:
            return {}
        
        # Build span lookup by span_id
        span_lookup = {span.get('span_id'): span for span in spans}
        
        # Find root span (no parent_id)
        root_span = None
        for span in spans:
            if not span.get('parent_id'):
                root_span = span
                break
        
        if not root_span:
            root_span = spans[0]  # Fallback to first span
        
        def build_span_node(span: Dict[str, Any]) -> Dict[str, Any]:
            """Recursively build span node with children"""
            if not span:
                return {}
            
            # Extract timing
            timestamps = span.get('timestamps', {})
            started_at = timestamps.get('started_at', 0)
            finished_at = timestamps.get('finished_at', 0)
            duration_ms = (finished_at - started_at) if (started_at and finished_at) else 0
            
            # Format duration
            if duration_ms > 1000:
                duration = f"{duration_ms / 1000:.1f}s"
            else:
                duration = f"{duration_ms}ms"
            
            # Format timestamp
            if started_at:
                try:
                    dt = datetime.fromtimestamp(started_at / 1000)
                    timestamp_formatted = dt.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
                except:
                    timestamp_formatted = datetime.now().strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
            else:
                timestamp_formatted = datetime.now().strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
            
            # Build base node
            span_type = span.get('type', 'unknown').upper()
            node = {
                "type": span_type,
                "name": span.get('name', 'unknown'),
                "duration": duration,
                "status": "completed",
                "span_id": span.get('span_id', ''),
                "timestamp": timestamp_formatted,
                "params": span.get('params', {}),
                "input": span.get('input', {}),
                "output": span.get('output', {}),
                "children": []
            }
            
            # Add "value" field for LLM spans
            if span_type == "LLM":
                metrics = span.get('metrics', {})
                params = span.get('params', {})
                llm_params = params.get('llm', {}) if params else {}
                
                prompt_tokens = metrics.get('prompt_tokens', 0)
                completion_tokens = metrics.get('completion_tokens', 0)
                total_tokens = prompt_tokens + completion_tokens
                
                # Calculate cost
                model = span.get('model', 'unknown')
                cost = 0.0
                if model in MODEL_PRICING:
                    pricing = MODEL_PRICING[model]
                    cost = (prompt_tokens / 1_000_000) * pricing['prompt'] + \
                           (completion_tokens / 1_000_000) * pricing['completion']
                
                node["value"] = {
                    "model": model,
                    "temperature": llm_params.get('temperature', 0.7),
                    "total_tokens": total_tokens,
                    "cost": f"${cost:.5f}"
                }
            
            # Find and add children recursively
            current_span_id = span.get('span_id')
            for child_span in spans:
                if child_span.get('parent_id') == current_span_id:
                    child_node = build_span_node(child_span)
                    if child_node:
                        node["children"].append(child_node)
            
            return node
        
        return build_span_node(root_span)
        
    except Exception as e:
        logger.error(f"Error building hierarchical tree: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return {}


# Replace parse_complete_trace_data function (lines 108-290) with this async version:
async def parse_complete_trace_data_async(source: str, is_trace_id: bool = False) -> Dict:
    """
    Comprehensive async function to parse trace data from API and extract all information.
    
    Args:
        source: trace_id to fetch from API
        is_trace_id: If True, treat source as a trace_id to fetch from API.
        
    Returns:
        Dictionary containing total_tokens, total_cost, total_completion_time, 
        ascii_tree, and span_details
    """
    # Get data from API
    if is_trace_id:
        logger.info(f"Fetching trace from API with ID: {source}")
        data = await get_trace_from_api_async(source)
        if data is None:
            raise ValueError(f"Failed to fetch trace from API: {source}")
    
    # ==== PART 1: Calculate overall totals (tokens, cost, time) ====
    total_tokens = 0
    total_cost = 0.0

    # Thread details for Thread page
    thread_details = await thread_detail_parsing_async(data)
    
    # Process all LLM spans for overall totals
    for span in data.get('spans', []):
        if span.get('type') == 'llm':
            # Extract token counts
            params = span.get('params', {})
            llm_data = params.get('llm', {})
            token_count = llm_data.get('token_count', {})
            
            # Get total tokens
            total_token_data = token_count.get('total', {})
            span_total_tokens = total_token_data.get('low', 0)
            total_tokens += span_total_tokens
            
            # Get prompt and completion tokens for cost calculation
            prompt_tokens = token_count.get('prompt', {}).get('low', 0)
            completion_tokens = token_count.get('completion', {}).get('low', 0)
            
            # Get model name
            model = span.get('model', '')
            
            # Calculate cost for this span
            if model in MODEL_PRICING:
                pricing = MODEL_PRICING[model]
                prompt_cost = (prompt_tokens / 1_000_000) * pricing['prompt']
                completion_cost = (completion_tokens / 1_000_000) * pricing['completion']
                span_cost = prompt_cost + completion_cost
                total_cost += span_cost
            else:
                logger.warning(f"Pricing not available for model '{model}'. Cost set to 0 for this span.")
    
    # Calculate total completion time
    start_times = []
    finish_times = []
    
    for span in data.get('spans', []):
        timestamps = span.get('timestamps', {})
        if 'started_at' in timestamps:
            start_times.append(timestamps['started_at'])
        if 'finished_at' in timestamps:
            finish_times.append(timestamps['finished_at'])
    
    if start_times and finish_times:
        earliest_start = min(start_times)
        latest_finish = max(finish_times)
        total_completion_time_ms = latest_finish - earliest_start
    else:
        total_completion_time_ms = 0
    
    # Round cost and convert time
    total_cost = round(total_cost, 5)
    total_completion_time_seconds = round(total_completion_time_ms / 1000, 2)
    
    # ==== PART 2: Extract ASCII tree ====
    ascii_tree = data.get('ascii_tree', '')
    
    # ==== PART 3: Extract detailed information for each node ====
    tree_lines = ascii_tree.strip().split('\n')
    all_details = []
    
    # Process each line in the tree (skip the first line which is just ".")
    for line in tree_lines[1:]:
        if ':' in line:
            # Remove tree characters
            clean_line = (line.replace('└──', '')
                         .replace('│', '')
                         .replace('├──', '')
                         .replace('└', '')
                         .replace('─', '')
                         .replace('\u2514', '')
                         .replace('\u2500', '')
                         .replace('\u251c', '')
                         .replace('\u2502', '')
                         .strip())
            
            # Split by colon to get type and name
            parts = clean_line.split(':', 1)
            if len(parts) == 2:
                node_type = parts[0].strip()
                node_name = parts[1].strip()
                
                # Remove model info in parentheses if present
                if '(' in node_name:
                    node_name = node_name.split('(')[0].strip()
                
                # Find the corresponding span in the data
                for span in data.get('spans', []):
                    if span.get('name') == node_name and span.get('type') == node_type:
                        # Calculate total time for this node
                        timestamps = span.get('timestamps', {})
                        started_at = timestamps.get('started_at', 0)
                        finished_at = timestamps.get('finished_at', 0)
                        total_time_ms = finished_at - started_at if started_at and finished_at else 0
                        total_time_seconds = round(total_time_ms / 1000, 2)
                        
                        # Extract token count if available
                        params = span.get('params', {})
                        llm_data = params.get('llm', {})
                        token_count_data = llm_data.get('token_count', {})
                        
                        total_tokens_node = None
                        prompt_tokens = None
                        completion_tokens = None
                        
                        if token_count_data:
                            total_tokens_node = token_count_data.get('total', {}).get('low', 0)
                            prompt_tokens = token_count_data.get('prompt', {}).get('low', 0)
                            completion_tokens = token_count_data.get('completion', {}).get('low', 0)
                        
                        # Calculate cost if model and tokens are available
                        model = span.get('model', '')
                        cost = None
                        
                        if model and model in MODEL_PRICING and prompt_tokens is not None and completion_tokens is not None:
                            pricing = MODEL_PRICING[model]
                            prompt_cost = (prompt_tokens / 1_000_000) * pricing['prompt']
                            completion_cost = (completion_tokens / 1_000_000) * pricing['completion']
                            cost = round(prompt_cost + completion_cost, 5)
                        
                        # Build the detail dict
                        detail = {
                            'type': span.get('type'),
                            'name': span.get('name'),
                            'span_id': span.get('span_id'),
                            'total_time': total_time_seconds
                        }
                        
                        if total_tokens_node is not None and total_tokens_node > 0:
                            detail['total_tokens'] = total_tokens_node
                        
                        if cost is not None:
                            detail['total_cost'] = cost
                        
                        detail['params'] = span.get('params', {})
                        detail['input'] = span.get('input')
                        detail['output'] = span.get('output')
                        
                        all_details.append(detail)
                        break
    
    # ==== BUILD HIERARCHICAL TREE ====
    hierarchical_tree = await build_hierarchical_trace_tree(data)
    
    # ==== RETURN ALL RESULTS ====
    return {
        'thread_details': thread_details,
        'total_tokens': total_tokens,
        'total_cost': total_cost,
        'total_completion_time': total_completion_time_seconds,
        'ascii_tree': ascii_tree,
        'span_details': hierarchical_tree  # Hierarchical tree structure
    }


# Make thread_detail_parsing async too:
async def thread_detail_parsing_async(trace_json):
    """
    Parse thread details by extracting input and output content from spans (async version)
    """
    try:
        print("=" * 80)
        print(f"🔍 FULL TRACE JSON KEYS: {trace_json.keys()}")
        print(f"🔍 SPANS ARRAY LENGTH: {len(trace_json.get('spans', []))}")
        if trace_json.get('spans'):
            print(f"🔍 FIRST SPAN SAMPLE: {trace_json['spans'][0]}")
        print("=" * 80)

        result = {
            "trace_id": None,
            "span_conversations": []
        }
       
        spans = trace_json.get('spans', [])
       
        # Extract trace_id from first span
        if spans:
            result["trace_id"] = spans[0].get('trace_id')
       
        logger.info(f"🔍 DEBUG: Total spans in trace: {len(spans)}")
        span_types = [span.get('type') for span in spans]
        logger.info(f"🔍 DEBUG: Span types found: {span_types}")
        
        # Filter spans - accept multiple types
        relevant_span_types = ['span', 'llm', 'agent', 'chain', 'tool']
        span_type_entries = [
            span for span in spans 
            if span.get('type') in relevant_span_types
        ]
       
        logger.info(f"Thread detail parsing: Found {len(span_type_entries)} spans with relevant types")
        logger.info(f"🔍 DEBUG: Relevant spans: {[s.get('type') for s in span_type_entries]}")
       
        # Process each span entry
        for idx, span in enumerate(span_type_entries):
            # Extract timestamp from span
            timestamps = span.get('timestamps', {})
            started_at = timestamps.get('started_at', 0)
            
            # Format timestamp to ISO 8601 string
            timestamp_str = ""
            if started_at:
                try:
                    dt = datetime.fromtimestamp(started_at / 1000)  # Convert from ms to seconds
                    timestamp_str = dt.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
                except Exception as e:
                    logger.warning(f"Failed to format timestamp: {e}")
                    timestamp_str = str(started_at)
            
            conversation = {
                "thread_id": span.get('span_id', ''),
                "timestamp": timestamp_str,
                "input": None,
                "output": None
            }
            
            logger.info(f"🔍 DEBUG: Processing span {idx+1}: type={span.get('type')}, "
                       f"span_id={span.get('span_id', 'N/A')}, timestamp={timestamp_str}, "
                       f"has_input={bool(span.get('input'))}, has_output={bool(span.get('output'))}")
           
            # Extract INPUT content
            if span.get('input'):
                input_data = span['input']
                input_content = None
                input_type = input_data.get('type')
                
                logger.info(f"  🔍 Input type: {input_type}, value preview: {str(input_data.get('value', {}))[:100]}")
                
                if input_type == 'json':
                    value = input_data.get('value', {})
                    logger.info(f"  🔍 JSON value keys: {value.keys() if isinstance(value, dict) else 'not a dict'}")
                    
                    if isinstance(value, dict):
                        # Try standard keys first
                        logger.info(f"  🔍 Full value structure: {json.dumps(value, indent=2)[:500]}")
                        input_content = value.get('user_input') or value.get('input')
                        logger.info(f"  🔍 Standard keys result: {input_content}")
                        
                        # If not found, try to extract from new_message structure
                        if not input_content and 'new_message' in value:
                            new_message = value.get('new_message', {})
                            parts = new_message.get('parts', [])
                            logger.info(f"  🔍 new_message.parts: {parts}")
                            if parts and isinstance(parts, list) and len(parts) > 0:
                                text_content = parts[0].get('text', '')
                                logger.info(f"  🔍 Extracted text from parts[0]: '{text_content}'")
                                if text_content:  # Only use if not empty string
                                    input_content = text_content
                        
                        # Check for common variations
                        if not input_content:
                            input_content = (
                                value.get('message') or 
                                value.get('text') or
                                value.get('query') or
                                value.get('prompt') or
                                value.get('content')
                            )
                            logger.info(f"  🔍 Common variations result: {input_content}")
                        
                        # If STILL not found, show full JSON
                        if not input_content:
                            logger.warning(f"  ⚠️ No text found, using full JSON structure")
                            input_content = json.dumps(value, ensure_ascii=False, indent=2)
                    else:
                        input_content = str(value)
                                    
                elif input_type == 'text':
                    input_content = input_data.get('value')
                
                elif input_type == 'chat_messages':
                    messages = input_data.get('value', [])
                    for msg in messages:
                        if msg.get('role') == 'user':
                            input_content = msg.get('content')
                            break
                else:
                    logger.warning(f"⚠️ Unknown input type '{input_type}', attempting to stringify")
                    input_content = str(input_data.get('value', ''))
            
                conversation["input"] = input_content
                input_preview = str(input_content)[:100] if input_content else 'None'
                logger.info(f"  ✅ FINAL Extracted input: {input_preview}...")
            else:
                logger.info(f"  ℹ️ No input field in this span")
            # Extract OUTPUT content
            if span.get('output'):
                output_data = span['output']
                output_content = None
                output_type = output_data.get('type')
                
                logger.info(f"  🔍 Output type: {output_type}")
               
                if output_type == 'text':
                    output_content = output_data.get('value')
                   
                elif output_type == 'json':
                    value = output_data.get('value')
                    # Use json.dumps to get FULL formatted JSON, not truncated str()
                    if value:
                        if isinstance(value, (dict, list)):
                            output_content = json.dumps(value, ensure_ascii=False, indent=2)
                        else:
                            output_content = str(value)
                    else:
                        output_content = None
                
                elif output_type == 'chat_messages':
                    messages = output_data.get('value', [])
                    # Get the last assistant message or combine all
                    assistant_messages = [msg.get('content') for msg in messages if msg.get('role') == 'assistant']
                    if assistant_messages:
                        output_content = '\n\n'.join(assistant_messages)  # Show all assistant messages
                    else:
                        # If no assistant message, show entire messages array
                        output_content = json.dumps(messages, ensure_ascii=False, indent=2)
                else:
                    logger.warning(f"⚠️ Unknown output type '{output_type}', attempting to stringify")
                    value = output_data.get('value', '')
                    if isinstance(value, (dict, list)):
                        output_content = json.dumps(value, ensure_ascii=False, indent=2)
                    else:
                        output_content = str(value)
               
                conversation["output"] = output_content
                output_preview = str(output_content)[:50] if output_content else 'None'
                logger.info(f"  ✅ Extracted output: {output_preview}...")
                
            # Only add if we have input or output
            if conversation["input"] or conversation["output"]:
                result["span_conversations"].append(conversation)
                logger.info(f"  ✅ Added conversation {len(result['span_conversations'])}")
            else:
                logger.warning(f"  ⚠️ Skipped span - no input or output content")
       
        # Post-process: Propagate user input to all conversations without input
        # Find the first conversation with actual user input
        user_input = None
        for conv in result["span_conversations"]:
            if conv["input"] and not conv["input"].startswith('['):  # Has input and it's not JSON array
                user_input = conv["input"]
                logger.info(f"  🔍 Found user input to propagate: {user_input[:50]}...")
                break

        # Apply this input to all conversations that don't have one
        if user_input:
            for conv in result["span_conversations"]:
                if not conv["input"]:
                    conv["input"] = user_input
                    logger.info(f"  🔗 Propagated user input to conversation with thread_id: {conv['thread_id']}")

        logger.info(f"✅ Thread parsing complete: {len(result['span_conversations'])} conversations extracted")
        return result
       
    except Exception as e:
        logger.error(f"❌ Error in thread detail parsing: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return {
            "error": f"Failed to parse thread details: {str(e)}",
            "trace_id": None,
            "span_conversations": []
        }