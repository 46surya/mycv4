import { memo } from 'react';
import { Handle, Position, NodeProps } from 'reactflow';
import { Card } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Wrench } from 'lucide-react';

export default memo(function ToolNode({ data, selected }: NodeProps) {
  return (
    <div data-testid={`node-tool-${data.id}`}>
      <Handle type="target" position={Position.Top} className="w-3 h-3" />
      <Card
        className={`min-w-[200px] ${
          selected ? 'ring-2 ring-primary' : ''
        }`}
      >
        <div className="p-3 space-y-2">
          <div className="flex items-start justify-between gap-2">
            <div className="flex items-center gap-2">
              <div className="flex h-8 w-8 items-center justify-center rounded-md bg-purple-500/10">
                <Wrench className="h-4 w-4 text-purple-600 dark:text-purple-400" />
              </div>
              <div className="flex-1">
                <h4 className="font-semibold text-sm leading-tight">{data.label || 'Tool'}</h4>
                {data.version && (
                  <p className="text-xs text-muted-foreground font-mono">{data.version}</p>
                )}
              </div>
            </div>
          </div>
          <div className="flex flex-wrap gap-1">
            <Badge variant="outline" className="text-xs">
              {data.type || 'Tool'}
            </Badge>
            {data.provider && (
              <Badge variant="secondary" className="text-xs">
                {data.provider}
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
