import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { FilterBar } from "@/components/filter-bar";
import { MetricCard } from "@/components/metric-card";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from "recharts";
import type { FinancialRecord, Trace } from "@shared/schema";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { DollarSign, Activity, TrendingUp, Users, PiggyBank, Clock } from "lucide-react";

interface Stats {
  totalSpend: number;
  totalRequests: number;
  totalTokens: number;
  avgCost: string | number;
  activeAgents: number;
  totalAgents: number;
  avgLatency: number;
  activeWorkflows: number;
  successRate: string;
  totalConversations: number;
  totalHoursSaved?: number;
  costSavings?: number;
  roi?: string;
}

export default function FinOpsPage() {
  const [searchQuery, setSearchQuery] = useState("");
  const [dateRangeFilter, setDateRangeFilter] = useState("30d");
  const [modelFilter, setModelFilter] = useState("all");
  const [activeTab, setActiveTab] = useState<string>("spend");

  const { data: allFinancialRecords = [] } = useQuery<FinancialRecord[]>({
    queryKey: ["/api/financial-records"],
  });

  const { data: allTraces = [] } = useQuery<Trace[]>({
    queryKey: ["/api/traces"],
  });

  const { data: stats } = useQuery<Stats>({
    queryKey: ["/api/stats"],
  });

  // Apply filters to financial records
  const financialRecords = allFinancialRecords.filter(record => {
    // Date range filter
    const recordDate = new Date(record.date);
    const now = new Date();
    const daysAgo = dateRangeFilter === "7d" ? 7 : dateRangeFilter === "30d" ? 30 : 90;
    const cutoffDate = new Date(now.getTime() - daysAgo * 24 * 60 * 60 * 1000);
    const matchesDateRange = recordDate >= cutoffDate;

    // Model filter
    const matchesModel = modelFilter === "all" || record.model === modelFilter;

    // Search filter
    const matchesSearch = searchQuery === "" ||
      (record.model && record.model.toLowerCase().includes(searchQuery.toLowerCase())) ||
      record.date.toLowerCase().includes(searchQuery.toLowerCase());

    return matchesDateRange && matchesModel && matchesSearch;
  });

  // Get unique models for filter
  const uniqueModels = Array.from(new Set(allTraces.map(t => t.model))).sort();

  // Calculate token usage by model from traces
  const tokenDataByModel = uniqueModels.map(model => {
    const modelTraces = allTraces.filter(t => t.model === model);
    return {
      model,
      uncached: modelTraces.reduce((sum, t) => sum + t.tokensInput, 0),
      cached: 0, // Not tracked separately
      audio: 0, // Not tracked separately
      output: modelTraces.reduce((sum, t) => sum + t.tokensOutput, 0),
    };
  }).filter(data => data.uncached > 0 || data.output > 0);

  const handleApplyFilters = () => {
    // Filters are already applied reactively
    console.log("Filters applied:", { dateRangeFilter, modelFilter, searchQuery });
  };

  const handleResetFilters = () => {
    setDateRangeFilter("30d");
    setModelFilter("all");
    setSearchQuery("");
  };

  // Determine which data to show in the line chart based on active tab
  const getChartDataKey = () => {
    switch (activeTab) {
      case "requests":
        return "requests";
      case "cost":
        return "cost";
      case "agents":
        return "agents";
      default:
        return "spend";
    }
  };

  const chartDataKey = getChartDataKey();

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">FinOps Dashboard</h1>
        <p className="text-sm text-muted-foreground">Financial operations and cost tracking</p>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
        <MetricCard
          title="Total Spend"
          value={`$${(stats?.totalSpend || 0).toFixed(2)}`}
          trend={{ value: 12.5, isPositive: true }}
          description="vs last month"
          icon={<DollarSign className="h-4 w-4" />}
        />
        <MetricCard
          title="Cost Savings"
          value={`$${(stats?.costSavings || 0).toLocaleString()}`}
          trend={{ value: Number(stats?.roi || 0), isPositive: true }}
          description={`${stats?.roi || 0}% ROI`}
          icon={<PiggyBank className="h-4 w-4 text-green-600" />}
        />
        <MetricCard
          title="Hours Saved"
          value={(stats?.totalHoursSaved || 0).toLocaleString()}
          trend={{ value: 15.3, isPositive: true }}
          description="by AI agents"
          icon={<Clock className="h-4 w-4 text-blue-600" />}
        />
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3 mt-4">
        <MetricCard
          title="Total Requests"
          value={(stats?.totalRequests || 0).toLocaleString()}
          trend={{ value: 8.2, isPositive: true }}
          description="vs last month"
          icon={<Activity className="h-4 w-4" />}
        />
        <MetricCard
          title="Avg Cost"
          value={`$${typeof stats?.avgCost === 'number' ? stats.avgCost.toFixed(4) : stats?.avgCost || '0.0000'}`}
          trend={{ value: 3.1, isPositive: false }}
          description="vs last month"
          icon={<TrendingUp className="h-4 w-4" />}
        />
        <MetricCard
          title="Active Agents"
          value={(stats?.activeAgents || 0).toString()}
          trend={{ value: 5.0, isPositive: true }}
          description="vs last month"
          icon={<Users className="h-4 w-4" />}
        />
      </div>

      <FilterBar
        searchPlaceholder="Search by agent, model, or date..."
        searchValue={searchQuery}
        onSearchChange={setSearchQuery}
        filters={[
          {
            label: "Date Range",
            value: dateRangeFilter,
            options: [
              { value: "7d", label: "Last 7 days" },
              { value: "30d", label: "Last 30 days" },
              { value: "90d", label: "Last 90 days" },
            ],
            onChange: setDateRangeFilter,
          },
          {
            label: "Model",
            value: modelFilter,
            options: [
              { value: "all", label: "All Models" },
              ...uniqueModels.map(model => ({ value: model, label: model })),
            ],
            onChange: setModelFilter,
          },
        ]}
        showApplyButton={false}
        onReset={handleResetFilters}
      />

      <Card>
        <CardHeader>
          <CardTitle className="text-lg font-semibold">
            {activeTab === "spend" && "Spend Tracking"}
            {activeTab === "requests" && "Request Volume"}
            {activeTab === "cost" && "Cost Per Request"}
            {activeTab === "agents" && "Agent Activity"}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={financialRecords}>
              <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
              <XAxis dataKey="date" className="text-xs" />
              <YAxis className="text-xs" />
              <Tooltip
                contentStyle={{
                  backgroundColor: "hsl(var(--popover))",
                  border: "1px solid hsl(var(--border))",
                  borderRadius: "var(--radius)",
                }}
              />
              <Legend />
              <Line
                type="monotone"
                dataKey={chartDataKey}
                stroke="hsl(var(--chart-1))"
                strokeWidth={2}
                name={
                  activeTab === "requests" ? "Requests" :
                  activeTab === "agents" ? "Active Agents" :
                  "Spend ($)"
                }
              />
            </LineChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg font-semibold">Token Usage by Model</CardTitle>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={350}>
            <BarChart data={tokenDataByModel}>
              <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
              <XAxis dataKey="model" className="text-xs" />
              <YAxis className="text-xs" />
              <Tooltip
                contentStyle={{
                  backgroundColor: "hsl(var(--popover))",
                  border: "1px solid hsl(var(--border))",
                  borderRadius: "var(--radius)",
                }}
              />
              <Legend />
              <Bar dataKey="uncached" fill="hsl(var(--chart-1))" name="Input Tokens" />
              <Bar dataKey="output" fill="hsl(var(--chart-4))" name="Output Tokens" />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>
    </div>
  );
}
