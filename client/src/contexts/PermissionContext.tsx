import { createContext, useContext, ReactNode } from "react";
import { useQuery } from "@tanstack/react-query";
import type { SelectUser } from "@shared/schema";

// Mirror permissions from server/rbac.ts
export const PERMISSIONS = {
  // User Management
  CREATE_SUPER_USER_L2: ["Super User Level 1"],
  CREATE_REGULAR_USER: ["Super User Level 1", "Super User Level 2"],
  APPROVE_USER: ["Super User Level 1", "Super User Level 2"],
  DELETE_USER: ["Super User Level 1", "Super User Level 2"],
  UPDATE_USER_ROLE: ["Super User Level 1", "Super User Level 2"],
  VIEW_USERS: ["Super User Level 1", "Super User Level 2", "Admin", "HR"],

  // Agent Management
  CREATE_AGENT: ["Super User Level 1", "Super User Level 2", "Admin", "Manager", "Developer", "Architect"],
  UPDATE_AGENT: ["Super User Level 1", "Super User Level 2", "Admin", "Manager", "Developer", "Architect"],
  DELETE_AGENT: ["Super User Level 1", "Super User Level 2", "Admin"],
  VIEW_AGENTS: ["*"],

  // Tool Management
  CREATE_TOOL: ["Super User Level 1", "Super User Level 2", "Admin", "Developer", "Architect"],
  UPDATE_TOOL: ["Super User Level 1", "Super User Level 2", "Admin", "Developer", "Architect"],
  DELETE_TOOL: ["Super User Level 1", "Super User Level 2", "Admin"],
  VIEW_TOOLS: ["*"],

  // Workflow Management
  CREATE_WORKFLOW: ["Super User Level 1", "Super User Level 2", "Admin", "Manager", "Business Analyst", "Developer", "Architect"],
  UPDATE_WORKFLOW: ["Super User Level 1", "Super User Level 2", "Admin", "Manager", "Business Analyst", "Developer", "Architect"],
  DELETE_WORKFLOW: ["Super User Level 1", "Super User Level 2", "Admin", "Manager"],
  VIEW_WORKFLOWS: ["*"],

  // Knowledge Base
  UPLOAD_DOCUMENT: ["Super User Level 1", "Super User Level 2", "Admin", "HR", "Manager", "Business Analyst"],
  DELETE_DOCUMENT: ["Super User Level 1", "Super User Level 2", "Admin"],
  VIEW_DOCUMENTS: ["*"],

  // Security & Guardrails
  CREATE_POLICY: ["Super User Level 1", "Super User Level 2", "Admin"],
  UPDATE_POLICY: ["Super User Level 1", "Super User Level 2", "Admin"],
  DELETE_POLICY: ["Super User Level 1", "Super User Level 2", "Admin"],
  VIEW_POLICIES: ["Super User Level 1", "Super User Level 2", "Admin", "Manager"],
  VIEW_SECURITY_LOGS: ["Super User Level 1", "Super User Level 2", "Admin"],

  // Dashboards
  VIEW_FINOPS: ["Super User Level 1", "Super User Level 2", "Admin", "Manager", "Business Analyst"],
  VIEW_TECHOPS: ["Super User Level 1", "Super User Level 2", "Admin", "Developer", "Architect", "Engineer"],

  // Roles
  CREATE_ROLE: ["Super User Level 1"],
  UPDATE_ROLE: ["Super User Level 1"],
  DELETE_ROLE: ["Super User Level 1"],
  VIEW_ROLES: ["Super User Level 1", "Super User Level 2", "Admin", "HR"],
} as const;

export type Permission = keyof typeof PERMISSIONS;

interface PermissionContextValue {
  user: SelectUser | null;
  isLoading: boolean;
  hasPermission: (permission: Permission) => boolean;
  isActive: boolean;
  isPending: boolean;
  isSuspended: boolean;
  isSuperUser: boolean;
}

const PermissionContext = createContext<PermissionContextValue | undefined>(undefined);

export function PermissionProvider({ children }: { children: ReactNode }) {
  const { data: user, isLoading } = useQuery<SelectUser | null>({
    queryKey: ["/api/auth/user"],
  });

  const hasPermission = (permission: Permission): boolean => {
    if (!user || user.status !== "active") return false;
    
    const allowedRoles = PERMISSIONS[permission];
    
    // Wildcard - all authenticated users have this permission
    if (allowedRoles.includes("*")) return true;
    
    return allowedRoles.includes(user.role as any);
  };

  const value: PermissionContextValue = {
    user,
    isLoading,
    hasPermission,
    isActive: user?.status === "active",
    isPending: user?.status === "pending",
    isSuspended: user?.status === "suspended",
    isSuperUser: user?.role === "Super User Level 1" || user?.role === "Super User Level 2",
  };

  return (
    <PermissionContext.Provider value={value}>
      {children}
    </PermissionContext.Provider>
  );
}

export function usePermissions() {
  const context = useContext(PermissionContext);
  if (context === undefined) {
    throw new Error("usePermissions must be used within a PermissionProvider");
  }
  return context;
}
