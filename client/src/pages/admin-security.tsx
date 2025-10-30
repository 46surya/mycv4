import { useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { queryClient, apiRequest } from "@/lib/queryClient";
import type { SecurityPolicy, SecurityLog } from "@shared/schema";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Shield, AlertTriangle, CheckCircle, Settings, Plus } from "lucide-react";
import { StatusBadge } from "@/components/status-badge";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { ScrollArea } from "@/components/ui/scroll-area";
import { useToast } from "@/hooks/use-toast";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

export default function AdminSecurityPage() {
  const [policyDialogOpen, setPolicyDialogOpen] = useState(false);
  const [policyName, setPolicyName] = useState("");
  const [policyType, setPolicyType] = useState("");
  const [policyStatus, setPolicyStatus] = useState("enabled");
  const [policyDescription, setPolicyDescription] = useState("");
  const [policyThreshold, setPolicyThreshold] = useState("");
  const { toast } = useToast();

  const { data: policies = [], isLoading: policiesLoading } = useQuery<SecurityPolicy[]>({
    queryKey: ["/api/security-policies"],
  });

  const { data: logs = [], isLoading: logsLoading } = useQuery<SecurityLog[]>({
    queryKey: ["/api/security-logs"],
  });

  const createPolicyMutation = useMutation({
    mutationFn: async (data: any) => {
      const response = await apiRequest("POST", "/api/security-policies", data);
      return response.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["/api/security-policies"] });
      setPolicyDialogOpen(false);
      setPolicyName("");
      setPolicyType("");
      setPolicyStatus("enabled");
      setPolicyDescription("");
      setPolicyThreshold("");
      toast({ title: "Policy created successfully" });
    },
    onError: () => {
      toast({ title: "Failed to create policy", variant: "destructive" });
    },
  });

  const handleCreatePolicy = () => {
    if (!policyName || !policyType) {
      toast({ title: "Please fill in required fields", variant: "destructive" });
      return;
    }
    createPolicyMutation.mutate({
      name: policyName,
      type: policyType,
      status: policyStatus,
      description: policyDescription || null,
      threshold: policyThreshold || null,
    });
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case "high":
        return "bg-red-500/10 text-red-700 dark:text-red-400 border-red-500/20";
      case "medium":
        return "bg-yellow-500/10 text-yellow-700 dark:text-yellow-400 border-yellow-500/20";
      case "info":
        return "bg-blue-500/10 text-blue-700 dark:text-blue-400 border-blue-500/20";
      default:
        return "bg-gray-500/10 text-gray-700 dark:text-gray-400 border-gray-500/20";
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Security & Guardrails</h1>
        <p className="text-sm text-muted-foreground">Configure security policies and compliance guardrails</p>
      </div>

      <Tabs defaultValue="policies" className="space-y-6">
        <TabsList>
          <TabsTrigger value="policies" data-testid="tab-policies">Policies</TabsTrigger>
          <TabsTrigger value="logs" data-testid="tab-logs">Security Logs</TabsTrigger>
        </TabsList>

        <TabsContent value="policies" className="space-y-4">
          <div className="flex items-center justify-between">
            <p className="text-sm text-muted-foreground">Manage security policies and guardrails</p>
            <Button onClick={() => setPolicyDialogOpen(true)} data-testid="button-configure-policies">
              <Plus className="mr-2 h-4 w-4" />
              Add Policy
            </Button>
          </div>

          {policiesLoading ? (
            <div className="flex h-64 items-center justify-center">
              <p className="text-sm text-muted-foreground">Loading policies...</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              {policies.map((policy) => (
                <Card key={policy.id} data-testid={`card-policy-${policy.id}`}>
                  <CardContent className="p-6">
                    <div className="flex items-start justify-between">
                      <div className="flex items-start gap-3 flex-1">
                        {policy.status === "enabled" ? (
                          <CheckCircle className="h-5 w-5 text-green-500 mt-0.5" />
                        ) : (
                          <AlertTriangle className="h-5 w-5 text-yellow-500 mt-0.5" />
                        )}
                        <div className="flex-1 space-y-2">
                          <h3 className="font-semibold">{policy.name}</h3>
                          <p className="text-xs text-muted-foreground">{policy.description}</p>
                          {policy.threshold && (
                            <p className="text-xs text-muted-foreground font-mono">{policy.threshold}</p>
                          )}
                        </div>
                      </div>
                      <Badge
                        className={
                          policy.status === "enabled"
                            ? "bg-green-500/10 text-green-700 dark:text-green-400 border-green-500/20"
                            : "bg-yellow-500/10 text-yellow-700 dark:text-yellow-400 border-yellow-500/20"
                        }
                      >
                        {policy.status}
                      </Badge>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}

          <Dialog open={policyDialogOpen} onOpenChange={setPolicyDialogOpen}>
            <DialogContent data-testid="dialog-create-policy">
              <DialogHeader>
                <DialogTitle>Create Security Policy</DialogTitle>
                <DialogDescription>
                  Define a new security policy or guardrail
                </DialogDescription>
              </DialogHeader>
              <div className="space-y-4 py-4">
                <div className="space-y-2">
                  <Label htmlFor="policy-name">Policy Name</Label>
                  <Input
                    id="policy-name"
                    placeholder="Content Filtering"
                    value={policyName}
                    onChange={(e) => setPolicyName(e.target.value)}
                    data-testid="input-policy-name"
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="policy-type">Type</Label>
                  <Select value={policyType} onValueChange={setPolicyType}>
                    <SelectTrigger id="policy-type" data-testid="select-policy-type">
                      <SelectValue placeholder="Select type" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="content_filter">Content Filter</SelectItem>
                      <SelectItem value="cost_limit">Cost Limit</SelectItem>
                      <SelectItem value="rate_limit">Rate Limit</SelectItem>
                      <SelectItem value="data_governance">Data Governance</SelectItem>
                      <SelectItem value="compliance">Compliance</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-2">
                  <Label htmlFor="policy-status">Status</Label>
                  <Select value={policyStatus} onValueChange={setPolicyStatus}>
                    <SelectTrigger id="policy-status" data-testid="select-policy-status">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="enabled">Enabled</SelectItem>
                      <SelectItem value="warning">Warning</SelectItem>
                      <SelectItem value="disabled">Disabled</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-2">
                  <Label htmlFor="policy-threshold">Threshold (Optional)</Label>
                  <Input
                    id="policy-threshold"
                    placeholder="e.g., $5,000/month or 1000 req/min"
                    value={policyThreshold}
                    onChange={(e) => setPolicyThreshold(e.target.value)}
                    data-testid="input-policy-threshold"
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="policy-description">Description</Label>
                  <Textarea
                    id="policy-description"
                    placeholder="Describe the policy..."
                    value={policyDescription}
                    onChange={(e) => setPolicyDescription(e.target.value)}
                    data-testid="input-policy-description"
                  />
                </div>
              </div>
              <DialogFooter>
                <Button variant="secondary" onClick={() => setPolicyDialogOpen(false)}>
                  Cancel
                </Button>
                <Button
                  onClick={handleCreatePolicy}
                  disabled={!policyName || !policyType || createPolicyMutation.isPending}
                  data-testid="button-create-policy"
                >
                  {createPolicyMutation.isPending ? "Creating..." : "Create Policy"}
                </Button>
              </DialogFooter>
            </DialogContent>
          </Dialog>
        </TabsContent>

        <TabsContent value="logs" className="space-y-4">
          <p className="text-sm text-muted-foreground">Security event logs and audit trail</p>

          <Card>
            <CardHeader>
              <CardTitle className="text-lg font-semibold">Security Logs</CardTitle>
            </CardHeader>
            <CardContent>
              {logsLoading ? (
                <div className="flex h-64 items-center justify-center">
                  <p className="text-sm text-muted-foreground">Loading logs...</p>
                </div>
              ) : (
                <ScrollArea className="h-[500px]">
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead className="text-xs font-semibold uppercase">Event Type</TableHead>
                        <TableHead className="text-xs font-semibold uppercase">Severity</TableHead>
                        <TableHead className="text-xs font-semibold uppercase">Message</TableHead>
                        <TableHead className="text-xs font-semibold uppercase">Source</TableHead>
                        <TableHead className="text-xs font-semibold uppercase">Time</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {logs.map((log) => (
                        <TableRow key={log.id} data-testid={`row-log-${log.id}`}>
                          <TableCell className="font-semibold">{log.eventType}</TableCell>
                          <TableCell>
                            <Badge className={getSeverityColor(log.severity)}>
                              {log.severity}
                            </Badge>
                          </TableCell>
                          <TableCell className="text-sm">{log.message}</TableCell>
                          <TableCell className="text-sm text-muted-foreground">{log.source}</TableCell>
                          <TableCell className="font-mono text-xs text-muted-foreground">
                            {new Date(log.timestamp).toLocaleString()}
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </ScrollArea>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
