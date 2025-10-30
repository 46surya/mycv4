import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Bot, Wrench, Shield, GripVertical } from 'lucide-react';
import { ScrollArea } from '@/components/ui/scroll-area';
import type { Agent, Tool } from '@shared/schema';

interface WorkflowPaletteProps {
  agents: Agent[];
  tools: Tool[];
}

export default function WorkflowPalette({ agents, tools }: WorkflowPaletteProps) {
  const onDragStart = (event: React.DragEvent, nodeType: string, data: any) => {
    event.dataTransfer.setData('application/reactflow', JSON.stringify({ nodeType, data }));
    event.dataTransfer.effectAllowed = 'move';
  };

  return (
    <Card className="h-full flex flex-col">
      <CardHeader className="pb-3">
        <CardTitle className="text-base">Components</CardTitle>
      </CardHeader>
      <CardContent className="flex-1 overflow-hidden p-0">
        <ScrollArea className="h-full px-4 pb-4">
          <div className="space-y-4">
            {/* Agents Section */}
            <div className="space-y-2">
              <h4 className="text-sm font-semibold text-muted-foreground flex items-center gap-2">
                <Bot className="h-4 w-4" />
                Agents
              </h4>
              <div className="space-y-2">
                {agents.map((agent) => (
                  <div
                    key={agent.id}
                    draggable
                    onDragStart={(e) =>
                      onDragStart(e, 'agentNode', {
                        id: agent.id,
                        label: agent.name,
                        type: agent.type,
                        version: agent.version,
                        environment: agent.environment,
                        description: agent.description,
                      })
                    }
                    className="flex items-center gap-2 rounded-md border border-border p-2 cursor-move hover-elevate active-elevate-2"
                    data-testid={`draggable-agent-${agent.id}`}
                  >
                    <GripVertical className="h-4 w-4 text-muted-foreground" />
                    <div className="flex-1 min-w-0">
                      <p className="text-xs font-medium truncate">{agent.name}</p>
                      <div className="flex gap-1 mt-1">
                        <Badge variant="outline" className="text-xs">
                          {agent.type}
                        </Badge>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Tools Section */}
            <div className="space-y-2">
              <h4 className="text-sm font-semibold text-muted-foreground flex items-center gap-2">
                <Wrench className="h-4 w-4" />
                Tools & APIs
              </h4>
              <div className="space-y-2">
                {tools.map((tool) => (
                  <div
                    key={tool.id}
                    draggable
                    onDragStart={(e) =>
                      onDragStart(e, 'toolNode', {
                        id: tool.id,
                        label: tool.name,
                        type: tool.type,
                        version: tool.version,
                        provider: tool.provider,
                        description: tool.description,
                      })
                    }
                    className="flex items-center gap-2 rounded-md border border-border p-2 cursor-move hover-elevate active-elevate-2"
                    data-testid={`draggable-tool-${tool.id}`}
                  >
                    <GripVertical className="h-4 w-4 text-muted-foreground" />
                    <div className="flex-1 min-w-0">
                      <p className="text-xs font-medium truncate">{tool.name}</p>
                      <div className="flex gap-1 mt-1">
                        <Badge variant="outline" className="text-xs">
                          {tool.type}
                        </Badge>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Guardrails Section */}
            <div className="space-y-2">
              <h4 className="text-sm font-semibold text-muted-foreground flex items-center gap-2">
                <Shield className="h-4 w-4" />
                Guardrails
              </h4>
              <div className="space-y-2">
                {/* Predefined guardrails */}
                {[
                  { id: 'gr-1', name: 'PII Protection', policy: 'Data Privacy' },
                  { id: 'gr-2', name: 'Content Moderation', policy: 'Safety' },
                  { id: 'gr-3', name: 'Rate Limiting', policy: 'Performance' },
                  { id: 'gr-4', name: 'Access Control', policy: 'Security' },
                ].map((guardrail) => (
                  <div
                    key={guardrail.id}
                    draggable
                    onDragStart={(e) =>
                      onDragStart(e, 'guardrailNode', {
                        id: guardrail.id,
                        label: guardrail.name,
                        policy: guardrail.policy,
                      })
                    }
                    className="flex items-center gap-2 rounded-md border border-border p-2 cursor-move hover-elevate active-elevate-2"
                    data-testid={`draggable-guardrail-${guardrail.id}`}
                  >
                    <GripVertical className="h-4 w-4 text-muted-foreground" />
                    <div className="flex-1 min-w-0">
                      <p className="text-xs font-medium truncate">{guardrail.name}</p>
                      <div className="flex gap-1 mt-1">
                        <Badge variant="outline" className="text-xs">
                          {guardrail.policy}
                        </Badge>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </ScrollArea>
      </CardContent>
    </Card>
  );
}
