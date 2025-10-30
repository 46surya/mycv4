import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { FilterBar } from "@/components/filter-bar";
import { MetricCard } from "@/components/metric-card";
import type { Trace } from "@shared/schema";
import { StatusBadge } from "@/components/status-badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { ChevronRight, Clock, Activity, TrendingUp, MessageSquare, CheckCircle2 } from "lucide-react";
import { ScrollArea } from "@/components/ui/scroll-area";

export default function TechOpsPage() {
  const [statusFilter, setStatusFilter] = useState("all");
  const [modelFilter, setModelFilter] = useState("all");
  const [searchQuery, setSearchQuery] = useState("");

  const { data: allTraces = [], isLoading } = useQuery<Trace[]>({
    queryKey: ["/api/traces"],
  });

  const { data: stats } = useQuery({
    queryKey: ["/api/stats"],
  });

  // Apply filters
  const traces = allTraces.filter(trace => {
    const matchesStatus = statusFilter === "all" || trace.status === statusFilter;
    const matchesModel = modelFilter === "all" || trace.model === modelFilter;
    const matchesSearch = searchQuery === "" ||
      trace.traceId.toLowerCase().includes(searchQuery.toLowerCase()) ||
      trace.model.toLowerCase().includes(searchQuery.toLowerCase()) ||
      (trace.sessionId && trace.sessionId.toLowerCase().includes(searchQuery.toLowerCase()));
    return matchesStatus && matchesModel && matchesSearch;
  });

  const [selectedTrace, setSelectedTrace] = useState<Trace | null>(traces[0] || null);

  // Get unique models for filter
  const uniqueModels = Array.from(new Set(allTraces.map(t => t.model))).sort();

  const handleApplyFilters = () => {
    // Filters are already applied reactively, this is just for the button click
    console.log("Filters applied:", { statusFilter, modelFilter, searchQuery });
  };

  const handleResetFilters = () => {
    setStatusFilter("all");
    setModelFilter("all");
    setSearchQuery("");
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">TechOps Dashboard</h1>
        <p className="text-sm text-muted-foreground">Technical operations and trace monitoring</p>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-4">
        <MetricCard
          title="Total Requests"
          value={(stats?.totalRequests || 0).toLocaleString()}
          trend={{ value: 8.2, isPositive: true }}
          description="vs last month"
          icon={<Activity className="h-4 w-4" />}
        />
        <MetricCard
          title="Success Rate"
          value={`${stats?.successRate || "0.0"}%`}
          trend={{ value: 2.3, isPositive: true }}
          description="vs last month"
          icon={<CheckCircle2 className="h-4 w-4" />}
        />
        <MetricCard
          title="Avg Latency"
          value={`${stats?.avgLatency || 0}ms`}
          trend={{ value: 5.1, isPositive: false }}
          description="vs last month"
          icon={<Clock className="h-4 w-4" />}
        />
        <MetricCard
          title="Total Conversations"
          value={(stats?.totalConversations || 0).toLocaleString()}
          trend={{ value: 12.4, isPositive: true }}
          description="vs last month"
          icon={<MessageSquare className="h-4 w-4" />}
        />
      </div>

      <FilterBar
        searchPlaceholder="Search traces by ID, model, or session..."
        searchValue={searchQuery}
        onSearchChange={setSearchQuery}
        filters={[
          {
            label: "Status",
            value: statusFilter,
            options: [
              { value: "all", label: "All Status" },
              { value: "success", label: "Success" },
              { value: "error", label: "Error" },
            ],
            onChange: setStatusFilter,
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

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle className="text-lg font-semibold">Traces</CardTitle>
              <Badge variant="secondary">{traces.length} traces</Badge>
            </div>
          </CardHeader>
          <CardContent>
            <ScrollArea className="h-96">
              {isLoading ? (
                <div className="flex h-64 items-center justify-center">
                  <p className="text-sm text-muted-foreground">Loading traces...</p>
                </div>
              ) : traces.length === 0 ? (
                <div className="flex h-64 items-center justify-center">
                  <p className="text-sm text-muted-foreground">No traces found matching filters</p>
                </div>
              ) : (
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead className="text-xs font-semibold uppercase">Trace ID</TableHead>
                      <TableHead className="text-xs font-semibold uppercase">Model</TableHead>
                      <TableHead className="text-xs font-semibold uppercase">Status</TableHead>
                      <TableHead className="text-xs font-semibold uppercase">Latency</TableHead>
                      <TableHead className="text-xs font-semibold uppercase">Tokens</TableHead>
                      <TableHead className="text-xs font-semibold uppercase">Time</TableHead>
                      <TableHead></TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {traces.map((trace) => (
                      <TableRow
                        key={trace.id}
                        className={`cursor-pointer hover-elevate ${selectedTrace?.id === trace.id ? "bg-muted/50" : ""}`}
                        onClick={() => setSelectedTrace(trace)}
                        data-testid={`row-trace-${trace.id}`}
                      >
                        <TableCell className="font-mono text-xs">{trace.traceId}</TableCell>
                        <TableCell>
                          <Badge variant="secondary">{trace.model}</Badge>
                        </TableCell>
                        <TableCell>
                          <StatusBadge status={trace.status as any} />
                        </TableCell>
                        <TableCell>
                          <div className="flex items-center gap-1">
                            <Clock className="h-3 w-3 text-muted-foreground" />
                            <span className="font-mono text-xs">{trace.latency}ms</span>
                          </div>
                        </TableCell>
                        <TableCell className="font-mono text-xs">{trace.tokensTotal}</TableCell>
                        <TableCell className="font-mono text-xs text-muted-foreground">
                          {new Date(trace.timestamp).toLocaleString()}
                        </TableCell>
                        <TableCell>
                          <Button variant="ghost" size="icon" className="h-8 w-8">
                            <ChevronRight className="h-4 w-4" />
                          </Button>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              )}
            </ScrollArea>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-lg font-semibold">Trace Details</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {selectedTrace ? (
              <>
                <div>
                  <h3 className="mb-2 text-sm font-semibold uppercase tracking-wide text-muted-foreground">
                    Trace ID
                  </h3>
                  <p className="font-mono text-sm" data-testid="text-trace-id">{selectedTrace.traceId}</p>
                </div>

                <div>
                  <h3 className="mb-2 text-sm font-semibold uppercase tracking-wide text-muted-foreground">
                    Model
                  </h3>
                  <Badge variant="secondary">{selectedTrace.model}</Badge>
                </div>

                <div>
                  <h3 className="mb-2 text-sm font-semibold uppercase tracking-wide text-muted-foreground">
                    Token Counts
                  </h3>
                  <div className="space-y-1 text-sm">
                    <div className="flex justify-between">
                      <span className="text-muted-foreground">Input:</span>
                      <span className="font-mono">{selectedTrace.tokensInput}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-muted-foreground">Output:</span>
                      <span className="font-mono">{selectedTrace.tokensOutput}</span>
                    </div>
                    <div className="flex justify-between border-t pt-1">
                      <span className="font-semibold">Total:</span>
                      <span className="font-mono font-semibold">{selectedTrace.tokensTotal}</span>
                    </div>
                  </div>
                </div>

                <div>
                  <h3 className="mb-2 text-sm font-semibold uppercase tracking-wide text-muted-foreground">
                    Performance
                  </h3>
                  <div className="space-y-1 text-sm">
                    <div className="flex items-center justify-between">
                      <span className="text-muted-foreground">Latency:</span>
                      <span className="font-mono">{selectedTrace.latency}ms</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-muted-foreground">Cost:</span>
                      <span className="font-mono">${(selectedTrace.cost / 10000).toFixed(4)}</span>
                    </div>
                  </div>
                </div>

                <div>
                  <h3 className="mb-2 text-sm font-semibold uppercase tracking-wide text-muted-foreground">
                    Timestamp
                  </h3>
                  <p className="font-mono text-xs text-muted-foreground">{new Date(selectedTrace.timestamp).toLocaleString()}</p>
                </div>
              </>
            ) : (
              <div className="flex h-64 items-center justify-center">
                <p className="text-sm text-muted-foreground">Select a trace to view details</p>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
