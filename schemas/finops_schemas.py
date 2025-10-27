from pydantic import BaseModel
from typing import Optional, Union
from datetime import datetime
from uuid import UUID
from decimal import Decimal
from typing import List, Literal

class FinopsDashboardBase(BaseModel):
    user_id: UUID
    session_id: UUID
    api_name: str
    model_name: Optional[str] = None
    tokens_used: int = 0
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    cost_usd: Optional[Decimal] = None
    agent_name: Optional[str] = None
    cost_input: Optional[Decimal] = None
    cost_output: Optional[Decimal] = None
    status_code: Optional[int] = None
    response_time_ms: Optional[int] = None
    request_size_bytes: Optional[int] = None
    response_size_bytes: Optional[int] = None
    ip_address: Optional[str] = None
    region: Optional[str] = None

class FinopsDashboardCreate(FinopsDashboardBase):
    pass

class FinopsDashboardRead(FinopsDashboardBase):
    call_id: UUID
    created_at: Optional[datetime] = None

    class Config:
        orm_mode = True

class FinopsDashboardUpdate(BaseModel):
    user_id: Optional[UUID] = None
    session_id: Optional[UUID] = None
    api_name: Optional[str] = None
    model_name: Optional[str] = None
    tokens_used: Optional[int] = None
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    cost_usd: Optional[Decimal] = None
    agent_name: Optional[str] = None
    cost_input: Optional[Decimal] = None
    cost_output: Optional[Decimal] = None
    status_code: Optional[int] = None
    response_time_ms: Optional[int] = None
    request_size_bytes: Optional[int] = None
    response_size_bytes: Optional[int] = None
    ip_address: Optional[str] = None
    region: Optional[str] = None

class FinopsDashboardResponse(FinopsDashboardRead):
    pass

class FinopsDashboardStats(BaseModel):
    total_calls: int
    total_tokens: int
    total_cost_usd: Decimal
    avg_response_time_ms: float
    success_rate: float
    top_apis: list
    top_models: list
    cost_by_agent: list
    cost_by_region: list

class UserFilterRequest(BaseModel):
    # agents:str
    startDate:int
    endDate:int
    # dateRange:str


class RequestDayData(BaseModel):
    day: Literal["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    requests: int

class RequestTrend(BaseModel):
    data: List[RequestDayData]
    title: str
    subtitle: str

class RequestTrendDataWrapper(BaseModel):
    requestTrend: RequestTrend

class RequestTrendFullResponse(BaseModel):
    status: Literal["success", "error"]
    statuscode: int
    message: str
    requestedby: str
    requestedon: datetime
    traceid: str
    appversion: str
    data: RequestTrendDataWrapper
    
    
class LangWatchFilterRequest(BaseModel):
    startDate: int
    endDate: int
    agents: Optional[str] = None
    dateRange: Optional[str] = None


# LangWatch Schemas
class MetricCard(BaseModel):
    value: Union[float, int, str]
    currency: Optional[str] = None
    title: str
    description: str


class Card(BaseModel):
    totalSpend: MetricCard
    totalTokens: MetricCard
    totalRequests: MetricCard
    avgCost: MetricCard

class SpendCategory(BaseModel):
    name: str
    value: float | int
    color: str

class SpendCategories(BaseModel):
    data: List[SpendCategory]
    title: str
    subtitle: str
    
class DashboardData(BaseModel):
    cards: List[Card]
    spendCategories: SpendCategories
    
class LangWatchOverviewResponse(BaseModel):
    status: Literal["success", "error"]
    statuscode: int
    message: str
    requestedby: str
    requestedon: str
    traceid: str
    appversion: str
    dashboarddata: DashboardData


class SpendTrendDataPoint(BaseModel):
    month: str
    amount: float


class SpendTrendData(BaseModel):
    data: List[SpendTrendDataPoint]
    title: str
    subtitle: str


class SpendTrendDataWrapper(BaseModel):
    spendTrend: SpendTrendData


class LangWatchSpendTrendResponse(BaseModel):
    status: Literal["success", "error"]
    statuscode: int
    message: str
    requestedby: str
    requestedon: str
    traceid: str
    appversion: str
    data: SpendTrendDataWrapper


class RequestDayData(BaseModel):
    day: Literal["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    requests: int


class RequestTrend(BaseModel):
    data: List[RequestDayData]
    title: str
    subtitle: str


class RequestTrendDataWrapper(BaseModel):
    requestTrend: RequestTrend


class LangWatchRequestTrendResponse(BaseModel):
    status: Literal["success", "error"]
    statuscode: int
    message: str
    requestedby: str
    requestedon: str
    traceid: str
    appversion: str
    data: RequestTrendDataWrapper


class ApiModelUsageData(BaseModel):
    date: str
    
    class Config:
        extra = "allow" 


class ApiModelUsageDataWrapper(BaseModel):
    apiModelUsage: ApiModelUsageData


class ApiModelUsageResponse(BaseModel):
    status: Literal["success", "error"]
    statuscode: int
    message: str
    requestedby: str
    requestedon: str
    traceid: str
    appversion: str
    data: ApiModelUsageDataWrapper


# Chat Completions Schemas
class DailyCompletionData(BaseModel):
    date: str
    requests: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    cost: float


class CompletionSummary(BaseModel):
    total_requests: int
    total_input_tokens: int
    total_output_tokens: int
    total_tokens: int
    total_cost: float
    days_with_data: int


class DateRangeInfo(BaseModel):
    startdate: str
    enddate: str
    days: int


class ChatCompletionsData(BaseModel):
    title: str
    subtitle: str
    dateRange: DateRangeInfo
    totalRequests: int
    totalInputTokens: int
    series: List[DailyCompletionData]


class ChatCompletionsDataWrapper(BaseModel):
    chatCompletions: ChatCompletionsData


class ChatCompletionsResponse(BaseModel):
    status: Literal["success", "error"]
    statuscode: int
    message: str
    requestedby: str
    requestedon: str
    traceid: str
    appversion: str
    data: ChatCompletionsDataWrapper


