import { useQuery } from "@tanstack/react-query";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Link } from "wouter";
import {
  LayoutDashboard,
  Database,
  Workflow,
  Users,
  Activity,
  TrendingUp,
  Zap,
  ArrowRight,
} from "lucide-react";

export default function HomePage() {
  const { data: stats } = useQuery({
    queryKey: ["/api/stats"],
  });
  return (
    <div className="space-y-8">
      <div className="space-y-4">
        <div className="flex items-center gap-2">
          <div className="flex h-12 w-12 items-center justify-center rounded-md bg-primary text-primary-foreground">
            <span className="text-xl font-bold">MX</span>
          </div>
          <div>
            <h1 className="text-3xl font-bold">MYC-X</h1>
            <p className="text-lg text-muted-foreground">Enterprise AI Agent Operating System</p>
          </div>
        </div>
        <p className="max-w-2xl text-muted-foreground">
          Orchestrate multi-agent hierarchies with powerful Super Agents, Sub Agents, and Tool Agents.
          Monitor performance, manage costs, and build complex workflows with ease.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card className="hover-elevate cursor-pointer" onClick={() => console.log("Navigate to FinOps")}>
          <CardContent className="p-6">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-md bg-primary/10">
                <TrendingUp className="h-5 w-5 text-primary" />
              </div>
              <div>
                <p className="text-2xl font-bold">${((stats?.totalSpend || 0) / 1000).toFixed(1)}K</p>
                <p className="text-xs text-muted-foreground">Monthly Spend</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="hover-elevate cursor-pointer" onClick={() => console.log("Navigate to TechOps")}>
          <CardContent className="p-6">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-md bg-primary/10">
                <Activity className="h-5 w-5 text-primary" />
              </div>
              <div>
                <p className="text-2xl font-bold">{((stats?.totalRequests || 0) / 1000000).toFixed(1)}M</p>
                <p className="text-xs text-muted-foreground">Total Requests</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="hover-elevate cursor-pointer" onClick={() => console.log("Navigate to Agents")}>
          <CardContent className="p-6">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-md bg-primary/10">
                <Database className="h-5 w-5 text-primary" />
              </div>
              <div>
                <p className="text-2xl font-bold">{stats?.activeAgents || 0} / {stats?.totalAgents || 0}</p>
                <p className="text-xs text-muted-foreground">Active Agents</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="hover-elevate cursor-pointer" onClick={() => console.log("Navigate to Studio")}>
          <CardContent className="p-6">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-md bg-primary/10">
                <Workflow className="h-5 w-5 text-primary" />
              </div>
              <div>
                <p className="text-2xl font-bold">{stats?.activeWorkflows || 0}</p>
                <p className="text-xs text-muted-foreground">Active Workflows</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-lg font-semibold">
              <LayoutDashboard className="h-5 w-5" />
              Dashboards
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <p className="text-sm text-muted-foreground">
              Monitor financial operations and technical performance with comprehensive analytics
            </p>
            <Link href="/dashboards/finops">
              <Button variant="outline" className="w-full" data-testid="link-goto-finops">
                View FinOps Dashboard
                <ArrowRight className="ml-2 h-4 w-4" />
              </Button>
            </Link>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-lg font-semibold">
              <Database className="h-5 w-5" />
              Catalog
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <p className="text-sm text-muted-foreground">
              Centralized repository for agents, tools, APIs, and integrations
            </p>
            <Link href="/catalog/agents">
              <Button variant="outline" className="w-full" data-testid="link-goto-catalog">
                Browse Catalog
                <ArrowRight className="ml-2 h-4 w-4" />
              </Button>
            </Link>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-lg font-semibold">
              <Workflow className="h-5 w-5" />
              Studio
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <p className="text-sm text-muted-foreground">
              Build and orchestrate complex multi-agent workflows visually
            </p>
            <Link href="/studio">
              <Button variant="outline" className="w-full" data-testid="link-goto-studio">
                Open Studio
                <ArrowRight className="ml-2 h-4 w-4" />
              </Button>
            </Link>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg font-semibold">Platform Architecture</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-4">
            <div className="space-y-2 rounded-md border border-border p-4">
              <div className="flex h-10 w-10 items-center justify-center rounded-md bg-primary text-primary-foreground">
                <Zap className="h-5 w-5" />
              </div>
              <h3 className="font-semibold">Super Agent</h3>
              <p className="text-xs text-muted-foreground">
                High-level orchestrator managing specialized agents
              </p>
            </div>

            <div className="space-y-2 rounded-md border border-border p-4">
              <div className="flex h-10 w-10 items-center justify-center rounded-md bg-secondary">
                <Activity className="h-5 w-5" />
              </div>
              <h3 className="font-semibold">Sub Agent</h3>
              <p className="text-xs text-muted-foreground">
                Specialized workers for specific tasks
              </p>
            </div>

            <div className="space-y-2 rounded-md border border-border p-4">
              <div className="flex h-10 w-10 items-center justify-center rounded-md bg-secondary">
                <Database className="h-5 w-5" />
              </div>
              <h3 className="font-semibold">Tool Agent</h3>
              <p className="text-xs text-muted-foreground">
                External system integrations (GitHub, Jira)
              </p>
            </div>

            <div className="space-y-2 rounded-md border border-border p-4">
              <div className="flex h-10 w-10 items-center justify-center rounded-md bg-secondary">
                <Users className="h-5 w-5" />
              </div>
              <h3 className="font-semibold">Guardrails</h3>
              <p className="text-xs text-muted-foreground">
                Security, content, and cost policy enforcement
              </p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
