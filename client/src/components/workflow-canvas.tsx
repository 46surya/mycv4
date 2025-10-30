import { useCallback, useState, useEffect, useRef } from 'react';
import ReactFlow, {
  MiniMap,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  addEdge,
  Connection,
  Edge,
  Node,
  NodeTypes,
  BackgroundVariant,
  Panel,
  useReactFlow,
  ReactFlowProvider,
} from 'reactflow';
import 'reactflow/dist/style.css';
import { Button } from '@/components/ui/button';
import { Save, Play, Trash2 } from 'lucide-react';
import AgentNode from './workflow-nodes/agent-node';
import ToolNode from './workflow-nodes/tool-node';
import GuardrailNode from './workflow-nodes/guardrail-node';

const nodeTypes: NodeTypes = {
  agentNode: AgentNode,
  toolNode: ToolNode,
  guardrailNode: GuardrailNode,
};

interface WorkflowCanvasProps {
  workflowId: number | null;
  initialNodes?: Node[];
  initialEdges?: Edge[];
  onSave?: (nodes: Node[], edges: Edge[]) => void;
  onRun?: () => void;
}

function WorkflowCanvasInner({
  workflowId,
  initialNodes = [],
  initialEdges = [],
  onSave,
  onRun,
}: WorkflowCanvasProps) {
  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges);
  const [hasChanges, setHasChanges] = useState(false);
  const prevWorkflowIdRef = useRef(workflowId);
  const isLoadingRef = useRef(true);
  const reactFlowInstance = useReactFlow();
  const reactFlowWrapper = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const workflowChanged = prevWorkflowIdRef.current !== workflowId;
    
    if (workflowChanged) {
      console.log('[Canvas] Workflow changed to:', workflowId, 'loading nodes:', initialNodes.length);
      isLoadingRef.current = true;
      setNodes(initialNodes);
      setEdges(initialEdges);
      setHasChanges(false);
      prevWorkflowIdRef.current = workflowId;
    }
    
    const timer = setTimeout(() => {
      console.log('[Canvas] Initial load complete, enabling change detection');
      isLoadingRef.current = false;
    }, 500);
    
    return () => clearTimeout(timer);
  }, [workflowId, initialNodes, initialEdges, setNodes, setEdges]);

  const onConnect = useCallback(
    (params: Connection | Edge) => {
      setEdges((eds) => addEdge(params, eds));
      setHasChanges(true);
    },
    [setEdges]
  );

  const handleNodesChange = useCallback(
    (changes: any) => {
      onNodesChange(changes);
      if (!isLoadingRef.current) {
        setHasChanges(true);
      }
    },
    [onNodesChange]
  );

  const handleEdgesChange = useCallback(
    (changes: any) => {
      onEdgesChange(changes);
      if (!isLoadingRef.current) {
        setHasChanges(true);
      }
    },
    [onEdgesChange]
  );

  const handleSave = useCallback(() => {
    if (onSave) {
      onSave(nodes, edges);
      setHasChanges(false);
    }
  }, [nodes, edges, onSave]);

  const handleClear = useCallback(() => {
    setNodes([]);
    setEdges([]);
    setHasChanges(true);
  }, [setNodes, setEdges]);

  const onDrop = useCallback(
    (event: React.DragEvent) => {
      event.preventDefault();

      const data = event.dataTransfer.getData('application/reactflow');
      if (!data) {
        console.log('[Canvas] No drag data');
        return;
      }

      const { nodeType, data: nodeData } = JSON.parse(data);
      console.log('[Canvas] Dropping node type:', nodeType, 'data:', nodeData);

      const position = reactFlowInstance.screenToFlowPosition({
        x: event.clientX,
        y: event.clientY,
      });

      const newNode: Node = {
        id: `${nodeType}-${Date.now()}`,
        type: nodeType,
        position,
        data: nodeData,
      };

      console.log('[Canvas] Adding node:', newNode.id, 'position:', position);
      setNodes((nds) => {
        const updated = [...nds, newNode];
        console.log('[Canvas] Total nodes after add:', updated.length);
        return updated;
      });
      setHasChanges(true);
    },
    [reactFlowInstance, setNodes]
  );

  const onDragOver = useCallback((event: React.DragEvent) => {
    event.preventDefault();
    event.dataTransfer.dropEffect = 'move';
  }, []);

  return (
    <div
      ref={reactFlowWrapper}
      className="h-full w-full relative"
    >
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={handleNodesChange}
        onEdgesChange={handleEdgesChange}
        onConnect={onConnect}
        onDrop={onDrop}
        onDragOver={onDragOver}
        nodeTypes={nodeTypes}
        fitView
        className="bg-background"
        data-testid="workflow-canvas"
      >
        <Controls className="border border-border" />
        <MiniMap className="border border-border" />
        <Background variant={BackgroundVariant.Dots} gap={16} size={1} />
        <Panel position="top-right" className="space-x-2">
          {hasChanges && (
            <span className="inline-flex items-center rounded-md bg-yellow-500/10 px-2 py-1 text-xs font-medium text-yellow-700 dark:text-yellow-400 border border-yellow-500/20">
              Unsaved changes
            </span>
          )}
          <Button
            size="sm"
            variant="outline"
            onClick={handleClear}
            data-testid="button-clear-canvas"
          >
            <Trash2 className="h-4 w-4 mr-2" />
            Clear
          </Button>
          <Button
            size="sm"
            variant="outline"
            onClick={handleSave}
            disabled={!hasChanges}
            data-testid="button-save-workflow"
          >
            <Save className="h-4 w-4 mr-2" />
            Save
          </Button>
          {onRun && (
            <Button
              size="sm"
              onClick={onRun}
              data-testid="button-run-workflow"
            >
              <Play className="h-4 w-4 mr-2" />
              Run
            </Button>
          )}
        </Panel>
      </ReactFlow>
    </div>
  );
}

export default function WorkflowCanvas(props: WorkflowCanvasProps) {
  return (
    <ReactFlowProvider>
      <WorkflowCanvasInner {...props} />
    </ReactFlowProvider>
  );
}
