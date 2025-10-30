import { Badge } from "@/components/ui/badge";
import { CheckCircle, XCircle, Clock, AlertCircle, CircleSlash, Archive } from "lucide-react";

type Status = "success" | "error" | "pending" | "warning" | "active" | "inactive" | "deprecated";

interface StatusBadgeProps {
  status: Status;
  label?: string;
}

const statusConfig = {
  success: {
    icon: CheckCircle,
    variant: "default" as const,
    label: "Success",
    className: "bg-green-500/10 text-green-700 dark:text-green-400 border-green-500/20",
  },
  error: {
    icon: XCircle,
    variant: "destructive" as const,
    label: "Error",
    className: "bg-red-500/10 text-red-700 dark:text-red-400 border-red-500/20",
  },
  pending: {
    icon: Clock,
    variant: "secondary" as const,
    label: "Pending",
    className: "bg-yellow-500/10 text-yellow-700 dark:text-yellow-400 border-yellow-500/20",
  },
  warning: {
    icon: AlertCircle,
    variant: "secondary" as const,
    label: "Warning",
    className: "bg-orange-500/10 text-orange-700 dark:text-orange-400 border-orange-500/20",
  },
  active: {
    icon: CheckCircle,
    variant: "default" as const,
    label: "Active",
    className: "bg-green-500/10 text-green-700 dark:text-green-400 border-green-500/20",
  },
  inactive: {
    icon: CircleSlash,
    variant: "secondary" as const,
    label: "Inactive",
    className: "bg-gray-500/10 text-gray-700 dark:text-gray-400 border-gray-500/20",
  },
  deprecated: {
    icon: Archive,
    variant: "secondary" as const,
    label: "Deprecated",
    className: "bg-orange-500/10 text-orange-700 dark:text-orange-400 border-orange-500/20",
  },
};

export function StatusBadge({ status, label }: StatusBadgeProps) {
  const config = statusConfig[status];
  const Icon = config.icon;

  return (
    <Badge variant={config.variant} className={`gap-1 ${config.className}`} data-testid={`status-${status}`}>
      <Icon className="h-3 w-3" />
      <span>{label || config.label}</span>
    </Badge>
  );
}
