import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { apiRequest, queryClient } from "@/lib/queryClient";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Loader2, Sparkles, Bot, Wrench, CheckCircle2, AlertCircle } from "lucide-react";
import { useToast } from "@/hooks/use-toast";
import { ScrollArea } from "@/components/ui/scroll-area";

interface OrchestrationStep {
  type: "info" | "success" | "error" | "creating";
  message: string;
  details?: string;
}

interface OrchestrationResult {
  superAgent: {
    name: string;
    description: string;
    created: boolean;
  };
  subAgents: Array<{
    name: string;
    description: string;
    created: boolean;
  }>;
  tools: Array<{
    name: string;
    description: string;
    created: boolean;
  }>;
  steps: OrchestrationStep[];
}

export default function LetsDoItPage() {
  const [prompt, setPrompt] = useState("");
  const [result, setResult] = useState<OrchestrationResult | null>(null);
  const { toast } = useToast();

  const orchestrateMutation = useMutation({
    mutationFn: async (userPrompt: string) => {
      const response = await apiRequest("POST", "/api/orchestrate", { prompt: userPrompt });
      return response.json();
    },
    onSuccess: (data: OrchestrationResult) => {
      setResult(data);
      queryClient.invalidateQueries({ queryKey: ["/api/agents"] });
      queryClient.invalidateQueries({ queryKey: ["/api/tools"] });
      toast({
        title: "Orchestration Complete!",
        description: `Created ${data.superAgent.name} with ${data.subAgents.length} sub-agents and ${data.tools.length} tools`,
      });
    },
    onError: (error: any) => {
      const errorMessage = error.message || "Failed to orchestrate your request";
      
      // Show detailed error in UI
      setResult({
        superAgent: { name: "", description: "", created: false },
        subAgents: [],
        tools: [],
        steps: [
          {
            type: "error",
            message: "Orchestration Failed",
            details: errorMessage,
          },
        ],
      });
      
      toast({
        title: "Orchestration Failed",
        description: errorMessage,
        variant: "destructive",
      });
    },
  });

  const handleSubmit = () => {
    if (!prompt.trim()) {
      toast({
        title: "Empty Prompt",
        description: "Please describe what you want to do",
        variant: "destructive",
      });
      return;
    }
    setResult(null);
    orchestrateMutation.mutate(prompt);
  };

  const handleReset = () => {
    setPrompt("");
    setResult(null);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold flex items-center gap-2">
          <Sparkles className="h-6 w-6 text-primary" />
          Let's do it!
        </h1>
        <p className="text-sm text-muted-foreground">
          Describe what you want to accomplish, and we'll orchestrate the perfect AI agents for you
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">What would you like to do?</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <Textarea
            placeholder="E.g., 'Analyze customer feedback from our support tickets and create a weekly summary report with sentiment analysis and key issues'"
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            rows={5}
            className="resize-none"
            disabled={orchestrateMutation.isPending}
            data-testid="textarea-prompt"
          />
          <div className="flex gap-2">
            <Button
              onClick={handleSubmit}
              disabled={orchestrateMutation.isPending || !prompt.trim()}
              className="min-w-32"
              data-testid="button-orchestrate"
            >
              {orchestrateMutation.isPending ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Orchestrating...
                </>
              ) : (
                <>
                  <Sparkles className="mr-2 h-4 w-4" />
                  Let's do it!
                </>
              )}
            </Button>
            {(result || orchestrateMutation.isPending) && (
              <Button
                variant="outline"
                onClick={handleReset}
                disabled={orchestrateMutation.isPending}
                data-testid="button-reset"
              >
                Start Over
              </Button>
            )}
          </div>
        </CardContent>
      </Card>

      {orchestrateMutation.isPending && (
        <Card>
          <CardHeader>
            <CardTitle className="text-base flex items-center gap-2">
              <Loader2 className="h-4 w-4 animate-spin" />
              Orchestrating your request...
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <div className="h-2 w-2 rounded-full bg-primary animate-pulse" />
                Analyzing your requirements
              </div>
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <div className="h-2 w-2 rounded-full bg-primary animate-pulse" />
                Searching for matching agents
              </div>
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <div className="h-2 w-2 rounded-full bg-primary animate-pulse" />
                Creating agent hierarchy
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {result && (
        <div className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="text-base flex items-center gap-2">
                <CheckCircle2 className="h-5 w-5 text-green-600" />
                Orchestration Complete
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              {/* Super Agent */}
              <div>
                <div className="flex items-center gap-2 mb-3">
                  <Bot className="h-5 w-5 text-primary" />
                  <h3 className="font-semibold">Super Agent</h3>
                </div>
                <Card className="border-primary/20">
                  <CardContent className="p-4">
                    <div className="flex items-start justify-between gap-4">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-1">
                          <h4 className="font-semibold">{result.superAgent.name}</h4>
                          {result.superAgent.created ? (
                            <Badge variant="default" className="bg-green-500/10 text-green-700 dark:text-green-400 border-green-500/20">
                              Created
                            </Badge>
                          ) : (
                            <Badge variant="secondary">Existing</Badge>
                          )}
                        </div>
                        <p className="text-sm text-muted-foreground">{result.superAgent.description}</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </div>

              {/* Sub Agents */}
              {result.subAgents.length > 0 && (
                <div>
                  <div className="flex items-center gap-2 mb-3">
                    <Bot className="h-4 w-4 text-muted-foreground" />
                    <h3 className="font-semibold">Sub Agents ({result.subAgents.length})</h3>
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    {result.subAgents.map((agent, idx) => (
                      <Card key={idx}>
                        <CardContent className="p-4">
                          <div className="flex items-start justify-between gap-2 mb-2">
                            <h4 className="font-medium text-sm">{agent.name}</h4>
                            {agent.created ? (
                              <Badge variant="default" className="bg-green-500/10 text-green-700 dark:text-green-400 border-green-500/20 text-xs">
                                Created
                              </Badge>
                            ) : (
                              <Badge variant="secondary" className="text-xs">Existing</Badge>
                            )}
                          </div>
                          <p className="text-xs text-muted-foreground">{agent.description}</p>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                </div>
              )}

              {/* Tools */}
              {result.tools.length > 0 && (
                <div>
                  <div className="flex items-center gap-2 mb-3">
                    <Wrench className="h-4 w-4 text-muted-foreground" />
                    <h3 className="font-semibold">Tools Connected ({result.tools.length})</h3>
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    {result.tools.map((tool, idx) => (
                      <Card key={idx}>
                        <CardContent className="p-4">
                          <div className="flex items-start justify-between gap-2 mb-2">
                            <h4 className="font-medium text-sm">{tool.name}</h4>
                            {tool.created ? (
                              <Badge variant="default" className="bg-green-500/10 text-green-700 dark:text-green-400 border-green-500/20 text-xs">
                                Connected
                              </Badge>
                            ) : (
                              <Badge variant="secondary" className="text-xs">Existing</Badge>
                            )}
                          </div>
                          <p className="text-xs text-muted-foreground">{tool.description}</p>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Orchestration Steps */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Orchestration Log</CardTitle>
            </CardHeader>
            <CardContent>
              <ScrollArea className="h-64">
                <div className="space-y-2">
                  {result.steps.map((step, idx) => (
                    <div
                      key={idx}
                      className="flex items-start gap-3 p-3 rounded-md border"
                      data-testid={`step-${idx}`}
                    >
                      {step.type === "success" && <CheckCircle2 className="h-4 w-4 text-green-600 mt-0.5" />}
                      {step.type === "error" && <AlertCircle className="h-4 w-4 text-red-600 mt-0.5" />}
                      {step.type === "creating" && <Loader2 className="h-4 w-4 text-primary mt-0.5 animate-spin" />}
                      {step.type === "info" && <div className="h-4 w-4 mt-0.5 rounded-full border-2 border-primary" />}
                      <div className="flex-1">
                        <p className="text-sm font-medium">{step.message}</p>
                        {step.details && <p className="text-xs text-muted-foreground mt-1">{step.details}</p>}
                      </div>
                    </div>
                  ))}
                </div>
              </ScrollArea>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
