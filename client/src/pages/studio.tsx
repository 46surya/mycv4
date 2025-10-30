import { useState, useCallback, useRef } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { queryClient, apiRequest } from "@/lib/queryClient";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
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
import { Textarea } from "@/components/ui/textarea";
import { Play, Clock, CheckCircle, Loader2, ArrowLeft } from "lucide-react";
import type { Workflow, Agent, Tool } from "@shared/schema";
import { formatDistanceToNow } from "date-fns";
import { useToast } from "@/hooks/use-toast";
import WorkflowCanvas from "@/components/workflow-canvas";
import WorkflowPalette from "@/components/workflow-palette";
import type { Node, Edge } from 'reactflow';

export default function StudioPage() {
  const [dialogOpen, setDialogOpen] = useState(false);
  const [workflowName, setWorkflowName] = useState("");
  const [workflowDescription, setWorkflowDescription] = useState("");
  const [selectedWorkflow, setSelectedWorkflow] = useState<Workflow | null>(null);
  const { toast } = useToast();

  const { data: workflows = [], isLoading } = useQuery<Workflow[]>({
    queryKey: ["/api/workflows"],
  });

  const { data: agents = [] } = useQuery<Agent[]>({
    queryKey: ["/api/agents"],
  });

  const { data: tools = [] } = useQuery<Tool[]>({
    queryKey: ["/api/tools"],
  });

  const createWorkflowMutation = useMutation({
    mutationFn: async (data: any) => {
      const response = await apiRequest("POST", "/api/workflows", data);
      return response.json();
    },
    onSuccess: (newWorkflow) => {
      queryClient.invalidateQueries({ queryKey: ["/api/workflows"] });
      setDialogOpen(false);
      setWorkflowName("");
      setWorkflowDescription("");
      setSelectedWorkflow(newWorkflow);
      toast({ title: "Workflow created successfully" });
    },
    onError: () => {
      toast({ title: "Failed to create workflow", variant: "destructive" });
    },
  });

  const updateWorkflowMutation = useMutation({
    mutationFn: async ({ id, config }: { id: number; config: any }) => {
      const response = await apiRequest("PATCH", `/api/workflows/${id}`, { config });
      return response.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["/api/workflows"] });
      toast({ title: "Workflow saved successfully" });
    },
    onError: () => {
      toast({ title: "Failed to save workflow", variant: "destructive" });
    },
  });

  const handleCreateWorkflow = () => {
    createWorkflowMutation.mutate({
      name: workflowName,
      description: workflowDescription,
      status: "draft",
      createdBy: "Current User",
      config: { nodes: [], edges: [] },
    });
  };

  const handleSelectWorkflow = (workflow: Workflow) => {
    console.log('[Studio] Selecting workflow:', workflow.id, workflow.name);
    setSelectedWorkflow(workflow);
  };

  const handleSaveWorkflow = useCallback(
    (updatedNodes: Node[], updatedEdges: Edge[]) => {
      if (selectedWorkflow) {
        console.log('[Studio] Saving workflow with nodes:', updatedNodes.length, 'edges:', updatedEdges.length);
        console.log('[Studio] Nodes:', JSON.stringify(updatedNodes, null, 2));
        updateWorkflowMutation.mutate({
          id: selectedWorkflow.id,
          config: { nodes: updatedNodes, edges: updatedEdges },
        });
      }
    },
    [selectedWorkflow, updateWorkflowMutation]
  );

  const handleRunWorkflow = () => {
    toast({ title: "Workflow execution started", description: "Running workflow..." });
  };

  if (selectedWorkflow) {
    const config = selectedWorkflow.config as { nodes: Node[]; edges: Edge[] } | null;
    const initialNodes = config?.nodes || [];
    const initialEdges = config?.edges || [];

    return (
      <div className="h-[calc(100vh-4rem)] flex flex-col">
        <div className="flex items-center justify-between p-4 border-b">
          <div className="flex items-center gap-4">
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setSelectedWorkflow(null)}
              data-testid="button-back-to-list"
            >
              <ArrowLeft className="h-4 w-4 mr-2" />
              Back
            </Button>
            <div>
              <h2 className="text-xl font-bold">{selectedWorkflow.name}</h2>
              <p className="text-sm text-muted-foreground">{selectedWorkflow.description}</p>
            </div>
          </div>
          <Badge
            variant={selectedWorkflow.status === "active" ? "default" : "secondary"}
            className={
              selectedWorkflow.status === "active"
                ? "bg-green-500/10 text-green-700 dark:text-green-400 border-green-500/20"
                : ""
            }
          >
            {selectedWorkflow.status}
          </Badge>
        </div>
        <div className="flex-1 flex overflow-hidden">
          <div className="w-64 border-r overflow-hidden">
            <WorkflowPalette agents={agents} tools={tools} />
          </div>
          <div className="flex-1">
            <WorkflowCanvas
              key={selectedWorkflow.id}
              workflowId={selectedWorkflow.id}
              initialNodes={initialNodes}
              initialEdges={initialEdges}
              onSave={handleSaveWorkflow}
              onRun={handleRunWorkflow}
            />
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Studio</h1>
          <p className="text-sm text-muted-foreground">Create and manage agent workflows</p>
        </div>
        <Button onClick={() => setDialogOpen(true)} data-testid="button-new-workflow">
          <Play className="mr-2 h-4 w-4" />
          New Workflow
        </Button>
      </div>

      <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
        <DialogContent data-testid="dialog-create-workflow">
          <DialogHeader>
            <DialogTitle>Create New Workflow</DialogTitle>
            <DialogDescription>
              Enter workflow details to get started
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4 py-4">
            <div className="space-y-2">
              <Label htmlFor="workflow-name">Workflow Name</Label>
              <Input
                id="workflow-name"
                placeholder="My Workflow"
                value={workflowName}
                onChange={(e) => setWorkflowName(e.target.value)}
                data-testid="input-workflow-name"
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="workflow-description">Description</Label>
              <Textarea
                id="workflow-description"
                placeholder="Describe what this workflow does..."
                value={workflowDescription}
                onChange={(e) => setWorkflowDescription(e.target.value)}
                data-testid="input-workflow-description"
              />
            </div>
          </div>
          <DialogFooter>
            <Button
              variant="secondary"
              onClick={() => setDialogOpen(false)}
              data-testid="button-cancel"
            >
              Cancel
            </Button>
            <Button
              onClick={handleCreateWorkflow}
              disabled={!workflowName || createWorkflowMutation.isPending}
              data-testid="button-create"
            >
              {createWorkflowMutation.isPending ? "Creating..." : "Create Workflow"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg font-semibold">Your Workflows</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          {isLoading ? (
            <div className="flex h-32 items-center justify-center">
              <p className="text-sm text-muted-foreground">Loading workflows...</p>
            </div>
          ) : workflows.length === 0 ? (
            <div className="flex flex-col h-32 items-center justify-center space-y-3">
              <p className="text-sm text-muted-foreground">No workflows yet</p>
              <Button onClick={() => setDialogOpen(true)} size="sm" data-testid="button-create-first-workflow">
                Create Your First Workflow
              </Button>
            </div>
          ) : (
            workflows.map((flow) => (
              <div
                key={flow.id}
                className="flex items-center justify-between rounded-md border border-border p-4 hover-elevate cursor-pointer"
                onClick={() => handleSelectWorkflow(flow)}
                data-testid={`flow-${flow.id}`}
              >
                <div className="space-y-1">
                  <h4 className="font-semibold">{flow.name}</h4>
                  <p className="text-xs text-muted-foreground">{flow.description}</p>
                  <div className="flex items-center gap-2 text-xs text-muted-foreground">
                    <Clock className="h-3 w-3" />
                    <span>
                      {formatDistanceToNow(new Date(flow.lastEdited), { addSuffix: true })}
                    </span>
                  </div>
                </div>
                <Badge
                  variant={flow.status === "active" ? "default" : "secondary"}
                  className={
                    flow.status === "active"
                      ? "bg-green-500/10 text-green-700 dark:text-green-400 border-green-500/20"
                      : ""
                  }
                >
                  {flow.status === "active" ? (
                    <CheckCircle className="mr-1 h-3 w-3" />
                  ) : (
                    <Loader2 className="mr-1 h-3 w-3" />
                  )}
                  {flow.status}
                </Badge>
              </div>
            ))
          )}
        </CardContent>
      </Card>
    </div>
  );
}
