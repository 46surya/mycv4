import json
import logging
import calendar
from collections import defaultdict
from datetime import datetime, timedelta, timezone

from services.langwatch_services import format_number_short
from utils.telemetry import get_logger

logger = get_logger(__name__)


def format_openai_finops_response(cost_response, completion_response, percentage_cost_data, percentage_completion_data):
    # Extract spend    
    try:
        if isinstance(cost_response, str):
            cost_response = json.loads(cost_response)          
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as e:
        logger.warning(f"Error extracting spend: {e}")
        
    # try:
    #     if isinstance(completion_response, str):
    #         completion_response = json.loads(completion_response)

    # except (KeyError, IndexError, TypeError, json.JSONDecodeError) as e:
    #     logger.warning(f"Error extracting token/request data: {e}")
        
    try:
        if isinstance(percentage_cost_data, str):
            percentage_cost_data = json.loads(percentage_cost_data)

    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as e:
        logger.warning(f"Error extracting token/request data: {e}")

    # Extract token and request data
    total_spend = input_tokens = output_tokens = total_tokens = total_requests = previous_total_spend = previous_total_request = 0
    
    try:
        for bucket in cost_response.get("data", []):
            for result in bucket.get("results", []):
                total_spend += result.get("amount", {}).get("value", 0)
    except Exception as e:
        logger.warning(f"Error aggregating spend: {e}")
        total_spend = 0
        
    # --- Percentage Calc Response
    
    try:
        for bucket in percentage_cost_data.get("data", []):
            for result in bucket.get("results", []):
                previous_total_spend += result.get("amount", {}).get("value", 0)
    except Exception as e:
        logger.warning(f"Error aggregating spend: {e}")
        previous_total_spend = 0

    # --- Aggregate Usage ---
    try:
        for data in completion_response:
            for bucket in data.get("data", []):
                for result in bucket.get("results", []):
                    input_tokens += result.get("input_tokens", 0)
                    output_tokens += result.get("output_tokens", 0)
                    total_requests += result.get("num_model_requests", 0)
    except Exception as e:
        logger.warning(f"Error aggregating usage: {e}")

    total_tokens = input_tokens + output_tokens
    
    
    try:
        for data in percentage_completion_data:
            for bucket in data.get("data", []):
                for result in bucket.get("results", []):
                    previous_total_request += result.get("num_model_requests", 0)
    except Exception as e:
        logger.warning(f"Error aggregating usage: {e}")
        previous_total_request = 0
        
    # Simulate last month's spend for comparison
    spend_percentage_change = round(((total_spend - previous_total_spend) / previous_total_spend) * 100, 1) if previous_total_spend else 0
    total_spend_icon = "bi-graph-up-arrow" if spend_percentage_change >= 0 else "bi-graph-down-arrow"
    
    requests_percentage_change = round(((total_requests - previous_total_request) / previous_total_request) * 100, 1) if previous_total_request else 0
    total_request_icon = "bi-graph-up-arrow" if requests_percentage_change >= 0 else "bi-graph-down-arrow"
    
    # Prepare parts for response
    total_spend_data = {
        "current_month_spend": round(total_spend, 4),
        "percentage_change": spend_percentage_change,
        "total_spend_icon": total_spend_icon
    }
    
    total_request_data = {
        "total_requests": total_requests,
        "percentage_change": requests_percentage_change,
        "total_request_icon": total_request_icon
    }

    tokens_data = {
        "total_tokens": format_number_short(total_tokens),
        "tokens_description": f"{format_number_short(input_tokens)} prompt / {format_number_short(output_tokens)} completion"
    }

    # Final response
    myresponse = {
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
                        "value": total_spend_data['current_month_spend'],
                        "currency": "$",
                        "title": "Total Spend",
                        # "icon": "bi-currency-dollar",
                        # "subicon": total_spend_data['total_spend_icon'],
                        "description": f"{'+' if total_spend_data['percentage_change'] > 0 else ''}{total_spend_data['percentage_change']}%"
                    },
                    "totalTokens": {
                        "value": tokens_data['total_tokens'],
                        "title": "Total Tokens",
                        # "icon": "bi-activity",
                        "description": tokens_data['tokens_description']
                    },
                    "totalRequests": {
                        "value": total_request_data["total_requests"],
                        "title": "Total LLM Requests",
                        "subtitle": "All Responses",
                        # "icon": "bi-cpu",
                        # "subicon": total_request_data["total_request_icon"],
                        "description": f"{'+' if total_request_data['percentage_change'] > 0 else ''}{total_request_data['percentage_change']}%"
                    },
                    "avgCostPerRequest": {
                        "value": round(total_spend / total_requests, 2) if total_requests else 0,
                        "currency": "$",
                        "title": "Avg Cost/Request",
                        # "icon": "bi-currency-dollar",
                        # "description": "Across all agents"
                    },
                    "monitoredAgents": {
                        # "value": round(total_spend / total_requests, 4) if total_requests else 0,
                        # "currency": "$",
                        "title": "Monitored Agents",
                        "value": [
                            { "title": "Super Agents", "value": 4 },
                            { "title": "Agents", "value": 24 }
                        ]
                        # "icon": "bi-currency-dollar",
                        # "description": "Across all agents"
                    }
                }
            ],
            "tokenBreakdown": {
                "data": [
                    {"type": "Prompt Tokens", "count": input_tokens},
                    {"type": "Completion Tokens", "count": output_tokens}
                ],
                "title": "Token Breakdown",
                "subtitle": "Prompt vs completion tokens",
            },
            "agentSpendBreakdown": {
                "data": [
                    {"name": "Super agents", "value": 5000},
                    {"name": "Sub agents", "value": 3000}
                ],
                "title": "Agent Spend Breakdown",
                "subtitle": "Super-agent vs sub-agents",
            },
            "apiModelUsage": {
                "data": [
                    {"model": "GPT-4 Turbo", "cost": 5000, "requests": 15420},
                    {"model": "GPT-4", "cost": 1240, "requests": 15420},
                    {"model": "GPT-3.5 Turbo", "cost": 320, "requests": 9800},
                    {"model": "GPT-4o", "cost": 2150, "requests": 11750}
                ],
                "title": "API/Model Usage",
                "subtitle": "Usage by model type",
            }
        }
    }

    return myresponse


def format_request_trend_response(request_trend_response):
    try:
        if isinstance(request_trend_response, str):
            request_trend_response = json.loads(request_trend_response)

    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as e:
        logger.warning(f"Error extracting token/request data: {e}")
        
    weekday_map = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    
    today = datetime.utcnow().date()
    last_7_days = [(today - timedelta(days=i)) for i in reversed(range(7))]

    date_to_weekday = {d.isoformat(): weekday_map[d.weekday()] for d in last_7_days}
    
    ordered_days = [date_to_weekday[d.isoformat()] for d in last_7_days]
    request_counts = defaultdict(int)
    
    try:
        for bucket in request_trend_response['data']:
            start_time_iso = bucket['start_time_iso']
            weekday = weekday_map[datetime.fromisoformat(start_time_iso).weekday()]

            results = bucket.get('results', [])
            if results:
                requests = results[0].get('num_model_requests', 0) if results else 0
            else:
                requests = 0

            request_counts[weekday] += requests
    except Exception as e:
        logger.warning(f"Error processing in request trend while format the response : {e}")
    
    request_trend_data = []
    for day in ordered_days:
        request_trend_data.append({
            "day": day,
            "requests": request_counts.get(day, 0)
        })
        
    request_trend_response = {
        "status": "success",
        "statuscode": 200,
        "message": "Data found",
        "requestedby": "47637b72-5325-413a-ab12-df557df9f637",
        "requestedon": datetime.utcnow().isoformat() + "Z",
        "traceid": "47637b72-5325-413a-ab12-df557df9f637",
        "appversion": "v1.0",
        "data":{
            "requestTrend":{
                "data": request_trend_data,
                "title": "Request Trend",
                "subtitle": "Daily API requests" 
            }
        }
    }
    
    return request_trend_response

def format_spend_trend_response(spend_trend_response):
    """
    Format spend trend response with dynamic granularity (hourly, daily, or weekly).
    
    Args:
        spend_trend_response: Response from OpenAI with granularity metadata
    
    Returns:
        Formatted response with appropriate time granularity
    """
    try:
        if isinstance(spend_trend_response, str):
            spend_trend_response = json.loads(spend_trend_response)
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as e:
        logger.warning(f"Error parsing spend trend data: {e}")
        spend_trend_response = {"costs": {"data": []}, "granularity": "daily"}
    
    costs_data = spend_trend_response.get("costs", {})
    granularity = spend_trend_response.get("granularity", "daily")
    
    trend_data = []
    
    if granularity == "hourly":
        # Hourly breakdown for 24 hours
        hourly_spend = defaultdict(float)
        
        for bucket in costs_data.get("data", []):
            ts = datetime.fromtimestamp(bucket["start_time"], tz=timezone.utc)
            hour_key = ts.strftime("%Y-%m-%d %H:00")
            hour_label = ts.strftime("%H:00")
            
            for result in bucket.get("results", []):
                amount = result.get("amount", {}).get("value", 0)
                hourly_spend[hour_label] += amount
        
        # Sort by hour
        for hour in sorted(hourly_spend.keys()):
            trend_data.append({
                "time": hour,
                "amount": round(hourly_spend[hour], 4)
            })
        
        subtitle = "Hourly spending (last 24 hours)"
        
    elif granularity == "daily":
        # Daily breakdown for 1-30 days
        daily_spend = defaultdict(float)
        
        # Get start and end dates from the response
        start_ts = spend_trend_response.get("start_date")
        end_ts = spend_trend_response.get("end_date")
        
        for bucket in costs_data.get("data", []):
            ts = datetime.fromtimestamp(bucket["start_time"], tz=timezone.utc)
            date_key = ts.strftime("%Y-%m-%d")
            
            for result in bucket.get("results", []):
                amount = result.get("amount", {}).get("value", 0)
                daily_spend[date_key] += amount
        
        # Fill in missing dates with zero values if we have start and end dates
        if start_ts and end_ts:
            start_date = datetime.fromtimestamp(start_ts, tz=timezone.utc).date()
            end_date = datetime.fromtimestamp(end_ts, tz=timezone.utc).date()
            
            current_date = start_date
            while current_date <= end_date:
                date_key = current_date.strftime("%Y-%m-%d")
                if date_key not in daily_spend:
                    daily_spend[date_key] = 0.0
                current_date += timedelta(days=1)
        
        # Sort by date and format for display
        for date_key in sorted(daily_spend.keys()):
            # Convert YYYY-MM-DD to "Oct 01" format
            date_obj = datetime.strptime(date_key, "%Y-%m-%d")
            formatted_date = date_obj.strftime("%b %d")
            
            trend_data.append({
                "date": formatted_date,
                "amount": round(daily_spend[date_key], 4)
            })
        
        subtitle = "Daily spending over time"
        
    else:  # weekly
        # Weekly breakdown for 31-180 days
        weekly_spend = defaultdict(float)
        
        # Get start and end dates from the response
        start_ts = spend_trend_response.get("start_date")
        end_ts = spend_trend_response.get("end_date")
        
        if start_ts and end_ts:
            start_date = datetime.fromtimestamp(start_ts, tz=timezone.utc)
            end_date = datetime.fromtimestamp(end_ts, tz=timezone.utc)
        else:
            # Fallback to determining from data
            start_date = None
            end_date = None
        
        for bucket in costs_data.get("data", []):
            ts = datetime.fromtimestamp(bucket["start_time"], tz=timezone.utc)
            # Get ISO week number
            year, week, _ = ts.isocalendar()
            week_key = f"{year}-W{week:02d}"
            
            # Get the start date of the week for labeling
            week_start = datetime.fromisocalendar(year, week, 1)
            week_label = week_start.strftime("%b %d")
            
            for result in bucket.get("results", []):
                amount = result.get("amount", {}).get("value", 0)
                weekly_spend[week_key] = {
                    "label": week_label,
                    "amount": weekly_spend[week_key].get("amount", 0) + amount if week_key in weekly_spend else amount
                }
        
        # Fill in missing weeks with zero values if we have start and end dates
        if start_date and end_date:
            # Find the Monday of the week containing start_date
            current_date = start_date - timedelta(days=start_date.weekday())
            
            while current_date <= end_date:
                year, week, _ = current_date.isocalendar()
                week_key = f"{year}-W{week:02d}"
                
                if week_key not in weekly_spend:
                    week_label = current_date.strftime("%b %d")
                    weekly_spend[week_key] = {
                        "label": week_label,
                        "amount": 0.0
                    }
                
                # Move to next week
                current_date += timedelta(weeks=1)
        
        # Sort by week key and format
        for week_key in sorted(weekly_spend.keys()):
            trend_data.append({
                "week": weekly_spend[week_key]["label"],
                "amount": round(weekly_spend[week_key]["amount"], 4)
            })
        
        subtitle = "Weekly spending over time"
    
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
                "subtitle": subtitle,
                "granularity": granularity
            }
        }
    }
    
    return response

def format_openai_models_response(models_data):
    """
    Format OpenAI models response for finops filters.
    
    Args:
        models_data: Models data from OpenAI API
    
    Returns:
        Formatted response dict with models for filter dropdown
    """
    try:
        if isinstance(models_data, str):
            models_data = json.loads(models_data)
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as e:
        logger.warning(f"Error parsing OpenAI models data: {e}")
        models_data = {"data": []}
    
    # Extract and format model data
    models_list = []
    models_list.append({
        "value": "all_models",
        "label": "All Models"
    })
    
    for model in models_data.get("data", []):
        model_id = model.get("id", "")
        # Filter to include only relevant models (GPT models primarily)
        if model_id and any(prefix in model_id.lower() for prefix in ["gpt", "o1", "text-embedding", "whisper", "tts", "dall-e"]):
            models_list.append({
                "value": model_id,
                "label": model_id
            })
    
    # Sort models alphabetically by label (except "All Models" which stays first)
    models_list = [models_list[0]] + sorted(models_list[1:], key=lambda x: x["label"])
    
    response = {
        "status": "success",
        "statuscode": 200,
        "message": "Data found",
        "requestedby": "47637b72-5325-413a-ab12-df557df9f637",
        "requestedon": datetime.utcnow().isoformat() + "Z",
        "traceid": "47637b72-5325-413a-ab12-df557df9f637",
        "appversion": "v1.0",
        "dashboarddata": {
            "filters": {
                "models": {
                    "title": "Models",
                    "data": models_list
                },
                "agents": {
                    "title": "Agents",
                    "data": [
                        {
                            "value": "all_agents",
                            "label": "All Agents"
                        },
                        {
                            "value": "gsk_recruitment_super_agent",
                            "label": "GSK Recruitment Super Agent"
                        },
                        {
                            "value": "jd_optimizer_agent",
                            "label": "JD Optimizer Agent"
                        },
                        {
                            "value": "ats_publisher_agent",
                            "label": "ATS Publisher Agent"
                        },
                        {
                            "value": "sourcing_agent",
                            "label": "Sourcing Agent"
                        },
                        {
                            "value": "screening_agent",
                            "label": "Screening Agent"
                        }
                    ]
                }
            }
        }
    }
    
    return response

def format_spend_categories_response(spend_categories_data):
    """
    Format spend categories response showing model-wise cost and requests.
    
    Args:
        spend_categories_data: Combined completions and costs data from OpenAI
    
    Returns:
        Formatted response dict with model-wise breakdown
    """
    try:
        if isinstance(spend_categories_data, str):
            spend_categories_data = json.loads(spend_categories_data)
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as e:
        logger.warning(f"Error parsing spend categories data: {e}")
        spend_categories_data = {"completions": [], "costs": {}}
    
    # Dictionary to aggregate model data
    model_stats = defaultdict(lambda: {
        "model": "",
        "cost": 0.0,
        "requests": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0
    })
    
    # Process completions data (requests and tokens)
    # Store base model names for matching with costs
    base_model_map = {}  # Maps base model name to full model name from completions
    
    completions_data = spend_categories_data.get("completions", [])
    try:
        for data in completions_data:
            for bucket in data.get("data", []):
                for result in bucket.get("results", []):
                    # Get model name directly from OpenAI response - use whatever they provide
                    model = result.get("model", "")
                    snapshot_id = result.get("snapshot_id", "")
                    
                    # Use model field first (most direct), then snapshot_id
                    if model:
                        model_name = model
                    elif snapshot_id:
                        # Extract model name from snapshot_id (format: "model:version")
                        model_name = snapshot_id.split(":")[0] if ":" in snapshot_id else snapshot_id
                    else:
                        # If both are empty, skip this entry
                        continue
                    
                    model_stats[model_name]["model"] = model_name
                    model_stats[model_name]["requests"] += result.get("num_model_requests", 0)
                    model_stats[model_name]["input_tokens"] += result.get("input_tokens", 0)
                    model_stats[model_name]["output_tokens"] += result.get("output_tokens", 0)
                    
                    # Store base model name for matching (remove date/version suffixes)
                    base_name = model_name.split("-202")[0] if "-202" in model_name else model_name
                    base_model_map[base_name] = model_name
                    
    except Exception as e:
        logger.warning(f"Error processing completions data for spend categories: {e}")
    
    # Process costs data
    costs_data = spend_categories_data.get("costs", {})
    try:
        for bucket in costs_data.get("data", []):
            for result in bucket.get("results", []):
                line_item = result.get("line_item", "")
                amount = result.get("amount", {}).get("value", 0)
                
                if line_item:
                    # Try to match cost line_item with completions model
                    # Line items are like "gpt-4.1-2025-04-14, input" 
                    # Completions might have "gpt-4.1-2025-04-14"
                    
                    matched_model = None
                    
                    # First, check if line_item exactly matches a completions model
                    if line_item in model_stats:
                        matched_model = line_item
                    else:
                        # Extract base model from line_item (before comma)
                        base_line_item = line_item.split(",")[0].strip()
                        
                        # Check if this base matches any completion model
                        if base_line_item in model_stats:
                            matched_model = base_line_item
                        else:
                            # Try matching with base_model_map
                            for base_name, full_name in base_model_map.items():
                                if base_name in base_line_item or base_line_item in base_name:
                                    matched_model = full_name
                                    break
                    
                    if matched_model:
                        # Add cost to the matched model from completions
                        model_stats[matched_model]["cost"] += amount
                    else:
                        # No match found - create new entry with line_item as-is
                        model_stats[line_item]["model"] = line_item
                        model_stats[line_item]["cost"] += amount
                    
    except Exception as e:
        logger.warning(f"Error processing costs data for spend categories: {e}")
    
    # Calculate total tokens for each model
    for model_name in model_stats:
        model_stats[model_name]["total_tokens"] = (
            model_stats[model_name]["input_tokens"] + 
            model_stats[model_name]["output_tokens"]
        )
    
    # Convert to list and sort by cost (descending)
    models_list = sorted(
        model_stats.values(),
        key=lambda x: x["cost"],
        reverse=True
    )
    
    # Format the data for display
    formatted_models = []
    for model in models_list:
        if model["model"]:  # Only include models with names
            formatted_models.append({
                "model": model["model"],
                "spend": round(model["cost"], 4),
                "requests": model["requests"],
                "successRate": "98.9%",
                
                # "input_tokens": model["input_tokens"],
                # "output_tokens": model["output_tokens"],
                # "total_tokens": model["total_tokens"],
                # "avg_cost_per_request": round(model["cost"] / model["requests"], 6) if model["requests"] > 0 else 0
            })
    
    # Calculate totals
    # total_cost = sum(m["spend"] for m in formatted_models)
    # total_requests = sum(m["requests"] for m in formatted_models)
    # total_tokens = sum(m["total_tokens"] for m in formatted_models)
    
    response = {
        "status": "success",
        "statuscode": 200,
        "message": "Data found",
        "requestedby": "47637b72-5325-413a-ab12-df557df9f637",
        "requestedon": datetime.utcnow().isoformat() + "Z",
        "traceid": "47637b72-5325-413a-ab12-df557df9f637",
        "appversion": "v1.0",
        "data": {
            "spendCategories": {
                "title": "Spend Categories",
                "subtitle": "Model usage breakdown",
                # "summary": {
                #     "total_cost": round(total_cost, 4),
                #     "total_requests": total_requests,
                #     "total_tokens": total_tokens,
                #     "models_count": len(formatted_models)
                # },
                "data": formatted_models
            }
        }
    }
    
    return response

def format_agent_analytics(agent_analytics_data):
    """
    Format agent analytics response combining data from embeddings, moderations,
    web searches, and file searches endpoints.
    
    Args:
        agent_analytics_data: Combined data from four OpenAI endpoints
    
    Returns:
        Formatted response dict with API capabilities breakdown
    """
    
    
    try:
        if isinstance(agent_analytics_data, str):
            agent_analytics_data = json.loads(agent_analytics_data)
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as e:
        logger.warning(f"Error parsing agent analytics data: {e}")
        agent_analytics_data = {
            "file_searches": {"data": []},
            "web_searches": {"data": []},
            "embeddings": {"data": []},
            "moderations": {"data": []},
            "audio_transcriptions": {"data": []},
            "audio_speeches": {"data": []},
            "code_interpreter_sessions": {"data": []},
            "vector_stores": {"data": []},
            "images": {"data": []}
        }
    
    start_date = agent_analytics_data.get("start_date")
    end_date = agent_analytics_data.get("end_date")
    granularity = agent_analytics_data.get("granularity", "daily")
    
    # Format date range
    start_datetime = datetime.fromtimestamp(start_date) if start_date else datetime.now() - timedelta(days=15)
    end_datetime = datetime.fromtimestamp(end_date) if end_date else datetime.now()
    
    start_formatted = start_datetime.strftime("%b %d")
    end_formatted = end_datetime.strftime("%b %d")
    days_count = (end_datetime - start_datetime).days + 1
    
    # Helper function to process each capability
    def process_capability(data, capability_type, cardType, title):
        daily_data = defaultdict(lambda: {
            "date": "",
            "requests": 0,
            "input_tokens": 0,
            "seconds": 0,
            "searches": 0
        })
        
        total_requests = 0
        total_input_tokens = 0
        total_seconds = 0
        total_searches = 0
        
        try:
            for bucket in data.get("data", []):
                start_time = bucket.get("start_time")
                if start_time:
                    date_obj = datetime.fromtimestamp(start_time)
                    date_key = date_obj.strftime("%Y-%m-%d")
                    
                    for result in bucket.get("results", []):
                        # Different endpoints have different fields
                        requests = result.get("num_model_requests", 0)
                        input_tokens = result.get("input_tokens", 0)
                        seconds = result.get("num_seconds", 0)
                        searches = result.get("num_searches", 0)
                        
                        daily_data[date_key]["date"] = date_key
                        daily_data[date_key]["requests"] += requests
                        daily_data[date_key]["input_tokens"] += input_tokens
                        daily_data[date_key]["seconds"] += seconds
                        daily_data[date_key]["searches"] += searches
                        
                        total_requests += requests
                        total_input_tokens += input_tokens
                        total_seconds += seconds
                        total_searches += searches
        except Exception as e:
            logger.warning(f"Error processing {capability_type} data: {e}")
        
        # Fill in missing dates with zero values
        current_date = start_datetime.date()
        end_date_obj = end_datetime.date()
        
        while current_date <= end_date_obj:
            date_key = current_date.strftime("%Y-%m-%d")
            if date_key not in daily_data:
                daily_data[date_key] = {
                    "date": date_key,
                    "requests": 0,
                    "input_tokens": 0,
                    "seconds": 0,
                    "searches": 0
                }
            current_date += timedelta(days=1)
        
        # Convert to sorted list and format dates
        series_data = []
        for date_key in sorted(daily_data.keys()):
            item = daily_data[date_key]
            
            # Format date as "Oct 01" instead of "2025-10-01"
            if item["date"]:
                date_obj = datetime.strptime(item["date"], "%Y-%m-%d")
                formatted_date = date_obj.strftime("%b %d")
            else:
                formatted_date = ""
            
            entry = {
                "date": formatted_date
            }
            
            # Add appropriate fields based on capability type
            if capability_type in ["embeddings", "images", "vector_stores"]:
                entry["requests"] = item["requests"]
                entry["input_tokens"] = item["input_tokens"]
            elif capability_type in ["moderations", "audio", "audio_speeches", "code_interpreter_sessions", "audio_transcriptions"]:
                entry["requests"] = item["requests"]
                entry["seconds"] = item.get("seconds", 0)
            elif capability_type in ["web_searches", "file_searches"]:
                entry["requests"] = item["requests"]
                entry["searches"] = item.get("searches", 0)
            
            series_data.append(entry)
        
        # Handle weekly aggregation if granularity is weekly
        if granularity == "weekly":
            weekly_data = {}
            
            for item in series_data:
                if item.get("date"):
                    # Parse the formatted date back to get week info
                    # We need to find the original date_key from daily_data
                    for date_key in daily_data.keys():
                        date_obj = datetime.strptime(date_key, "%Y-%m-%d")
                        formatted = date_obj.strftime("%b %d")
                        if formatted == item["date"]:
                            year, week, _ = date_obj.isocalendar()
                            week_key = f"{year}-W{week:02d}"
                            week_start = datetime.fromisocalendar(year, week, 1)
                            week_label = week_start.strftime("%b %d")
                            
                            if week_key not in weekly_data:
                                weekly_data[week_key] = {
                                    "week": week_label,
                                    "requests": 0,
                                    "input_tokens": 0,
                                    "seconds": 0,
                                    "searches": 0
                                }
                            
                            weekly_data[week_key]["requests"] += item.get("requests", 0)
                            weekly_data[week_key]["input_tokens"] += item.get("input_tokens", 0)
                            weekly_data[week_key]["seconds"] += item.get("seconds", 0)
                            weekly_data[week_key]["searches"] += item.get("searches", 0)
                            break
            
            # Convert to sorted list and format based on capability type
            series_data = []
            for week_key in sorted(weekly_data.keys()):
                week_item = weekly_data[week_key]
                entry = {"date": week_item["week"]}
                
                if capability_type in ["embeddings", "images", "vector_stores"]:
                    entry["requests"] = week_item["requests"]
                    entry["input_tokens"] = week_item["input_tokens"]
                elif capability_type in ["moderations", "audio", "audio_speeches", "code_interpreter_sessions", "audio_transcriptions"]:
                    entry["requests"] = week_item["requests"]
                    entry["seconds"] = week_item["seconds"]
                elif capability_type in ["web_searches", "file_searches"]:
                    entry["requests"] = week_item["requests"]
                    entry["searches"] = week_item["searches"]
                
                series_data.append(entry)
            
            subtitle = f"Weekly data from {start_formatted} to {end_formatted}"
        else:
            subtitle = f"Daily data from {start_formatted} to {end_formatted}"
        
        # Build capability object
        capability_obj = {
            "type": cardType,
            "title": title,
            "subtitle": subtitle,
            "dateRange": {
                "startdate": start_formatted,
                "enddate": end_formatted,
                "days": days_count
            },
            "totalRequests": total_requests,
            "granularity": granularity,
            "series": series_data
        }
        
        # Add appropriate total fields
        if capability_type in ["embeddings", "images", "vector_stores"]:
            capability_obj["totalInputTokens"] = total_input_tokens
        elif capability_type in ["moderations", "audio", "audio_speeches", "code_interpreter_sessions", "audio_transcriptions"]:
            capability_obj["totalSeconds"] = total_seconds
        elif capability_type in ["web_searches", "file_searches"]:
            capability_obj["totalSearches"] = total_searches
        
        return capability_obj
    
    # Process each capability
    embeddings_data = process_capability(
        agent_analytics_data.get("embeddings", {}),
        "embeddings",
        "Embeddings",
        "Embeddings"
    )
    
    moderations_data = process_capability(
        agent_analytics_data.get("moderations", {}),
        "moderations",
        "Moderations",
        "Moderations"
    )
    
    web_searches_data = process_capability(
        agent_analytics_data.get("web_searches", {}),
        "web_searches",
        "webSearches",
        "Web Searches"
    )
    
    file_searches_data = process_capability(
        agent_analytics_data.get("file_searches", {}),
        "file_searches",
        "fileSearches",
        "File Searches"
    )
    
    audio_speeches_data = process_capability(
        agent_analytics_data.get("audio_speeches", {}),
        "audio_speeches",
        "Audio Speeches",
        "Audio Speeches"
    )
    
    code_interpreter_data = process_capability(
        agent_analytics_data.get("code_interpreter_sessions", {}),
        "code_interpreter_sessions",
        "Code Interpreter Sessions",
        "Code Interpreter Sessions"
    )
    
    audio_transcriptions_data = process_capability(
        agent_analytics_data.get("audio_transcriptions", {}),
        "audio_transcriptions",
        "Audio Transcriptions",
        "Audio Transcriptions"
    )
    
    vector_stores_data = process_capability(
        agent_analytics_data.get("vector_stores", {}),
        "vector_stores",
        "Vector Stores",
        "Vector Stores"
    )
    
    images_data = process_capability(
        agent_analytics_data.get("images", {}),
        "images",
        "Images",
        "Images"
    )
    
    # Build final response
    response = {
        "status": "success",
        "statuscode": 200,
        "message": "data found",
        "requestedby": "47637b72-5325-413a-ab12-df557df9f637",
        "requestedon": datetime.utcnow().isoformat() + "Z",
        "traceid": "47637b72-5325-413a-ab12-df557df9f637",
        "appversion": "v1.0",
        "data": {
            "Apicapability": [
                file_searches_data,
                web_searches_data,
                embeddings_data,
                moderations_data,
                audio_transcriptions_data,
                audio_speeches_data,
                code_interpreter_data,
                vector_stores_data,
                images_data
            ]
        }
    }
    
    return response

def format_agent_artifacts(agent_artifacts_data):
    pass

def format_chat_completion(chat_completion_data):
    """
    Format chat completion response with date-wise or week-wise token breakdown.
    Returns daily breakdown for ≤30 days, weekly for >30 days.
    
    Args:
        chat_completion_data: Completions data from OpenAI with granularity info
    
    Returns:
        Formatted response dict with daily or weekly token usage
    """
    try:
        if isinstance(chat_completion_data, str):
            chat_completion_data = json.loads(chat_completion_data)
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as e:
        logger.warning(f"Error parsing chat completion data: {e}")
        chat_completion_data = {"completions": [], "granularity": "daily"}
    
    completions_data = chat_completion_data.get("completions", [])
    start_date = chat_completion_data.get("start_date")
    end_date = chat_completion_data.get("end_date")
    granularity = chat_completion_data.get("granularity", "daily")
    
    # Dictionary to store daily aggregated data
    daily_data = defaultdict(lambda: {
        "date": "",
        "input_tokens": 0,
        "uncached_input_tokens": 0,
        "cached_input_tokens": 0,
        "audio_input_tokens": 0,
        "output_tokens": 0,
        "audio_output_tokens": 0,
        "total_tokens": 0,
        "requests": 0,
        "audio_requests": 0
    })
    
    # Process completions data and aggregate by date
    try:
        for data in completions_data:
            for bucket in data.get("data", []):
                # Get the date from start_time or aggregation timestamp
                start_time = bucket.get("start_time")
                if start_time:
                    date_obj = datetime.fromtimestamp(start_time)
                    date_key = date_obj.strftime("%Y-%m-%d")
                    
                    # Aggregate all results for this date
                    for result in bucket.get("results", []):
                        daily_data[date_key]["date"] = date_key
                        
                        # Get all token fields from OpenAI response
                        input_tokens = result.get("input_tokens", 0)
                        cached_tokens = result.get("input_cached_tokens", 0)
                        audio_input = result.get("input_audio_tokens", 0)
                        output_tokens = result.get("output_tokens", 0)
                        audio_output = result.get("output_audio_tokens", 0)
                        requests = result.get("num_model_requests", 0)
                        
                        # Calculate uncached tokens (input tokens minus cached)
                        uncached_tokens = input_tokens - cached_tokens if input_tokens >= cached_tokens else input_tokens
                        
                        # Aggregate all token types
                        daily_data[date_key]["input_tokens"] += input_tokens
                        daily_data[date_key]["uncached_input_tokens"] += uncached_tokens
                        daily_data[date_key]["cached_input_tokens"] += cached_tokens
                        daily_data[date_key]["audio_input_tokens"] += audio_input
                        daily_data[date_key]["output_tokens"] += output_tokens
                        daily_data[date_key]["audio_output_tokens"] += audio_output
                        daily_data[date_key]["requests"] += requests
                        
                        # Count audio requests (if there are audio tokens)
                        if audio_input > 0 or audio_output > 0:
                            daily_data[date_key]["audio_requests"] += requests
                        
    except Exception as e:
        logger.warning(f"Error processing chat completion data: {e}")
    
    # Calculate total tokens for each day
    for date_key in daily_data:
        daily_data[date_key]["total_tokens"] = (
            daily_data[date_key]["input_tokens"] + 
            daily_data[date_key]["output_tokens"]
        )
    
    # Fill in missing dates with zero values
    if start_date and end_date:
        start_datetime = datetime.fromtimestamp(start_date, tz=timezone.utc).date()
        end_datetime = datetime.fromtimestamp(end_date, tz=timezone.utc).date()
        
        current_date = start_datetime
        while current_date <= end_datetime:
            date_key = current_date.strftime("%Y-%m-%d")
            if date_key not in daily_data:
                daily_data[date_key] = {
                    "date": date_key,
                    "input_tokens": 0,
                    "uncached_input_tokens": 0,
                    "cached_input_tokens": 0,
                    "audio_input_tokens": 0,
                    "output_tokens": 0,
                    "audio_output_tokens": 0,
                    "total_tokens": 0,
                    "requests": 0,
                    "audio_requests": 0
                }
            current_date += timedelta(days=1)
    
    # Convert to sorted list (oldest to newest)
    daily_list = sorted(daily_data.values(), key=lambda x: x["date"])
    
    # Calculate overall totals
    total_input_tokens = sum(d["input_tokens"] for d in daily_list)
    total_uncached_input_tokens = sum(d["uncached_input_tokens"] for d in daily_list)
    total_cached_input_tokens = sum(d["cached_input_tokens"] for d in daily_list)
    total_audio_input_tokens = sum(d["audio_input_tokens"] for d in daily_list)
    total_output_tokens = sum(d["output_tokens"] for d in daily_list)
    total_audio_output_tokens = sum(d["audio_output_tokens"] for d in daily_list)
    total_tokens = sum(d["total_tokens"] for d in daily_list)
    total_requests = sum(d["requests"] for d in daily_list)
    total_audio_requests = sum(d["audio_requests"] for d in daily_list)
    
    # Format the response based on granularity
    if granularity == "weekly":
        # Aggregate daily data into weekly buckets
        weekly_data = {}
        
        for day in daily_list:
            if day["date"]:
                date_obj = datetime.strptime(day["date"], "%Y-%m-%d")
                year, week, _ = date_obj.isocalendar()
                week_key = f"{year}-W{week:02d}"
                
                # Get the start date of the week for labeling
                week_start = datetime.fromisocalendar(year, week, 1)
                week_label = week_start.strftime("%b %d")
                
                if week_key not in weekly_data:
                    weekly_data[week_key] = {
                        "week": week_label,
                        "input_tokens": 0,
                        "uncached_input_tokens": 0,
                        "cached_input_tokens": 0,
                        "audio_input_tokens": 0,
                        "output_tokens": 0,
                        "audio_output_tokens": 0,
                        "total_tokens": 0,
                        "requests": 0,
                        "audio_requests": 0
                    }
                
                weekly_data[week_key]["input_tokens"] += day["input_tokens"]
                weekly_data[week_key]["uncached_input_tokens"] += day["uncached_input_tokens"]
                weekly_data[week_key]["cached_input_tokens"] += day["cached_input_tokens"]
                weekly_data[week_key]["audio_input_tokens"] += day["audio_input_tokens"]
                weekly_data[week_key]["output_tokens"] += day["output_tokens"]
                weekly_data[week_key]["audio_output_tokens"] += day["audio_output_tokens"]
                weekly_data[week_key]["total_tokens"] += day["total_tokens"]
                weekly_data[week_key]["requests"] += day["requests"]
                weekly_data[week_key]["audio_requests"] += day["audio_requests"]
        
        # Sort by week_key (YYYY-WXX format) for chronological order
        breakdown_list = [weekly_data[key] for key in sorted(weekly_data.keys())]
        breakdown_key = "weekly_breakdown"
        subtitle = f"Weekly token usage"
    else:
        # Daily granularity - format dates as "Oct 01"
        breakdown_list = []
        for day in daily_list:
            formatted_day = day.copy()
            if day["date"]:
                date_obj = datetime.strptime(day["date"], "%Y-%m-%d")
                formatted_day["date"] = date_obj.strftime("%b %d")
            breakdown_list.append(formatted_day)
        
        breakdown_key = "daily_breakdown"
        subtitle = f"Daily token usage"
    
    # Format date range for display
    if daily_list:
        # Format as "Oct 01" for consistency
        start_date_obj = datetime.strptime(daily_list[0]["date"], "%Y-%m-%d")
        end_date_obj = datetime.strptime(daily_list[-1]["date"], "%Y-%m-%d")
        start_formatted = start_date_obj.strftime("%b %d")
        end_formatted = end_date_obj.strftime("%b %d")
    else:
        start_formatted = datetime.fromtimestamp(start_date).strftime("%b %d") if start_date else ""
        end_formatted = datetime.fromtimestamp(end_date).strftime("%b %d") if end_date else ""
    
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
                "subtitle": f"{subtitle} from {start_formatted} to {end_formatted}",
                "granularity": granularity,
                "summary": {
                    "all_input_tokens": total_input_tokens,
                    "all_uncached_input_tokens": total_uncached_input_tokens,
                    "all_cached_input_tokens": total_cached_input_tokens,
                    "all_audio_input_tokens": total_audio_input_tokens,
                    "all_output_tokens": total_output_tokens,
                    "all_audio_output_tokens": total_audio_output_tokens,
                    "all_tokens": total_tokens,
                    "all_requests": total_requests,
                    "all_audio_requests": total_audio_requests,
                    "days_count": len(daily_list)
                },
                breakdown_key: breakdown_list
            }
        }
    }
    
    return response