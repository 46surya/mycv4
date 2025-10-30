import { memo } from 'react';
import { Handle, Position, NodeProps } from 'reactflow';
import { Card } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Shield } from 'lucide-react';

export default memo(function GuardrailNode({ data, selected }: NodeProps) {
  return (
    <div data-testid={`node-guardrail-${data.id}`}>
      <Handle type="target" position={Position.Top} className="w-3 h-3" />
      <Card
        className={`min-w-[200px] ${
          selected ? 'ring-2 ring-primary' : ''
        }`}
      >
        <div className="p-3 space-y-2">
          <div className="flex items-start justify-between gap-2">
            <div className="flex items-center gap-2">
              <div className="flex h-8 w-8 items-center justify-center rounded-md bg-orange-500/10">
                <Shield className="h-4 w-4 text-orange-600 dark:text-orange-400" />
              </div>
              <div className="flex-1">
                <h4 className="font-semibold text-sm leading-tight">{data.label || 'Guardrail'}</h4>
                {data.version && (
                  <p className="text-xs text-muted-foreground font-mono">{data.version}</p>
                )}
              </div>
            </div>
          </div>
          <div className="flex flex-wrap gap-1">
            <Badge variant="outline" className="text-xs">
              Guardrail
            </Badge>
            {data.policy && (
              <Badge variant="secondary" className="text-xs">
                {data.policy}
              </Badge>
            )}
          </div>
          {data.description && (
            <p className="text-xs text-muted-foreground line-clamp-2">{data.description}</p>
          )}
        </div>
      </Card>
      <Handle type="source" position={Position.Bottom} className="w-3 h-3" />
    </div>
  );
});
