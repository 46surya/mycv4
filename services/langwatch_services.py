import calendar
from collections import defaultdict
from datetime import date, datetime, timedelta
import json
import logging


logger = logging.getLogger(__name__)

def format_change(change):
    if isinstance(change, (int, float)):
        return f"{'+' if change > 0 else ''}{change}%"
    return "N/A from previous month"

def format_number_short(n):
    if n >= 1_000_000_000:
        return f"{n / 1_000_000_000:.2f}B"
    elif n >= 1_000_000:
        return f"{n / 1_000_000:.2f}M"
    elif n >= 1_000:
        return f"{n / 1_000:.2f}k"
    else:
        return f"{n:.0f}"

def format_langwatch_overview_response(date_range, current_metrics, previous_metrics):
    """
    Format LangWatch overview metrics response including total cost, tokens, and requests.
    
    Args:
        current_metrics: Current period metrics from LangWatch
        previous_metrics: Previous period metrics from LangWatch
    
    Returns:
        Formatted response dict
    """
    try:
        if isinstance(current_metrics, str):
            current_metrics = json.loads(current_metrics)
        if isinstance(previous_metrics, str):
            previous_metrics = json.loads(previous_metrics)
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as e:
        logger.warning(f"Error parsing LangWatch metrics: {e}")
        
    # Extract current metrics from series data
    total_requests = 0
    prompt_tokens = 0
    completion_tokens = 0
    total_tokens = 0
    total_cost = 0
    for series_item in current_metrics.get("currentPeriod", []):     
        for key, value in series_item.items():
            if "metadata.trace_id/cardinality" in key:
                total_requests += int(value) if value is not None else 0
            elif "prompt_tokens" in key:
                prompt_tokens += int(value)
            elif "completion_tokens" in key:
                completion_tokens += int(value)
            elif "total_tokens" in key:
                total_tokens += int(value)
            elif "total_cost" in key:
                total_cost += float(value)
    
    # Extract previous metrics
    previous_cost = 0
    previous_requests = 0
    
    for series_item in previous_metrics.get("currentPeriod", []):
        for key, value in series_item.items():
            if "metadata.trace_id/cardinality" in key:
                previous_requests += int(value) if value is not None else 0
            elif "total_cost" in key:
                previous_cost += float(value)
    # Calculate percentage changes
    if previous_cost == 0:
        cost_percentage_change = 0 if total_cost == 0 else 'N/A'
    else:
        cost_percentage_change = round(((total_cost - previous_cost) / previous_cost) * 100, 2) if previous_cost else 0
        
    # cost_icon = "bi-graph-up-arrow" if cost_percentage_change >= 0 else "bi-graph-down-arrow"
    if previous_requests == 0:
        requests_percentage_change = 0 if total_requests == 0 else 'N/A'
    else:
        requests_percentage_change = round(((total_requests - previous_requests) / previous_requests) * 100, 2) if previous_requests else 0
        
    # requests_icon = "bi-graph-up-arrow" if requests_percentage_change >= 0 else "bi-graph-down-arrow"
    # Prepare response
    response = {
        "status": "success",
        "statuscode": 200,
        "message": "Data found",
        "requestedby": "47637b72-5325-413a-ab12-df557df9f637",
        "requestedon": datetime.utcnow().isoformat() + "Z",
        "traceid": "47637b72-5325-413a-ab12-df557df9f637",
        "appversion": "v1.0",
        "dashboarddata": {
            "cards": [
                {
                    "totalSpend": {
                        "value": round(total_cost, 4),
                        "currency": "$",
                        "title": "Total Spend",
                        # "subicon": cost_icon,
                        "description": format_change(date_range, cost_percentage_change)
                    },
                    "totalTokens": {
                        "value": format_number_short(total_tokens),
                        "title": "Total Tokens",
                        "description": f"{format_number_short(prompt_tokens)} prompt / {format_number_short(completion_tokens)} completion"
                    },
                    # "promptTokens": {
                    #     "value": format_number_short(prompt_tokens),
                    #     "title": "Prompt Tokens",
                    #     "description": "Input tokens used"
                    # },
                    # "completionTokens": {
                    #     "value": format_number_short(completion_tokens),
                    #     "title": "Completion Tokens",
                    #     "description": "Output tokens generated"
                    # },
                    "totalRequests": {
                        "value": total_requests,
                        "title": "Total Requests",
                        # "subicon": requests_icon,
                        "description": format_change(date_range, requests_percentage_change)
                    },
                    "avgCost":{
                        "value": total_cost/total_requests if total_cost > 0 and total_requests > 0 else 0,
                        "title": "Avg Cost/Request",
                        "description": "Across all agents"
                    }
                }
            ],
            "spendCategories": {
                "data": [
                    {"name": "Sub Agents", "value": 5000, "color": "#E1AA6E"},
                    {"name": "Super Agent", "value": 3000, "color": "#F8D5B0"}
                ],
                "title": "Agent Spend Breakdown",
                "subtitle": "Super-agent vs sub-agents",
            }
        }
    }
    
    return response


def format_langwatch_spend_trend_response(spend_trend_data):
    """
    Format LangWatch spend trend response for last 9 months.
    
    Args:
        spend_trend_data: Spend trend data from LangWatch
    
    Returns:
        Formatted response dict
    """
    try:
        if isinstance(spend_trend_data, str):
            spend_trend_data = json.loads(spend_trend_data)
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as e:
        logger.warning(f"Error parsing LangWatch spend trend data: {e}")
    
    today = date.today()
    last_nine_months = []
    
    # Generate last 9 months

    for i in range(8, -1, -1):  # Go from 8 months ago to now
        year = today.year
        month = today.month - i
        while month <= 0:
            year -= 1
            month += 12
        last_nine_months.append((year, month))

    # Step 2: Aggregate spend per month
    monthly_spend = defaultdict(float)

    for item in spend_trend_data.get("currentPeriod", []):
        date_str = item.get("date")
        cost = item.get("performance.total_cost/sum", 0)

        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%dT%H:%M:%S.%fZ")
            year_month = (date_obj.year, date_obj.month)
            if year_month in last_nine_months:
                monthly_spend[year_month] += float(cost)
        except Exception as e:
            print(f"Error parsing date {date_str}: {e}")

    # Step 3: Build trend data
    trend_data = []
    for year, month in last_nine_months:
        label = f"{calendar.month_abbr[month]}"
        amount = round(monthly_spend.get((year, month), 0), 2)
        trend_data.append({
            "month": label,
            "amount": amount
        })
    
    response = {
        "status": "success",
        "statuscode": 200,
        "message": "Data found",
        "requestedby": "47637b72-5325-413a-ab12-df557df9f637",
        "requestedon": datetime.utcnow().isoformat() + "Z",
        "traceid": "47637b72-5325-413a-ab12-df557df9f637",
        "appversion": "v1.0",
        "data": {
            "spendTrend": {
                "data": trend_data,
                "title": "Spend Trend",
                "subtitle": "Last 9 months spending from LangWatch"
            }
        }
    }
    
    return response


def format_langwatch_request_trend_response(request_trend_data):
    """
    Format LangWatch request trend response for last 7 days.
    
    Args:
        request_trend_data: Request trend data from LangWatch
    
    Returns:
        Formatted response dict
    """
    try:
        if isinstance(request_trend_data, str):
            request_trend_data = json.loads(request_trend_data)
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as e:
        logger.warning(f"Error parsing LangWatch request trend data: {e}")
    
    weekday_map = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

    today = datetime.utcnow().date()
    last_7_days = [(today - timedelta(days=i)) for i in reversed(range(7))]

    # Mapping from date (YYYY-MM-DD) to weekday label
    date_to_weekday = {d.isoformat(): weekday_map[d.weekday()] for d in last_7_days}

    # Initialize request counts per date
    request_counts = defaultdict(int)
    
    for item in request_trend_data.get("currentPeriod", []):
        date_str = item.get("date")
        requests = item.get("metadata.trace_id/cardinality", 0)

        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%dT%H:%M:%S.%fZ").date()
            if date_obj in last_7_days:
                request_counts[date_obj.isoformat()] += int(requests)
        except Exception as e:
            print(f"Error parsing date {date_str}: {e}")

    # Build trend data
    trend_data = []
    for d in last_7_days:
        iso_date = d.isoformat()
        label = date_to_weekday[iso_date]
        count = request_counts.get(iso_date, 0)
        trend_data.append({
            "day": label,
            "requests": count
        })
    
    response = {
        "status": "success",
        "statuscode": 200,
        "message": "Data found",
        "requestedby": "47637b72-5325-413a-ab12-df557df9f637",
        "requestedon": datetime.utcnow().isoformat() + "Z",
        "traceid": "47637b72-5325-413a-ab12-df557df9f637",
        "appversion": "v1.0",
        "data": {
            "requestTrend": {
                "data": trend_data,
                "title": "Request Trend",
                "subtitle": "Last 7 days API requests from LangWatch"
            }
        }
    }
    
    return response


def format_langwatch_api_model_usage_response(model_usage_data, start_date, end_date):
    """
    Format API model usage response showing model-wise request and cost breakdown for a specific date.
    """
    try:
        if isinstance(model_usage_data, str):
            model_usage_data = json.loads(model_usage_data)
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as e:
        logger.warning(f"Error parsing API model usage data: {e}")

    model_stats = model_usage_data.get("models", {})
    # Build data array with formatted model usage
    data_array = []
    for model_name, stats in model_stats.items():
        requests_formatted = f"{int(stats['requests']):,}"
        cost_formatted = f"${float(stats['cost']):.2f}"        
        data_array.append({
            "model": model_name,
            "requests": requests_formatted,
            "cost": cost_formatted
        })
    
    response = {
        "status": "success",
        "statuscode": 200,
        "message": "Data found",
        "requestedby": "47637b72-5325-413a-ab12-df557df9f637",
        "requestedon": datetime.utcnow().isoformat() + "Z",
        "traceid": "47637b72-5325-413a-ab12-df557df9f637",
        "appversion": "v1.0",
        "data": {
            "apiModelUsage": {
                "data": data_array,
                "title": "API/Model Usage",
                "subtitle": "Usage by model type"
            }
        }
    }
    
    return response

def format_langwatch_chat_completions_response(completions_data):
    """
    Format LangWatch chat completions response for chart visualization.
    
    Args:
        completions_data: Chat completions data from LangWatch including api_response and date range
    
    Returns:
        Formatted response dict with daily completions data
    """
    try:
        api_response = completions_data.get("api_response", {})
        start_date = completions_data.get("start_date")
        end_date = completions_data.get("end_date")
        days = completions_data.get("days", 7)
        
        if isinstance(api_response, str):
            api_response = json.loads(api_response)
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as e:
        logger.warning(f"Error parsing LangWatch chat completions data: {e}")
        api_response = {}
        start_date = datetime.now() - timedelta(days=6)
        end_date = datetime.now()
        days = 7
    
    current_period = api_response.get("currentPeriod", [])
    
    # Map API data by date
    data_map = {}
    for item in current_period:
        date_str = item.get("date", "")
        if date_str:
            try:
                date_key = datetime.strptime(date_str, "%Y-%m-%dT%H:%M:%S.%fZ").date().isoformat()
                
                prompt_tokens = item.get("performance.prompt_tokens/sum", 0) or 0
                completion_tokens = item.get("performance.completion_tokens/sum", 0) or 0
                total_tokens = item.get("performance.total_tokens/sum", 0) or 0
                cost = item.get("performance.total_cost/sum")
                
                # Calculate cost if not provided (fallback estimation)
                if cost is None:
                    cost = (prompt_tokens + completion_tokens) / 1_000_000 * 2.50
                
                data_map[date_key] = {
                    "date": date_key,
                    "requests": item.get("metadata.trace_id/cardinality", 0) or 0,
                    "input_tokens": int(prompt_tokens),
                    "output_tokens": int(completion_tokens),
                    "total_tokens": int(total_tokens),
                    "cost": round(float(cost), 4)
                }
            except Exception as e:
                logger.warning(f"Error parsing date {date_str}: {e}")
    
    # Fill all days in range
    chart_data = []
    current = start_date.date() if isinstance(start_date, datetime) else start_date
    end = end_date.date() if isinstance(end_date, datetime) else end_date
    
    while current <= end:
        date_key = current.isoformat()
        chart_data.append(data_map.get(date_key, {
            "date": date_key,
            "requests": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0,
            "cost": 0.0
        }))
        current += timedelta(days=1)
    
    # Calculate summary
    summary = {
        "total_requests": sum(d["requests"] for d in chart_data),
        "total_input_tokens": sum(d["input_tokens"] for d in chart_data),
        "total_output_tokens": sum(d["output_tokens"] for d in chart_data),
        "total_tokens": sum(d["total_tokens"] for d in chart_data),
        "total_cost": round(sum(d["cost"] for d in chart_data), 4),
        "days_with_data": len([d for d in chart_data if d["requests"] > 0])
    }
    total_requests = sum(d["requests"] for d in chart_data)
    total_input_tokens = sum(d["input_tokens"] for d in chart_data)
    # Format start and end dates
    start_formatted = start_date.strftime("%b %d") if isinstance(start_date, datetime) else datetime.strptime(start_date, "%Y-%m-%d").strftime("%b %d")
    end_formatted = end_date.strftime("%b %d") if isinstance(end_date, datetime) else datetime.strptime(end_date, "%Y-%m-%d").strftime("%b %d")
    
    response = {
        "status": "success",
        "statuscode": 200,
        "message": "Data found",
        "requestedby": "47637b72-5325-413a-ab12-df557df9f637",
        "requestedon": datetime.utcnow().isoformat() + "Z",
        "traceid": "47637b72-5325-413a-ab12-df557df9f637",
        "appversion": "v1.0",
        "data": {
            "chatCompletions": {
                "title": "Chat Completions",
                "subtitle": f"Daily data from {start_formatted} to {end_formatted}",
                "totalRequests": total_requests,
                "totalInputTokens": total_input_tokens,
                "dateRange": {
                    "startdate": start_date.strftime("%b %d") if isinstance(start_date, datetime) else start_date,
                    "enddate": end_date.strftime("%b %d") if isinstance(end_date, datetime) else end_date,
                    "days": len(chart_data)
                },
                # "summary": summary,
                "series": chart_data
            }
        }
    }
    
    return response
