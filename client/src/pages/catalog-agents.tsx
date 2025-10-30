import { useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { queryClient, apiRequest } from "@/lib/queryClient";
import { FilterBar } from "@/components/filter-bar";
import { StatusBadge } from "@/components/status-badge";
import { Card, CardContent } from "@/components/ui/card";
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
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Plus, ExternalLink, Pencil, LayoutGrid, Table as TableIcon } from "lucide-react";
import { ScrollArea } from "@/components/ui/scroll-area";
import {
  Tooltip,
  TooltipContent,
  TooltipProvider,
  TooltipTrigger,
} from "@/components/ui/tooltip";
import type { Agent } from "@shared/schema";
import { useToast } from "@/hooks/use-toast";

export default function CatalogAgentsPage() {
  const [onboardDialogOpen, setOnboardDialogOpen] = useState(false);
  const [editDialogOpen, setEditDialogOpen] = useState(false);
  const [selectedAgent, setSelectedAgent] = useState<Agent | null>(null);
  const [agentUrl, setAgentUrl] = useState("");
  const [agentName, setAgentName] = useState("");
  const [agentVersion, setAgentVersion] = useState("v1.0.0");
  const [agentOwner, setAgentOwner] = useState("");
  const [agentDomain, setAgentDomain] = useState("");
  const [agentDescription, setAgentDescription] = useState("");
  const [agentEnvironment, setAgentEnvironment] = useState("");
  const [agentType, setAgentType] = useState<"Super Agent" | "Sub Agent">("Sub Agent");
  const [linkedSuperAgents, setLinkedSuperAgents] = useState("");
  const [searchText, setSearchText] = useState("");
  const [typeFilter, setTypeFilter] = useState("all");
  const [environmentFilter, setEnvironmentFilter] = useState("all");
  const [domainFilter, setDomainFilter] = useState("all");
  const [viewMode, setViewMode] = useState<"table" | "cards">("table");
  const { toast } = useToast();

  const { data: agents = [], isLoading } = useQuery<Agent[]>({
    queryKey: ["/api/agents"],
  });

  const uniqueTypes = Array.from(new Set(agents.map(a => a.type))).sort();
  const uniqueEnvironments = Array.from(new Set(agents.map(a => a.environment))).sort();
  const uniqueDomains = Array.from(new Set(agents.map(a => a.domain).filter(Boolean))).sort();

  const filteredAgents = agents.filter((agent) => {
    const matchesSearch =
      searchText === "" ||
      agent.name.toLowerCase().includes(searchText.toLowerCase()) ||
      agent.owner.toLowerCase().includes(searchText.toLowerCase()) ||
      (agent.description && agent.description.toLowerCase().includes(searchText.toLowerCase()));

    const matchesType = typeFilter === "all" || agent.type === typeFilter;
    const matchesEnvironment = environmentFilter === "all" || agent.environment === environmentFilter;
    const matchesDomain = domainFilter === "all" || agent.domain === domainFilter;

    return matchesSearch && matchesType && matchesEnvironment && matchesDomain;
  });

  const createAgentMutation = useMutation({
    mutationFn: async (data: any) => {
      const response = await apiRequest("POST", "/api/agents", data);
      return response.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["/api/agents"] });
      setOnboardDialogOpen(false);
      resetOnboardForm();
      toast({ title: "Agent card created successfully" });
    },
    onError: () => {
      toast({ title: "Failed to onboard agent", variant: "destructive" });
    },
  });

  const updateAgentMutation = useMutation({
    mutationFn: async ({ id, data }: { id: number; data: any }) => {
      const response = await apiRequest("PATCH", `/api/agents/${id}`, data);
      return response.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["/api/agents"] });
      setEditDialogOpen(false);
      resetEditForm();
      toast({ title: "Agent updated successfully" });
    },
    onError: () => {
      toast({ title: "Failed to update agent", variant: "destructive" });
    },
  });

  const resetOnboardForm = () => {
    setAgentUrl("");
    setAgentName("");
    setAgentVersion("v1.0.0");
    setAgentOwner("");
    setAgentDomain("");
    setAgentDescription("");
    setAgentEnvironment("");
    setAgentType("Sub Agent");
    setLinkedSuperAgents("");
  };

  const handleOnboardAgent = () => {
    if (!agentName || !agentOwner || !agentEnvironment || !agentDomain) {
      toast({ 
        title: "Missing required fields", 
        description: "Please fill in all required fields",
        variant: "destructive" 
      });
      return;
    }

    const linkedAgentsArray = linkedSuperAgents
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);

    createAgentMutation.mutate({
      name: agentName,
      type: agentType,
      version: agentVersion,
      status: "success",
      owner: agentOwner,
      environment: agentEnvironment,
      domain: agentDomain,
      linkedTo: linkedAgentsArray,
      endpoint: agentUrl || undefined,
      description: agentDescription,
    });
  };

  const handleEditAgent = (agent: Agent) => {
    setSelectedAgent(agent);
    setAgentName(agent.name);
    setAgentVersion(agent.version);
    setAgentOwner(agent.owner);
    setAgentDomain(agent.domain || "");
    setAgentDescription(agent.description || "");
    setAgentEnvironment(agent.environment);
    setLinkedSuperAgents(agent.linkedTo.join(", "));
    setEditDialogOpen(true);
  };

  const handleUpdateAgent = () => {
    if (!selectedAgent) return;
    
    const linkedAgentsArray = linkedSuperAgents
      .split(",")
      .map(s => s.trim())
      .filter(s => s.length > 0);

    updateAgentMutation.mutate({
      id: selectedAgent.id,
      data: {
        version: agentVersion,
        owner: agentOwner,
        domain: agentDomain,
        description: agentDescription,
        environment: agentEnvironment,
        linkedTo: linkedAgentsArray,
      },
    });
  };

  const resetEditForm = () => {
    setSelectedAgent(null);
    setAgentName("");
    setAgentVersion("");
    setAgentOwner("");
    setAgentDomain("");
    setAgentDescription("");
    setAgentEnvironment("");
    setLinkedSuperAgents("");
  };

  const superAgents = agents.filter(a => a.type === "Super Agent");

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Agents Catalog</h1>
          <p className="text-sm text-muted-foreground">Manage all Super Agents and Sub Agents</p>
        </div>
        <Dialog open={onboardDialogOpen} onOpenChange={setOnboardDialogOpen}>
          <DialogTrigger asChild>
            <Button data-testid="button-onboard-agent">
              <Plus className="mr-2 h-4 w-4" />
              Onboard Agent
            </Button>
          </DialogTrigger>
          <DialogContent className="sm:max-w-2xl max-h-[90vh] overflow-hidden flex flex-col">
            <DialogHeader>
              <DialogTitle>Create Agent Card</DialogTitle>
              <DialogDescription>
                Register a new external agentic AI system to the catalog
              </DialogDescription>
            </DialogHeader>
            <div className="flex-1 overflow-y-auto pr-4">
              <div className="space-y-4 pb-4">
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="agent-name">Agent Name *</Label>
                    <Input
                      id="agent-name"
                      placeholder="GPT-4 Assistant"
                      value={agentName}
                      onChange={(e) => setAgentName(e.target.value)}
                      data-testid="input-agent-name"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="agent-type">Agent Type *</Label>
                    <Select value={agentType} onValueChange={(value: any) => setAgentType(value)}>
                      <SelectTrigger data-testid="select-agent-type">
                        <SelectValue placeholder="Select type" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="Super Agent">Super Agent</SelectItem>
                        <SelectItem value="Sub Agent">Sub Agent</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="agent-version">Version *</Label>
                    <Input
                      id="agent-version"
                      placeholder="v1.0.0"
                      value={agentVersion}
                      onChange={(e) => setAgentVersion(e.target.value)}
                      data-testid="input-agent-version"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="agent-owner">Owner *</Label>
                    <Input
                      id="agent-owner"
                      placeholder="AI Team"
                      value={agentOwner}
                      onChange={(e) => setAgentOwner(e.target.value)}
                      data-testid="input-agent-owner"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="agent-environment">Environment *</Label>
                    <Input
                      id="agent-environment"
                      placeholder="Azure Foundry"
                      value={agentEnvironment}
                      onChange={(e) => setAgentEnvironment(e.target.value)}
                      data-testid="input-agent-environment"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="agent-domain">Domain *</Label>
                    <Input
                      id="agent-domain"
                      placeholder="AI Assistant"
                      value={agentDomain}
                      onChange={(e) => setAgentDomain(e.target.value)}
                      data-testid="input-agent-domain"
                    />
                  </div>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="agent-url">Agent Endpoint URL</Label>
                  <Input
                    id="agent-url"
                    placeholder="https://agent-endpoint.example.com"
                    value={agentUrl}
                    onChange={(e) => setAgentUrl(e.target.value)}
                    data-testid="input-agent-url"
                  />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="linked-agents">Linked Super Agents</Label>
                  <Input
                    id="linked-agents"
                    placeholder="Super Agent Alpha, Super Agent Beta"
                    value={linkedSuperAgents}
                    onChange={(e) => setLinkedSuperAgents(e.target.value)}
                    data-testid="input-linked-agents"
                  />
                  <p className="text-xs text-muted-foreground">
                    Comma-separated list of super agents this agent is linked to
                  </p>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="agent-description">Description</Label>
                  <Textarea
                    id="agent-description"
                    placeholder="Describe the agent's capabilities and purpose..."
                    value={agentDescription}
                    onChange={(e) => setAgentDescription(e.target.value)}
                    rows={3}
                    data-testid="textarea-agent-description"
                  />
                </div>
              </div>
            </div>
            <DialogFooter className="border-t pt-4">
              <Button
                variant="secondary"
                onClick={() => {
                  setOnboardDialogOpen(false);
                  resetOnboardForm();
                }}
                data-testid="button-cancel"
              >
                Cancel
              </Button>
              <Button
                onClick={handleOnboardAgent}
                disabled={createAgentMutation.isPending}
                data-testid="button-create-agent-card"
              >
                {createAgentMutation.isPending ? "Creating..." : "Create Agent Card"}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      </div>

      <div className="flex items-center justify-between gap-4">
        <div className="flex-1">
          <FilterBar
            searchPlaceholder="Search agents by name, type, or owner..."
            searchValue={searchText}
            onSearchChange={setSearchText}
            filters={[
              {
                label: "Agent Type",
                options: [
                  { value: "all", label: "All Types" },
                  ...uniqueTypes.map(type => ({ value: type, label: type })),
                ],
                value: typeFilter,
                onChange: setTypeFilter,
              },
              {
                label: "Environment",
                options: [
                  { value: "all", label: "All Environments" },
                  ...uniqueEnvironments.map(env => ({ value: env, label: env })),
                ],
                value: environmentFilter,
                onChange: setEnvironmentFilter,
              },
              {
                label: "Domain",
                options: [
                  { value: "all", label: "All Domains" },
                  ...uniqueDomains.map(domain => ({ value: domain, label: domain })),
                ],
                value: domainFilter,
                onChange: setDomainFilter,
              },
            ]}
            onReset={() => {
              setSearchText("");
              setTypeFilter("all");
              setEnvironmentFilter("all");
              setDomainFilter("all");
            }}
          />
        </div>
        <div className="flex gap-1 border rounded-md">
          <Button
            variant={viewMode === "table" ? "secondary" : "ghost"}
            size="icon"
            className="h-8 w-8"
            onClick={() => setViewMode("table")}
            data-testid="button-view-table"
          >
            <TableIcon className="h-4 w-4" />
          </Button>
          <Button
            variant={viewMode === "cards" ? "secondary" : "ghost"}
            size="icon"
            className="h-8 w-8"
            onClick={() => setViewMode("cards")}
            data-testid="button-view-cards"
          >
            <LayoutGrid className="h-4 w-4" />
          </Button>
        </div>
      </div>

      {isLoading ? (
        <Card>
          <CardContent className="p-12">
            <div className="flex items-center justify-center">
              <p className="text-sm text-muted-foreground">Loading agents...</p>
            </div>
          </CardContent>
        </Card>
      ) : viewMode === "table" ? (
        <Card>
          <CardContent className="p-0">
            <ScrollArea className="h-[600px]">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead className="text-xs font-semibold uppercase">Name</TableHead>
                    <TableHead className="text-xs font-semibold uppercase">Type</TableHead>
                    <TableHead className="text-xs font-semibold uppercase">Version</TableHead>
                    <TableHead className="text-xs font-semibold uppercase">Domain</TableHead>
                    <TableHead className="text-xs font-semibold uppercase">Status</TableHead>
                    <TableHead className="text-xs font-semibold uppercase">Owner</TableHead>
                    <TableHead className="text-xs font-semibold uppercase">Environment</TableHead>
                    <TableHead className="text-xs font-semibold uppercase">Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredAgents.map((agent) => (
                    <TableRow key={agent.id} data-testid={`row-agent-${agent.id}`}>
                      <TableCell className="font-semibold">
                        <TooltipProvider>
                          <Tooltip>
                            <TooltipTrigger asChild>
                              <span className="cursor-help">{agent.name}</span>
                            </TooltipTrigger>
                            <TooltipContent className="max-w-xs">
                              <p>{agent.description || "No description available"}</p>
                            </TooltipContent>
                          </Tooltip>
                        </TooltipProvider>
                      </TableCell>
                      <TableCell>
                        <Badge variant={agent.type === "Super Agent" ? "default" : "secondary"}>
                          {agent.type}
                        </Badge>
                      </TableCell>
                      <TableCell className="font-mono text-xs">{agent.version}</TableCell>
                      <TableCell>
                        <Badge variant="outline" className="text-xs">
                          {agent.domain || "N/A"}
                        </Badge>
                      </TableCell>
                      <TableCell>
                        <StatusBadge status={agent.status as any} label="Active" />
                      </TableCell>
                      <TableCell className="text-sm text-muted-foreground">{agent.owner}</TableCell>
                      <TableCell>
                        <Badge variant="outline">{agent.environment}</Badge>
                      </TableCell>
                      <TableCell>
                        <div className="flex gap-2">
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-8 w-8"
                            onClick={() => handleEditAgent(agent)}
                            data-testid={`button-edit-${agent.id}`}
                          >
                            <Pencil className="h-3 w-3" />
                          </Button>
                          <Button variant="ghost" size="icon" className="h-8 w-8" data-testid={`button-view-${agent.id}`}>
                            <ExternalLink className="h-3 w-3" />
                          </Button>
                        </div>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </ScrollArea>
          </CardContent>
        </Card>
      ) : (
        <ScrollArea className="h-[600px]">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {filteredAgents.map((agent) => (
              <Card key={agent.id} className="hover-elevate" data-testid={`card-agent-${agent.id}`}>
                <CardContent className="p-6">
                  <div className="space-y-4">
                    <div className="flex items-start justify-between gap-2">
                      <div className="flex-1 min-w-0">
                        <TooltipProvider>
                          <Tooltip>
                            <TooltipTrigger asChild>
                              <h3 className="font-semibold text-base truncate cursor-help">{agent.name}</h3>
                            </TooltipTrigger>
                            <TooltipContent className="max-w-xs">
                              <p>{agent.description || "No description available"}</p>
                            </TooltipContent>
                          </Tooltip>
                        </TooltipProvider>
                        <p className="text-xs text-muted-foreground font-mono">{agent.version}</p>
                      </div>
                      <div className="flex gap-1 shrink-0">
                        <Button
                          variant="ghost"
                          size="icon"
                          className="h-8 w-8"
                          onClick={() => handleEditAgent(agent)}
                          data-testid={`button-card-edit-${agent.id}`}
                        >
                          <Pencil className="h-3 w-3" />
                        </Button>
                      </div>
                    </div>

                    <div className="flex flex-wrap gap-2">
                      <Badge variant={agent.type === "Super Agent" ? "default" : "secondary"}>
                        {agent.type}
                      </Badge>
                      <StatusBadge status={agent.status as any} label="Active" />
                    </div>

                    <div className="space-y-2 text-sm">
                      <div className="flex items-center justify-between">
                        <span className="text-muted-foreground">Owner:</span>
                        <span className="font-medium">{agent.owner}</span>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-muted-foreground">Environment:</span>
                        <Badge variant="outline" className="text-xs">{agent.environment}</Badge>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-muted-foreground">Domain:</span>
                        <Badge variant="outline" className="text-xs">{agent.domain || "N/A"}</Badge>
                      </div>
                    </div>

                    {agent.description && (
                      <div className="pt-2 border-t">
                        <p className="text-xs text-muted-foreground line-clamp-2">
                          {agent.description}
                        </p>
                      </div>
                    )}

                    {agent.linkedTo && agent.linkedTo.length > 0 && (
                      <div className="pt-2">
                        <p className="text-xs text-muted-foreground mb-1">Linked to:</p>
                        <div className="flex flex-wrap gap-1">
                          {agent.linkedTo.map((linked, idx) => (
                            <Badge key={idx} variant="outline" className="text-xs">
                              {linked}
                            </Badge>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </ScrollArea>
      )}

      {/* Edit Agent Dialog */}
      <Dialog open={editDialogOpen} onOpenChange={setEditDialogOpen}>
        <DialogContent className="sm:max-w-2xl">
          <DialogHeader>
            <DialogTitle>Edit Agent Metadata</DialogTitle>
            <DialogDescription>
              Update agent information, domain, and linked super agents
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4 py-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="edit-agent-name">Agent Name</Label>
                <Input
                  id="edit-agent-name"
                  value={agentName}
                  disabled
                  className="bg-muted"
                  data-testid="input-edit-agent-name"
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="edit-agent-version">Version</Label>
                <Input
                  id="edit-agent-version"
                  placeholder="v1.0.0"
                  value={agentVersion}
                  onChange={(e) => setAgentVersion(e.target.value)}
                  data-testid="input-edit-agent-version"
                />
              </div>
            </div>
            
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="edit-agent-owner">Owner</Label>
                <Input
                  id="edit-agent-owner"
                  placeholder="Platform Team"
                  value={agentOwner}
                  onChange={(e) => setAgentOwner(e.target.value)}
                  data-testid="input-edit-agent-owner"
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="edit-agent-domain">Domain</Label>
                <Input
                  id="edit-agent-domain"
                  placeholder="Development, AI Assistant, etc."
                  value={agentDomain}
                  onChange={(e) => setAgentDomain(e.target.value)}
                  data-testid="input-edit-agent-domain"
                />
              </div>
            </div>

            <div className="space-y-2">
              <Label htmlFor="edit-agent-environment">Environment</Label>
              <Select value={agentEnvironment} onValueChange={setAgentEnvironment}>
                <SelectTrigger id="edit-agent-environment" data-testid="select-edit-agent-environment">
                  <SelectValue placeholder="Select environment" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="PHTN.AI">PHTN.AI</SelectItem>
                  <SelectItem value="Azure Foundry">Azure Foundry</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <Label htmlFor="edit-agent-description">Purpose / Description</Label>
              <Textarea
                id="edit-agent-description"
                placeholder="Describe the agent's purpose and capabilities..."
                value={agentDescription}
                onChange={(e) => setAgentDescription(e.target.value)}
                className="min-h-[80px]"
                data-testid="input-edit-agent-description"
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="edit-linked-agents">Linked Super Agents</Label>
              <Input
                id="edit-linked-agents"
                placeholder="Super Agent Alpha, Super Agent Beta (comma-separated)"
                value={linkedSuperAgents}
                onChange={(e) => setLinkedSuperAgents(e.target.value)}
                data-testid="input-edit-linked-agents"
              />
              <p className="text-xs text-muted-foreground">
                Available Super Agents: {superAgents.map(a => a.name).join(", ") || "None"}
              </p>
            </div>
          </div>
          <DialogFooter>
            <Button variant="secondary" onClick={() => setEditDialogOpen(false)}>
              Cancel
            </Button>
            <Button
              onClick={handleUpdateAgent}
              disabled={!agentVersion || !agentOwner || updateAgentMutation.isPending}
              data-testid="button-update-agent"
            >
              {updateAgentMutation.isPending ? "Updating..." : "Update Agent"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
