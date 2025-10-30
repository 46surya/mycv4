import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { useQuery } from "@tanstack/react-query";
import { Loader2, CheckCircle2, XCircle, AlertCircle } from "lucide-react";

interface ServiceStatus {
  status: string;
  version?: string;
  port?: number;
  url?: string;
  timestamp?: string;
}

interface ServicesStatusResponse {
  mycx: ServiceStatus;
  pmiddleware: ServiceStatus;
  pagents: ServiceStatus;
}

export default function ServicesStatus() {
  const { data, isLoading, error, refetch } = useQuery<ServicesStatusResponse>({
    queryKey: ["services-status"],
    queryFn: async () => {
      const response = await fetch("/api/services/status");
      if (!response.ok) {
        throw new Error("Failed to fetch services status");
      }
      return response.json();
    },
    refetchInterval: 10000, // Refresh every 10 seconds
  });

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "running":
        return <CheckCircle2 className="h-5 w-5 text-green-500" />;
      case "disabled":
        return <AlertCircle className="h-5 w-5 text-gray-400" />;
      case "unreachable":
      case "unhealthy":
        return <XCircle className="h-5 w-5 text-red-500" />;
      default:
        return <Loader2 className="h-5 w-5 animate-spin text-yellow-500" />;
    }
  };

  const getStatusBadge = (status: string) => {
    const variants: Record<string, "default" | "secondary" | "destructive" | "outline"> = {
      running: "default",
      disabled: "secondary",
      unreachable: "destructive",
      unhealthy: "destructive",
      checking: "outline",
    };
    return <Badge variant={variants[status] || "outline"}>{status}</Badge>;
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-96">
        <Loader2 className="h-8 w-8 animate-spin" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center h-96">
        <p className="text-destructive">Failed to load services status</p>
      </div>
    );
  }

  return (
    <div className="container mx-auto p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Microservices Status</h1>
          <p className="text-muted-foreground mt-2">
            Monitor the health of all platform services
          </p>
        </div>
        <button
          onClick={() => refetch()}
          className="px-4 py-2 bg-primary text-primary-foreground rounded-md hover:bg-primary/90"
        >
          Refresh
        </button>
      </div>

      <div className="grid gap-6 md:grid-cols-3">
        {/* MYC-X Core Service */}
        <Card className="border-2">
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle className="flex items-center gap-2">
                {getStatusIcon(data?.mycx.status || "unknown")}
                MYC-X Core
              </CardTitle>
              {getStatusBadge(data?.mycx.status || "unknown")}
            </div>
            <CardDescription>
              Frontend & API Gateway
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-2">
            <div className="text-sm">
              <span className="font-medium">Version:</span> {data?.mycx.version || "N/A"}
            </div>
            <div className="text-sm">
              <span className="font-medium">Port:</span> {data?.mycx.port || "N/A"}
            </div>
            <div className="text-sm text-muted-foreground">
              React + Express + PostgreSQL
            </div>
          </CardContent>
        </Card>

        {/* pmiddleware Service */}
        <Card className="border-2">
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle className="flex items-center gap-2">
                {getStatusIcon(data?.pmiddleware.status || "unknown")}
                pmiddleware
              </CardTitle>
              {getStatusBadge(data?.pmiddleware.status || "unknown")}
            </div>
            <CardDescription>
              Advanced RBAC & Tenant Management
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-2">
            <div className="text-sm">
              <span className="font-medium">URL:</span>{" "}
              <code className="text-xs bg-muted px-1 py-0.5 rounded">
                {data?.pmiddleware.url || "Not configured"}
              </code>
            </div>
            <div className="text-sm text-muted-foreground">
              Python FastAPI + PostgreSQL
            </div>
            {data?.pmiddleware.status === "disabled" && (
              <div className="text-xs text-amber-600 mt-2">
                ⚠️ Enable in environment variables to use advanced RBAC features
              </div>
            )}
            {data?.pmiddleware.status === "unreachable" && (
              <div className="text-xs text-destructive mt-2">
                ⚠️ Service not reachable. Start pmiddleware on port 8000
              </div>
            )}
          </CardContent>
        </Card>

        {/* pagents Service */}
        <Card className="border-2">
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle className="flex items-center gap-2">
                {getStatusIcon(data?.pagents.status || "unknown")}
                pagents
              </CardTitle>
              {getStatusBadge(data?.pagents.status || "unknown")}
            </div>
            <CardDescription>
              Advanced AI Agent Orchestration
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-2">
            <div className="text-sm">
              <span className="font-medium">URL:</span>{" "}
              <code className="text-xs bg-muted px-1 py-0.5 rounded">
                {data?.pagents.url || "Not configured"}
              </code>
            </div>
            <div className="text-sm text-muted-foreground">
              Python FastAPI + Vertex AI + OpenAI
            </div>
            {data?.pagents.status === "disabled" && (
              <div className="text-xs text-amber-600 mt-2">
                ⚠️ Enable in environment variables to use Super Flow Agent
              </div>
            )}
            {data?.pagents.status === "unreachable" && (
              <div className="text-xs text-destructive mt-2">
                ⚠️ Service not reachable. Start pagents on port 8001
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Architecture Diagram */}
      <Card>
        <CardHeader>
          <CardTitle>Microservices Architecture</CardTitle>
          <CardDescription>How services communicate</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="bg-muted p-6 rounded-lg font-mono text-sm space-y-2">
            <div>┌─────────────────────────────────────────────┐</div>
            <div>│  MYC-X Frontend (React) - Port 5000        │</div>
            <div>└────────────────┬────────────────────────────┘</div>
            <div>                 │</div>
            <div>                 ▼</div>
            <div>┌─────────────────────────────────────────────┐</div>
            <div>│  MYC-X API Gateway (Express) - Port 5000   │</div>
            <div>└─┬──────────────┬───────────────┬────────────┘</div>
            <div>  │              │               │</div>
            <div>  ▼              ▼               ▼</div>
            <div>┌──────┐  ┌─────────────┐  ┌─────────────┐</div>
            <div>│ MYC-X│  │ pmiddleware │  │   pagents   │</div>
            <div>│ Core │  │ (Python)    │  │  (Python)   │</div>
            <div>│Routes│  │ Port 8000   │  │  Port 8001  │</div>
            <div>└──────┘  └─────────────┘  └─────────────┘</div>
          </div>
          <div className="mt-4 text-sm text-muted-foreground">
            All services share the same PostgreSQL database for seamless integration.
            Each service can be enabled/disabled independently via environment variables.
          </div>
        </CardContent>
      </Card>

      {/* Setup Instructions */}
      <Card>
        <CardHeader>
          <CardTitle>Setup Instructions</CardTitle>
          <CardDescription>How to enable additional services</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <h3 className="font-semibold mb-2">Enable pmiddleware:</h3>
            <div className="bg-muted p-3 rounded-md font-mono text-sm">
              <div>PMIDDLEWARE_ENABLED=true</div>
              <div>PMIDDLEWARE_URL=http://localhost:8000</div>
            </div>
            <p className="text-sm text-muted-foreground mt-2">
              Then run pmiddleware separately: <code>python main.py</code>
            </p>
          </div>

          <div>
            <h3 className="font-semibold mb-2">Enable pagents:</h3>
            <div className="bg-muted p-3 rounded-md font-mono text-sm">
              <div>PAGENTS_ENABLED=true</div>
              <div>PAGENTS_URL=http://localhost:8001</div>
            </div>
            <p className="text-sm text-muted-foreground mt-2">
              Then run pagents separately: <code>python server.py</code>
            </p>
          </div>

          <div className="text-sm text-muted-foreground">
            See <code>replit.md</code> for complete deployment guide and architecture details.
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
