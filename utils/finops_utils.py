from plugins.langwatch_plugin import fetch_langwatch_api_model_usage, fetch_langwatch_chat_completions, fetch_langwatch_overview_metrics, fetch_langwatch_previous_month_metrics, fetch_langwatch_request_trend, fetch_langwatch_spend_trend
from plugins.openai_plugin import openai_service, request_trend_weekly_usage, spend_trend_usage
from services.langwatch_services import format_langwatch_api_model_usage_response, format_langwatch_chat_completions_response, format_langwatch_overview_response, format_langwatch_request_trend_response, format_langwatch_spend_trend_response
from services.openai_services import format_openai_finops_response, format_request_trend_response, format_spend_trend_response


def handle_openai_overview(date_range, start_date, end_date):
    cost, completion, pct_cost, pct_completion = openai_service(date_range, start_date, end_date)
    return format_openai_finops_response(date_range, cost, completion, pct_cost, pct_completion)

def handle_langwatch_overview(date_range, start_date, end_date):
    current = fetch_langwatch_overview_metrics(start_date, end_date)
    previous = fetch_langwatch_previous_month_metrics(start_date, end_date)
    return format_langwatch_overview_response(date_range, current, previous)

HANDLER_REGISTRY = {
    "finops": {
        "openai": handle_openai_overview,
        "langwatch": handle_langwatch_overview,
    },
    "request-trend": {
        "openai": {
            "fetch": request_trend_weekly_usage,
            "format": format_request_trend_response
        },
        "langwatch": {
            "fetch": fetch_langwatch_request_trend,
            "format": format_langwatch_request_trend_response
        }
    },
    "spend-trend": {
        "openai": {
            "fetch": spend_trend_usage,
            "format": format_spend_trend_response
        },
        "langwatch": {
            "fetch": fetch_langwatch_spend_trend,
            "format": format_langwatch_spend_trend_response
        }
    },
    "apimodelusage": {
        "langwatch": {
            "fetch": fetch_langwatch_api_model_usage,
            "format": format_langwatch_api_model_usage_response
        }
    },
    "chat-completions": {
        "langwatch": {
            "fetch":  fetch_langwatch_chat_completions,
            "format": format_langwatch_chat_completions_response
        }
    }
    # Add more endpoints and sources here
}



filterPayload = {
  "status": "success",
  "statuscode": 200,
  "message": "Data found",
  "requestedby": "47637b72-5325-413a-ab12-df557df9f637",
  "requestedon": "2025-09-26T13:45:00Z",
  "traceid": "47637b72-5325-413a-ab12-df557df9f637",
  "appversion": "v1.0",
  "dashboarddata": {
    "filters": {
      "agents": {
        "title": "agents",
        "data": [
          {
            "value": "All Agents",
            "label": "All Agents"
          },
          {
            "value": "GSK Recruitment Super Agent",
            "label": "GSK Recruitment Super Agent"
          },
          {
            "value": "JD Optimizer Agent",
            "label": "JD Optimizer Agent"
          },
          {
            "value": "ATS Publisher Agent",
            "label": "ATS Publisher Agent"
          },
          {
            "value": "Sourcing Agent",
            "label": "Sourcing Agent"
          },
          {
            "value": "Screening Agent",
            "label": "Screening Agent"
          }
        ]
      }
    }
  }
}