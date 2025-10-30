// Internal audit logging utility - SERVER-SIDE ONLY
// This ensures all audit logs are created with verified server-side context
import { storage } from "./storage";
import type { Request } from "express";

export async function logAuditEvent(
  req: Request | any,
  action: string,
  resource: string,
  resourceId?: string,
  details?: any,
  status: "success" | "failure" = "success"
) {
  try {
    // Extract verified server-side context from request
    const userId = req.user?.claims?.sub || "system";
    const userName = req.user?.claims?.email || null;
    const ipAddress = req.ip || req.connection?.remoteAddress || null;
    const userAgent = req.get("user-agent") || null;

    await storage.createAuditLog({
      userId,
      userName,
      action,
      resource,
      resourceId: resourceId || null,
      details: details || null,
      ipAddress,
      userAgent,
      status,
    });
  } catch (error) {
    // Audit logging failures should not break the main operation
    console.error("[AUDIT] Failed to log audit event:", error);
  }
}

// Helper function for common audit events
export const AuditActions = {
  CREATE: "CREATE",
  READ: "READ",
  UPDATE: "UPDATE",
  DELETE: "DELETE",
  LOGIN: "LOGIN",
  LOGOUT: "LOGOUT",
  APPROVE: "APPROVE",
  REJECT: "REJECT",
  EXPORT: "EXPORT",
} as const;

export const AuditResources = {
  AGENT: "agent",
  TOOL: "tool",
  USER: "user",
  WORKFLOW: "workflow",
  SECURITY_POLICY: "security_policy",
  KNOWLEDGE_DOCUMENT: "knowledge_document",
  COMPLIANCE_REPORT: "compliance_report",
} as const;
