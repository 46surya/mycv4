import { useQuery, useMutation } from "@tanstack/react-query";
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
} from "@/components/ui/dialog";
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Plus, ExternalLink, Pencil } from "lucide-react";
import { ScrollArea } from "@/components/ui/scroll-area";
import {
  Tooltip,
  TooltipContent,
  TooltipProvider,
  TooltipTrigger,
} from "@/components/ui/tooltip";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { insertToolSchema } from "@shared/schema";
import type { Tool, InsertTool } from "@shared/schema";
import { z } from "zod";
import { apiRequest, queryClient } from "@/lib/queryClient";
import { useToast } from "@/hooks/use-toast";
import { useState } from "react";

const editToolSchema = insertToolSchema.extend({
  id: z.number(),
});

type EditToolForm = z.infer<typeof editToolSchema>;

export default function CatalogToolsPage() {
  const { toast } = useToast();
  const [editingTool, setEditingTool] = useState<Tool | null>(null);
  const [addDialogOpen, setAddDialogOpen] = useState(false);
  const [searchText, setSearchText] = useState("");
  const [typeFilter, setTypeFilter] = useState("all");
  const [providerFilter, setProviderFilter] = useState("all");
  const [statusFilter, setStatusFilter] = useState("all");

  const { data: tools = [], isLoading } = useQuery<Tool[]>({
    queryKey: ["/api/tools"],
  });

  const uniqueToolTypes = Array.from(new Set(tools.map(t => t.type))).sort();
  const uniqueProviders = Array.from(new Set(tools.map(t => t.provider))).sort();
  const uniqueStatuses = Array.from(new Set(tools.map(t => t.status))).sort();

  const filteredTools = tools.filter((tool) => {
    const matchesSearch =
      searchText === "" ||
      tool.name.toLowerCase().includes(searchText.toLowerCase()) ||
      tool.provider.toLowerCase().includes(searchText.toLowerCase()) ||
      tool.endpoint.toLowerCase().includes(searchText.toLowerCase()) ||
      (tool.description && tool.description.toLowerCase().includes(searchText.toLowerCase()));

    const matchesType = typeFilter === "all" || tool.type === typeFilter;
    const matchesProvider = providerFilter === "all" || tool.provider === providerFilter;
    const matchesStatus = statusFilter === "all" || tool.status === statusFilter;

    return matchesSearch && matchesType && matchesProvider && matchesStatus;
  });

  const updateMutation = useMutation({
    mutationFn: async (data: EditToolForm) => {
      const { id, ...updateData } = data;
      return apiRequest("PATCH", `/api/tools/${id}`, updateData);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["/api/tools"] });
      setEditingTool(null);
      toast({
        title: "Success",
        description: "Tool metadata updated successfully",
      });
    },
    onError: () => {
      toast({
        title: "Error",
        description: "Failed to update tool metadata",
        variant: "destructive",
      });
    },
  });

  const createMutation = useMutation({
    mutationFn: async (data: InsertTool) => {
      return apiRequest("POST", "/api/tools", data);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["/api/tools"] });
      setAddDialogOpen(false);
      toast({
        title: "Success",
        description: "Tool added successfully",
      });
    },
    onError: () => {
      toast({
        title: "Error",
        description: "Failed to add tool",
        variant: "destructive",
      });
    },
  });

  const editForm = useForm<EditToolForm>({
    resolver: zodResolver(editToolSchema),
    values: editingTool
      ? {
          id: editingTool.id,
          name: editingTool.name,
          type: editingTool.type,
          version: editingTool.version,
          status: editingTool.status,
          provider: editingTool.provider,
          endpoint: editingTool.endpoint,
          description: editingTool.description || "",
        }
      : undefined,
  });

  const addForm = useForm<InsertTool>({
    resolver: zodResolver(insertToolSchema),
    defaultValues: {
      name: "",
      type: "API",
      version: "v1.0.0",
      status: "active",
      provider: "",
      endpoint: "",
      description: "",
    },
  });

  const handleEditSubmit = (data: EditToolForm) => {
    updateMutation.mutate(data);
  };

  const handleAddSubmit = (data: InsertTool) => {
    createMutation.mutate(data);
  };
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Tools & APIs Catalog</h1>
          <p className="text-sm text-muted-foreground">Manage third-party tool integrations</p>
        </div>
        <Button data-testid="button-add-tool" onClick={() => setAddDialogOpen(true)}>
          <Plus className="mr-2 h-4 w-4" />
          Add Tool
        </Button>
      </div>

      <FilterBar
        searchPlaceholder="Search tools by name, provider, or endpoint..."
        searchValue={searchText}
        onSearchChange={setSearchText}
        filters={[
          {
            label: "Type",
            options: [
              { value: "all", label: "All Types" },
              ...uniqueToolTypes.map(type => ({ value: type, label: type })),
            ],
            value: typeFilter,
            onChange: setTypeFilter,
          },
          {
            label: "Provider",
            options: [
              { value: "all", label: "All Providers" },
              ...uniqueProviders.map(provider => ({ value: provider, label: provider })),
            ],
            value: providerFilter,
            onChange: setProviderFilter,
          },
          {
            label: "Status",
            options: [
              { value: "all", label: "All Statuses" },
              ...uniqueStatuses.map(status => ({ value: status, label: status.charAt(0).toUpperCase() + status.slice(1) })),
            ],
            value: statusFilter,
            onChange: setStatusFilter,
          },
        ]}
        onReset={() => {
          setSearchText("");
          setTypeFilter("all");
          setProviderFilter("all");
          setStatusFilter("all");
        }}
      />

      <Card>
        <CardContent className="p-0">
          <ScrollArea className="h-[600px]">
            {isLoading ? (
              <div className="flex h-64 items-center justify-center">
                <p className="text-sm text-muted-foreground">Loading tools...</p>
              </div>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead className="text-xs font-semibold uppercase">Name</TableHead>
                    <TableHead className="text-xs font-semibold uppercase">Type</TableHead>
                    <TableHead className="text-xs font-semibold uppercase">Version</TableHead>
                    <TableHead className="text-xs font-semibold uppercase">Status</TableHead>
                    <TableHead className="text-xs font-semibold uppercase">Provider</TableHead>
                    <TableHead className="text-xs font-semibold uppercase">Endpoint</TableHead>
                    <TableHead className="text-xs font-semibold uppercase">Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredTools.map((tool) => (
                    <TableRow key={tool.id} data-testid={`row-tool-${tool.id}`}>
                      <TableCell className="font-semibold">
                        <TooltipProvider>
                          <Tooltip>
                            <TooltipTrigger asChild>
                              <span className="cursor-help">{tool.name}</span>
                            </TooltipTrigger>
                            <TooltipContent className="max-w-xs">
                              <p>{tool.description || "No description available"}</p>
                            </TooltipContent>
                          </Tooltip>
                        </TooltipProvider>
                      </TableCell>
                      <TableCell>
                        <Badge variant="secondary">{tool.type}</Badge>
                      </TableCell>
                      <TableCell className="font-mono text-xs">{tool.version}</TableCell>
                      <TableCell>
                        <StatusBadge status={tool.status as any} />
                      </TableCell>
                      <TableCell>
                        <Badge variant="outline">{tool.provider}</Badge>
                      </TableCell>
                      <TableCell className="font-mono text-xs text-muted-foreground">
                        {tool.endpoint}
                      </TableCell>
                      <TableCell>
                        <div className="flex gap-2">
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-8 w-8"
                            data-testid={`button-edit-${tool.id}`}
                            onClick={() => setEditingTool(tool)}
                          >
                            <Pencil className="h-3 w-3" />
                          </Button>
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-8 w-8"
                            data-testid={`button-view-${tool.id}`}
                            onClick={() => window.open(tool.endpoint, "_blank")}
                          >
                            <ExternalLink className="h-3 w-3" />
                          </Button>
                        </div>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            )}
          </ScrollArea>
        </CardContent>
      </Card>

      {/* Edit Tool Dialog */}
      <Dialog open={!!editingTool} onOpenChange={(open) => !open && setEditingTool(null)}>
        <DialogContent className="max-w-2xl" data-testid="dialog-edit-tool">
          <DialogHeader>
            <DialogTitle>Edit Tool Metadata</DialogTitle>
            <DialogDescription>
              Update tool information, version, status, and configuration
            </DialogDescription>
          </DialogHeader>
          <Form {...editForm}>
            <form onSubmit={editForm.handleSubmit(handleEditSubmit)} className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <FormField
                  control={editForm.control}
                  name="name"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Tool Name</FormLabel>
                      <FormControl>
                        <Input {...field} data-testid="input-tool-name" />
                      </FormControl>
                      <FormMessage />
                    </FormItem>
                  )}
                />
                <FormField
                  control={editForm.control}
                  name="type"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Type</FormLabel>
                      <Select onValueChange={field.onChange} value={field.value}>
                        <FormControl>
                          <SelectTrigger data-testid="select-tool-type">
                            <SelectValue />
                          </SelectTrigger>
                        </FormControl>
                        <SelectContent>
                          <SelectItem value="API">API</SelectItem>
                          <SelectItem value="SDK">SDK</SelectItem>
                          <SelectItem value="Webhook">Webhook</SelectItem>
                          <SelectItem value="Tool Agent">Tool Agent</SelectItem>
                        </SelectContent>
                      </Select>
                      <FormMessage />
                    </FormItem>
                  )}
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <FormField
                  control={editForm.control}
                  name="version"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Version</FormLabel>
                      <FormControl>
                        <Input {...field} placeholder="v1.0.0" data-testid="input-tool-version" />
                      </FormControl>
                      <FormMessage />
                    </FormItem>
                  )}
                />
                <FormField
                  control={editForm.control}
                  name="status"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Status</FormLabel>
                      <Select onValueChange={field.onChange} value={field.value}>
                        <FormControl>
                          <SelectTrigger data-testid="select-tool-status">
                            <SelectValue />
                          </SelectTrigger>
                        </FormControl>
                        <SelectContent>
                          <SelectItem value="active">Active</SelectItem>
                          <SelectItem value="inactive">Inactive</SelectItem>
                          <SelectItem value="deprecated">Deprecated</SelectItem>
                        </SelectContent>
                      </Select>
                      <FormMessage />
                    </FormItem>
                  )}
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <FormField
                  control={editForm.control}
                  name="provider"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Provider</FormLabel>
                      <FormControl>
                        <Input {...field} placeholder="GitHub, Jira, Slack..." data-testid="input-tool-provider" />
                      </FormControl>
                      <FormMessage />
                    </FormItem>
                  )}
                />
                <FormField
                  control={editForm.control}
                  name="endpoint"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Endpoint</FormLabel>
                      <FormControl>
                        <Input {...field} placeholder="https://api.example.com" data-testid="input-tool-endpoint" />
                      </FormControl>
                      <FormMessage />
                    </FormItem>
                  )}
                />
              </div>

              <FormField
                control={editForm.control}
                name="description"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Description</FormLabel>
                    <FormControl>
                      <Textarea
                        {...field}
                        value={field.value || ""}
                        placeholder="Describe what this tool does and how it integrates..."
                        rows={3}
                        data-testid="input-tool-description"
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <DialogFooter>
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => setEditingTool(null)}
                  data-testid="button-cancel-edit"
                >
                  Cancel
                </Button>
                <Button
                  type="submit"
                  disabled={updateMutation.isPending}
                  data-testid="button-save-tool"
                >
                  {updateMutation.isPending ? "Saving..." : "Save Changes"}
                </Button>
              </DialogFooter>
            </form>
          </Form>
        </DialogContent>
      </Dialog>

      {/* Add Tool Dialog */}
      <Dialog open={addDialogOpen} onOpenChange={setAddDialogOpen}>
        <DialogContent className="max-w-2xl" data-testid="dialog-add-tool">
          <DialogHeader>
            <DialogTitle>Add New Tool</DialogTitle>
            <DialogDescription>
              Register a new third-party tool or API integration
            </DialogDescription>
          </DialogHeader>
          <Form {...addForm}>
            <form onSubmit={addForm.handleSubmit(handleAddSubmit)} className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <FormField
                  control={addForm.control}
                  name="name"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Tool Name</FormLabel>
                      <FormControl>
                        <Input {...field} data-testid="input-new-tool-name" />
                      </FormControl>
                      <FormMessage />
                    </FormItem>
                  )}
                />
                <FormField
                  control={addForm.control}
                  name="type"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Type</FormLabel>
                      <Select onValueChange={field.onChange} value={field.value}>
                        <FormControl>
                          <SelectTrigger data-testid="select-new-tool-type">
                            <SelectValue />
                          </SelectTrigger>
                        </FormControl>
                        <SelectContent>
                          <SelectItem value="API">API</SelectItem>
                          <SelectItem value="SDK">SDK</SelectItem>
                          <SelectItem value="Webhook">Webhook</SelectItem>
                          <SelectItem value="Tool Agent">Tool Agent</SelectItem>
                        </SelectContent>
                      </Select>
                      <FormMessage />
                    </FormItem>
                  )}
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <FormField
                  control={addForm.control}
                  name="version"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Version</FormLabel>
                      <FormControl>
                        <Input {...field} placeholder="v1.0.0" data-testid="input-new-tool-version" />
                      </FormControl>
                      <FormMessage />
                    </FormItem>
                  )}
                />
                <FormField
                  control={addForm.control}
                  name="status"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Status</FormLabel>
                      <Select onValueChange={field.onChange} value={field.value}>
                        <FormControl>
                          <SelectTrigger data-testid="select-new-tool-status">
                            <SelectValue />
                          </SelectTrigger>
                        </FormControl>
                        <SelectContent>
                          <SelectItem value="active">Active</SelectItem>
                          <SelectItem value="inactive">Inactive</SelectItem>
                          <SelectItem value="deprecated">Deprecated</SelectItem>
                        </SelectContent>
                      </Select>
                      <FormMessage />
                    </FormItem>
                  )}
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <FormField
                  control={addForm.control}
                  name="provider"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Provider</FormLabel>
                      <FormControl>
                        <Input {...field} placeholder="GitHub, Jira, Slack..." data-testid="input-new-tool-provider" />
                      </FormControl>
                      <FormMessage />
                    </FormItem>
                  )}
                />
                <FormField
                  control={addForm.control}
                  name="endpoint"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Endpoint</FormLabel>
                      <FormControl>
                        <Input {...field} placeholder="https://api.example.com" data-testid="input-new-tool-endpoint" />
                      </FormControl>
                      <FormMessage />
                    </FormItem>
                  )}
                />
              </div>

              <FormField
                control={addForm.control}
                name="description"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Description</FormLabel>
                    <FormControl>
                      <Textarea
                        {...field}
                        value={field.value || ""}
                        placeholder="Describe what this tool does and how it integrates..."
                        rows={3}
                        data-testid="input-new-tool-description"
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <DialogFooter>
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => {
                    setAddDialogOpen(false);
                    addForm.reset();
                  }}
                  data-testid="button-cancel-add"
                >
                  Cancel
                </Button>
                <Button
                  type="submit"
                  disabled={createMutation.isPending}
                  data-testid="button-create-tool"
                >
                  {createMutation.isPending ? "Adding..." : "Add Tool"}
                </Button>
              </DialogFooter>
            </form>
          </Form>
        </DialogContent>
      </Dialog>
    </div>
  );
}
