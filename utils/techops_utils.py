from pathlib import Path
import json

# Automatically detect the root of the project till  ai-product/
BASE_DIR = Path(__file__).resolve().parents[1]


# Example reusable paths
CONVERTED_CODE_DIR = BASE_DIR / "converted_code"
CLONED_CODE_DIR = BASE_DIR / "cloned_repos"
LOG_FILE_PATH = BASE_DIR / "agent_logs" / "agents_logs.log"
AGENT_CODE_DIR = BASE_DIR / "app" / "agents"
TOOLS_CONFIG_DIR = BASE_DIR / "tools_config.json"
LLM_CONFIG_DIR = BASE_DIR / "llm_config.json"
AGENT_METRICS_DATA_FILE_PATH = BASE_DIR /"agent_metrics.json"
TECHOPS_TRACES_MOCK_FILE_PATH = BASE_DIR / "api" / "features" / "dashboard" / "techops_traces_mock.json"

INPUT_DIR = BASE_DIR / "PhotonAI_agents" / "master_agent" / "input_folder"
OUTPUT_DIR = BASE_DIR / "PhotonAI_agents" / "master_agent" / "generated_output"
TEST_CASES_DIR = OUTPUT_DIR / "tests"
ENTERPRISE_AWARE_CHAT_TXT = BASE_DIR / "PhotonAI_agents" / "master_agent" / "chat.txt"

SID = None

REPLY_TO_CHAT = True
DONT_REPLY_TO_CHAT = False
SHOW_FLOW_CHART = True
DONT_SHOW_FLOW_CHART = False



payload = {
  "status": "success",
  "statuscode": 200,
  "message": "Data found",
  "requestedby": "47637b72-5325-413a-ab12-df557df9f637",
  "requestedon": "2025-09-26T13:45:00Z",
  "traceid": "47637b72-5325-413a-ab12-df557df9f637",
  "appversion": "v1.0",
  "dashboarddata": {
    "cards": [
      {
        "totalRequests": {
          "value": 55,
          "title": "Total Requests",
          "icon": "bi-activity",
          "description": "Last 24 hours"
        },
        "successRate": {
          "value": "100%",
          "title": "Success Rate",
          "icon": "bi-check2-circle",
          "description": "55 successful / 0 failed"
        },
        "avgLatency": {
          "value": "1.42s",
          "title": "Avg Latency",
          "icon": "bi-clock",
          "description": "End-to-end response time"
        },
        "totalConversations": {
          "value": [
            { "title": "Super Agents", "value": 4 },
            { "title": "Agents", "value": 24 }
          ],
          "title": "Total Conversations",
          "icon": "bi-chat-left"
        }
      }
    ]
  }
}

# ============================================
# Traces Details Payload (New)
# ============================================
# Load traces payload from JSON file

# Load the traces payload from JSON file
traces_payload = {
    "status": "success",
    "statuscode": 200,
    "message": "Traces data found",
    "requestedby": "47637b72-5325-413a-ab12-df557df9f637",
    "requestedon": "2025-10-16T13:45:00Z",
    "traceid": "47637b72-5325-413a-ab12-df557df9f637",
    "appversion": "v1.0",
    "data": {
        "headers": [
            {
                "key": "ID",
                "header": "ID"
            },
            {
                "key": "Timestamp",
                "header": "Timestamp"
            },
            {
                "key": "Input",
                "header": "Input"
            },
            {
                "key": "Output",
                "header": "Output"
            },
            {
                "key": "Labels",
                "header": "Labels"
            },
            {
                "key": "First Token",
                "header": "First Token"
            },
            {
                "key": "Completion Time",
                "header": "Completion Time"
            },
            {
                "key": "Completion Token",
                "header": "Completion Token"
            },
            {
                "key": "Prompt Tokens",
                "header": "Prompt Tokens"
            },
            {
                "key": "Total Cost",
                "header": "Total Cost"
            },
            {
                "key": "Meta Data",
                "header": "Meta Data"
            },
            {
                "key": "Agent Name",
                "header": "Agent Name"
            },
            {
                "key": "Service Name",
                "header": "Service Name"
            },
            {
                "key": "Topic",
                "header": "Topic"
            },
            {
                "key": "Subtopic",
                "header": "Subtopic"
            },
            {
                "key": "Events",
                "header": "Events"
            }
        ],
        "data": [
            {
                "Output": "{\"parts\":[{\"text\":\"Thank you for your response.\\n\\nWhat key skills are required for this role?\"}],\"role\":\"model\"}",
                "ID": "3a01052516972e77237b5253cb9f156d",
                "Topic": "",
                "Labels": "",
                "Timestamp": "10/23/2025, 08:25:37 PM",
                "Total Cost": "$0.02711",
                "Input": "{\"user_id\":\"user\",\"session_id\":\"d2f39f54-a205-4eae-bfac-5e77d391f1d7\",\"new_message\":{\"parts\":[{\"text\":\"cc for bofa\"}],\"role\":\"user\"},\"run_config\":{\"save_input_blobs_as_artifacts\":false,\"support_cfc\":f",
                "Prompt Tokens": "2588",
                "Events": "",
                "Meta Data": "{\"telemetry.sdk.language\": \"python\", \"telemetry.sdk.name\": \"opentelemetry\", \"telemetry.sdk.version\": \"1.37.0\", \"service.name\": \"super_flow_agent\", \"agent.name\": \"HR_super_agent\", \"file_searches\": \"21\", \"web_searches\": \"21\", \"embeddings\": \"15\", \"moderation\": \"2\", \"audio_transcriptions\": \"3\", \"audio_speeches\": \"1\", \"code_interpreter_sessions\": \"4\", \"images\": \"6\", \"vector_stores\": \"7\", \"user_id\": \"user\", \"thread_id\": \"d2f39f54-a205-4eae-bfac-5e77d391f1d7\"}",
                "Completion Token": "41",
                "Subtopic": "",
                "Completion Time": "1.05 seconds",
                "First Token": ""
            },
            {
                "Output": "[{\"message\":{\"role\":\"model\",\"contents\":[{\"message_content\":{\"text\":\"Hello aakash, I'll be your assistant today.\\n\\nLet's start with the job description. Could you describe the role and its primary obj",
                "ID": "aa0648f99731699061ca157fe7840579",
                "Topic": "",
                "Labels": "",
                "Timestamp": "10/23/2025, 08:25:02 PM",
                "Total Cost": "$0.02246",
                "Input": "{\"user_id\":\"user\",\"session_id\":\"d2f39f54-a205-4eae-bfac-5e77d391f1d7\",\"new_message\":{\"parts\":[{\"text\":\"user : aakash\"}],\"role\":\"user\"},\"run_config\":{\"save_input_blobs_as_artifacts\":false,\"support_cfc\"",
                "Prompt Tokens": "2048",
                "Events": "",
                "Meta Data": "{\"telemetry.sdk.language\": \"python\", \"telemetry.sdk.name\": \"opentelemetry\", \"telemetry.sdk.version\": \"1.37.0\", \"service.name\": \"super_flow_agent\", \"agent.name\": \"HR_super_agent\", \"file_searches\": \"21\", \"web_searches\": \"21\", \"embeddings\": \"15\", \"moderation\": \"2\", \"audio_transcriptions\": \"3\", \"audio_speeches\": \"1\", \"code_interpreter_sessions\": \"4\", \"images\": \"6\", \"vector_stores\": \"7\", \"user_id\": \"user\", \"thread_id\": \"d2f39f54-a205-4eae-bfac-5e77d391f1d7\"}",
                "Completion Token": "66",
                "Subtopic": "",
                "Completion Time": "3.05 seconds",
                "First Token": ""
            },
            {
                "Output": "[{\"message\":{\"role\":\"model\",\"contents\":[{\"message_content\":{\"text\":\"Thank you for sharing the use case as \\\"qe\\\".\\n\\nWhat key skills are required for this role?\",\"type\":\"text\"}}]}}]",
                "ID": "3a7d86370d7e931a4a5fb17aaa0fabb2",
                "Topic": "",
                "Labels": "",
                "Timestamp": "10/23/2025, 06:58:28 PM",
                "Total Cost": "$0.02711",
                "Input": "{\"user_id\":\"user\",\"session_id\":\"d0f1f414-9d6b-4a57-b9c9-b4a5e7e4844e\",\"new_message\":{\"parts\":[{\"text\":\"qe\"}],\"role\":\"user\"},\"run_config\":{\"save_input_blobs_as_artifacts\":false,\"support_cfc\":false,\"str",
                "Prompt Tokens": "2570",
                "Events": "",
                "Meta Data": "{\"telemetry.sdk.language\": \"python\", \"telemetry.sdk.name\": \"opentelemetry\", \"telemetry.sdk.version\": \"1.37.0\", \"service.name\": \"super_flow_agent\", \"file_searches\": \"21\", \"web_searches\": \"21\", \"embeddings\": \"15\", \"moderation\": \"2\", \"audio_transcriptions\": \"3\", \"audio_speeches\": \"1\", \"code_interpreter_sessions\": \"4\", \"images\": \"6\", \"vector_stores\": \"7\", \"agent.name\": \"cc_super_agent\", \"user_id\": \"user\", \"thread_id\": \"d0f1f414-9d6b-4a57-b9c9-b4a5e7e4844e\"}",
                "Completion Token": "47",
                "Subtopic": "",
                "Completion Time": "1.89 seconds",
                "First Token": ""
            },
            {
                "Output": "[{\"message\":{\"role\":\"model\",\"contents\":[{\"message_content\":{\"text\":\"Let's start with the job description. Could you describe the role and its primary objectives?\\nflow_data = [{\\\"parent\\\": \\\"super_age",
                "ID": "a15743b5b721ae3b470edef6f7913326",
                "Topic": "",
                "Labels": "",
                "Timestamp": "10/23/2025, 06:56:57 PM",
                "Total Cost": "$0.02210",
                "Input": "{\"user_id\":\"user\",\"session_id\":\"d0f1f414-9d6b-4a57-b9c9-b4a5e7e4844e\",\"new_message\":{\"parts\":[{\"text\":\"hello\"}],\"role\":\"user\"},\"run_config\":{\"save_input_blobs_as_artifacts\":false,\"support_cfc\":false,\"",
                "Prompt Tokens": "2048",
                "Events": "",
                "Meta Data": "{\"telemetry.sdk.language\": \"python\", \"telemetry.sdk.name\": \"opentelemetry\", \"telemetry.sdk.version\": \"1.37.0\", \"service.name\": \"super_flow_agent\", \"file_searches\": \"21\", \"web_searches\": \"21\", \"embeddings\": \"15\", \"moderation\": \"2\", \"audio_transcriptions\": \"3\", \"audio_speeches\": \"1\", \"code_interpreter_sessions\": \"4\", \"images\": \"6\", \"vector_stores\": \"7\", \"agent.name\": \"cc_super_agent\", \"user_id\": \"user\", \"thread_id\": \"d0f1f414-9d6b-4a57-b9c9-b4a5e7e4844e\"}",
                "Completion Token": "54",
                "Subtopic": "",
                "Completion Time": "3.05 seconds",
                "First Token": ""
            },
            {
                "Output": "{\"parts\":[{\"text\":\"Thank you for providing the job description: \\\"cc for bofa\\\".\\n\\nWhat key skills are required for this role?\"}],\"role\":\"model\"}",
                "ID": "5ddf5f8ec1766587f84bf906849a6618",
                "Topic": "",
                "Labels": "",
                "Timestamp": "10/23/2025, 06:55:36 PM",
                "Total Cost": "$0.02723",
                "Input": "{\"user_id\":\"user\",\"session_id\":\"c837cd7a-72b9-44cc-9460-0565983f76d9\",\"new_message\":{\"parts\":[{\"text\":\"cc for bofa\"}],\"role\":\"user\"},\"run_config\":{\"save_input_blobs_as_artifacts\":false,\"support_cfc\":f",
                "Prompt Tokens": "2573",
                "Events": "",
                "Meta Data": "{\"telemetry.sdk.language\": \"python\", \"telemetry.sdk.name\": \"opentelemetry\", \"telemetry.sdk.version\": \"1.37.0\", \"service.name\": \"super_flow_agent\", \"file_searches\": \"21\", \"web_searches\": \"21\", \"embeddings\": \"15\", \"moderation\": \"2\", \"audio_transcriptions\": \"3\", \"audio_speeches\": \"1\", \"code_interpreter_sessions\": \"4\", \"images\": \"6\", \"vector_stores\": \"7\", \"agent.name\": \"cc_super_agent\", \"user_id\": \"user\", \"thread_id\": \"c837cd7a-72b9-44cc-9460-0565983f76d9\"}",
                "Completion Token": "50",
                "Subtopic": "",
                "Completion Time": "1.35 seconds",
                "First Token": ""
            },
            {
                "Output": "{\"parts\":[{\"text\":\"Let's start with the job description. Could you describe the role and its primary objectives?\\nflow_data = [{\\\"parent\\\": \\\"super_agent\\\"}]\"}],\"role\":\"model\"}",
                "ID": "e1e31886563ef2ef3be5cf83c54e23bb",
                "Topic": "",
                "Labels": "",
                "Timestamp": "10/23/2025, 06:53:32 PM",
                "Total Cost": "$0.02210",
                "Input": "{\"user_id\":\"user\",\"session_id\":\"c837cd7a-72b9-44cc-9460-0565983f76d9\",\"new_message\":{\"parts\":[{\"text\":\"kk\"}],\"role\":\"user\"},\"run_config\":{\"save_input_blobs_as_artifacts\":false,\"support_cfc\":false,\"str",
                "Prompt Tokens": "2048",
                "Events": "",
                "Meta Data": "{\"telemetry.sdk.language\": \"python\", \"telemetry.sdk.name\": \"opentelemetry\", \"telemetry.sdk.version\": \"1.37.0\", \"service.name\": \"super_flow_agent\", \"file_searches\": \"21\", \"web_searches\": \"21\", \"embeddings\": \"15\", \"moderation\": \"2\", \"audio_transcriptions\": \"3\", \"audio_speeches\": \"1\", \"code_interpreter_sessions\": \"4\", \"images\": \"6\", \"vector_stores\": \"7\", \"agent.name\": \"cc_super_agent\", \"user_id\": \"user\", \"thread_id\": \"c837cd7a-72b9-44cc-9460-0565983f76d9\"}",
                "Completion Token": "54",
                "Subtopic": "",
                "Completion Time": "4.09 seconds",
                "First Token": ""
            },
            {
                "Output": "[{\"message\":{\"role\":\"model\",\"contents\":[{\"message_content\":{\"text\":\"Hello! Let's get started.\\n\\nLet's start with the job description. Could you describe the role and its primary objectives?\\nflow_dat",
                "ID": "6786e9f47c552b9bdfa6fbd54bc10cc5",
                "Topic": "",
                "Labels": "",
                "Timestamp": "10/23/2025, 06:26:43 PM",
                "Total Cost": "$0.02234",
                "Input": "{\"user_id\":\"user\",\"session_id\":\"a08b4adf-219f-4d62-9071-2e17fc884586\",\"new_message\":{\"parts\":[{\"text\":\"hello\"}],\"role\":\"user\"},\"run_config\":{\"save_input_blobs_as_artifacts\":false,\"support_cfc\":false,\"",
                "Prompt Tokens": "2048",
                "Events": "",
                "Meta Data": "{\"telemetry.sdk.language\": \"python\", \"telemetry.sdk.name\": \"opentelemetry\", \"telemetry.sdk.version\": \"1.37.0\", \"service.name\": \"super_flow_agent\", \"file_searches\": \"21\", \"web_searches\": \"21\", \"embeddings\": \"15\", \"moderation\": \"2\", \"audio_transcriptions\": \"3\", \"audio_speeches\": \"1\", \"code_interpreter_sessions\": \"4\", \"images\": \"6\", \"vector_stores\": \"7\", \"agent.name\": \"cc_super_agent\", \"user_id\": \"user\", \"thread_id\": \"a08b4adf-219f-4d62-9071-2e17fc884586\"}",
                "Completion Token": "62",
                "Subtopic": "",
                "Completion Time": "1.52 seconds",
                "First Token": ""
            },
            {
                "Output": "[{\"message\":{\"role\":\"model\",\"contents\":[{\"message_content\":{\"text\":\"Let's start with the job description. Could you describe the role and its primary objectives?\\nflow_data = [{\\\"parent\\\": \\\"super_age",
                "ID": "96fd1246aa77c80abe42f883032075fd",
                "Topic": "",
                "Labels": "",
                "Timestamp": "10/23/2025, 05:59:26 PM",
                "Total Cost": "$0.02210",
                "Input": "{\"user_id\":\"user\",\"session_id\":\"ecd26d81-0ca4-4f87-ad56-7d9a6afb53fe\",\"new_message\":{\"parts\":[{\"text\":\"hi\"}],\"role\":\"user\"},\"run_config\":{\"save_input_blobs_as_artifacts\":false,\"support_cfc\":false,\"str",
                "Prompt Tokens": "2048",
                "Events": "",
                "Meta Data": "{\"telemetry.sdk.language\": \"python\", \"telemetry.sdk.name\": \"opentelemetry\", \"telemetry.sdk.version\": \"1.37.0\", \"service.name\": \"super_flow_agent\", \"file_searches\": \"21\", \"web_searches\": \"21\", \"embeddings\": \"15\", \"moderation\": \"2\", \"audio_transcriptions\": \"3\", \"audio_speeches\": \"1\", \"code_interpreter_sessions\": \"4\", \"images\": \"6\", \"vector_stores\": \"7\", \"agent.name\": \"cc_super_agent\", \"user_id\": \"user\", \"thread_id\": \"ecd26d81-0ca4-4f87-ad56-7d9a6afb53fe\"}",
                "Completion Token": "54",
                "Subtopic": "",
                "Completion Time": "2.87 seconds",
                "First Token": ""
            }
        ],
        "pagination": {
            "offset": 0,
            "pageSize": 10,
            "totalTraces": 8
        }
    }
}

# ============================================
# Thread Details Payload (New)
# ============================================
thread_payload = {
  "status": "success",
  "statuscode": 200,
  "message": "Traces data found",
  "requestedby": "47637b72-5325-413a-ab12-df557df9f637",
  "requestedon": "2025-10-16T13:45:00Z",
  "traceid": "47637b72-5325-413a-ab12-df557df9f637",
  "appversion": "v1.0",
  "data": {
      "messageThreadDetails": {
          "data": {
            
          }
        },
      "messageTracesDetails": {
         "metadata": {

          },
          "data": {

          }
      },
    }
  }


get_payload = {
  "success": "true",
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
            "value": "cc_super_agent",
            "label": "CC Super Agent"
          },
          {
            "value": "HR_super_agent",
            "label": "HR Super Agent"
          }
        ]
      },
      "projects": {
        "title": "projects",
        "data": [
          {
            "value": "Project_1",
            "label": "Project 1"
          },
          {
            "value": "Project_2",
            "label": "Project 2"
          },
          {
            "value": "Project_3",
            "label": "Project 3"
          },
          {
            "value": "Project_4",
            "label": "Project 4"
          },
          {
            "value": "Project_5",
            "label": "Project 5"
          }
        ]
      },
      "teams": {
        "title": "teams",
        "data": [
          {
            "value": "Team_1",
            "label": "Team 1"
          },
          {
            "value": "Team_2",
            "label": "Team 2"
          },
          {
            "value": "Team_3",
            "label": "Team 3"
          },
          {
            "value": "Team_4",
            "label": "Team 4"
          },
          {
            "value": "Team_5",
            "label": "Team 5"
          }
        ]
      },
      "models": {
        "title": "models",
        "data": [
          {
            "value": "GPT-4",
            "label": "GPT-4"
          },
          {
            "value": "GPT-3.5",
            "label": "GPT-3.5"
          },
          {
            "value": "Claude",
            "label": "Claude"
          },
          {
            "value": "Gemini",
            "label": "Gemini"
          },
          {
            "value": "Llama",
            "label": "Llama"
          }
        ]
      }
    }
  }
}


