import type { Request, Response, NextFunction } from "express";

// Role hierarchy levels
export const ROLE_HIERARCHY = {
  "Super User Level 1": 1, // Organization Admin
  "Super User Level 2": 2, // Department Admin
  "Admin": 3,
  "HR": 4,
  "Manager": 4,
  "Business Analyst": 5,
  "Developer": 5,
  "Architect": 5,
  "Engineer": 5,
  "Viewer": 6,
} as const;

// Permission definitions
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
  VIEW_AGENTS: ["*"], // All authenticated users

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

// Check if user has permission
export function hasPermission(userRole: string | null | undefined, permission: Permission): boolean {
  if (!userRole) return false;

  const allowedRoles = PERMISSIONS[permission];

  // Wildcard - all authenticated users have this permission
  if (allowedRoles.includes("*")) return true;

  return allowedRoles.includes(userRole as any);
}

// Middleware to require authentication
export function requireAuth(req: Request, res: Response, next: NextFunction) {
  if (!req.isAuthenticated || !req.isAuthenticated()) {
    return res.status(401).json({ error: "Authentication required" });
  }
  next();
}

// Middleware to require specific permission (with database user status check)
export function requirePermission(permission: keyof typeof PERMISSIONS) {
  return async (req: Request, res: Response, next: NextFunction) => {
    if (!req.isAuthenticated || !req.isAuthenticated()) {
      return res.status(401).json({ error: "Authentication required" });
    }

    const user = req.user as any;
    const userId = user?.claims?.sub;

    if (!userId) {
      return res.status(401).json({ error: "Invalid user" });
    }

    try {
      // Dynamically import storage to avoid circular dependency
      const { storage } = await import("./storage");
      let dbUser = await storage.getUser(userId);

      // Auto-provision user if they don't exist yet
      if (!dbUser) {
        console.log("[RBAC] User not found in storage, auto-provisioning:", userId);
        dbUser = await storage.upsertUser({
          id: user.claims.sub,
          email: user.claims.email,
          firstName: user.claims.first_name,
          lastName: user.claims.last_name,
          profileImageUrl: user.claims.profile_image_url,
        });
        console.log("[RBAC] User auto-provisioned:", dbUser);
      }

      // Check if user is approved
      if (dbUser.status !== "active") {
        return res.status(403).json({
          error: "Account not active",
          status: dbUser.status,
          message: dbUser.status === "pending"
            ? "Your account is pending approval from a Super User."
            : "Your account has been suspended."
        });
      }

      // Check permission
      if (!hasPermission(dbUser.role, permission)) {
        return res.status(403).json({
          error: "Insufficient permissions",
          required: permission,
          userRole: dbUser.role || "none"
        });
      }

      next();
    } catch (error) {
      console.error("Authorization error:", error);
      return res.status(500).json({ error: "Authorization check failed" });
    }
  };
}

// Middleware to check if user is approved
export function requireApproved(req: Request, res: Response, next: NextFunction) {
  if (!req.isAuthenticated || !req.isAuthenticated()) {
    return res.status(401).json({ error: "Authentication required" });
  }

  const user = req.user as any;

  // Check if user status is active (approved)
  if (user?.status !== "active") {
    return res.status(403).json({
      error: "Account pending approval",
      status: user?.status || "unknown",
      message: "Your account is pending approval from a Super User. Please contact your administrator."
    });
  }

  next();
}

// Helper to check role hierarchy (can userRole manage targetRole?)
export function canManageRole(userRole: string | null | undefined, targetRole: string): boolean {
  if (!userRole) return false;

  const userLevel = ROLE_HIERARCHY[userRole as keyof typeof ROLE_HIERARCHY];
  const targetLevel = ROLE_HIERARCHY[targetRole as keyof typeof ROLE_HIERARCHY];

  if (!userLevel || !targetLevel) return false;

  // Can only manage roles at lower hierarchy level
  return userLevel < targetLevel;
}

// Get user's effective permissions
export function getUserPermissions(userRole: string | null | undefined): string[] {
  if (!userRole) return [];

  const permissions: string[] = [];

  for (const [permission, allowedRoles] of Object.entries(PERMISSIONS)) {
    if (allowedRoles.includes("*") || allowedRoles.includes(userRole as any)) {
      permissions.push(permission);
    }
  }

  return permissions;
}
