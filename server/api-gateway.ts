import type { Request, Response, NextFunction } from "express";
import type { RequestHandler } from "express";

/**
 * API Gateway for Microservices Architecture
 * Routes requests to appropriate backend services:
 * - pmiddleware (Python FastAPI) - RBAC, Auth, Tenant Management
 * - pagents (Python AI Agents) - Advanced AI agent orchestration
 * - MYC-X (Node.js/Express) - Frontend UI and orchestration
 */

interface ServiceConfig {
  baseUrl: string;
  enabled: boolean;
  timeout: number;
}

const SERVICES: Record<string, ServiceConfig> = {
  pmiddleware: {
    baseUrl: process.env.PMIDDLEWARE_URL || "http://localhost:8000",
    enabled: process.env.PMIDDLEWARE_ENABLED === "true",
    timeout: 30000,
  },
  pagents: {
    baseUrl: process.env.PAGENTS_URL || "http://localhost:8001",
    enabled: process.env.PAGENTS_ENABLED === "true",
    timeout: 60000,
  },
};

/**
 * Proxy requests to pmiddleware service
 * Handles: RBAC, multi-tenant auth, advanced permissions
 */
export const proxyToMiddleware: RequestHandler = async (req, res, next) => {
  if (!SERVICES.pmiddleware.enabled) {
    return res.status(503).json({
      error: "pmiddleware service not available",
      message: "Advanced RBAC features require pmiddleware service to be running",
      documentation: "See replit.md for setup instructions"
    });
  }

  try {
    // Use full URL with query parameters - strip /api/middleware prefix
    const targetPath = req.originalUrl.replace(/^\/api\/middleware/, '');
    const targetUrl = `${SERVICES.pmiddleware.baseUrl}${targetPath}`;
    
    // Forward request to pmiddleware with all headers and query params
    const response = await fetch(targetUrl, {
      method: req.method,
      headers: {
        "Content-Type": "application/json",
        ...(req.headers.authorization && { Authorization: req.headers.authorization as string }),
      },
      ...(["POST", "PUT", "PATCH"].includes(req.method) && { body: JSON.stringify(req.body) }),
      signal: AbortSignal.timeout(SERVICES.pmiddleware.timeout),
    });

    // Handle different response types
    if (response.status === 204 || response.headers.get("content-length") === "0") {
      // No content - 204 or empty response
      return res.status(response.status).send();
    }

    const contentType = response.headers.get("content-type");
    if (contentType?.includes("application/json")) {
      // JSON response
      const data = await response.json();
      res.status(response.status).json(data);
    } else {
      // Non-JSON response (text, binary, files, etc.)
      // Use arrayBuffer to preserve binary content without corruption
      const buffer = Buffer.from(await response.arrayBuffer());
      
      // Copy relevant headers from upstream response
      if (contentType) res.setHeader("Content-Type", contentType);
      const contentLength = response.headers.get("content-length");
      if (contentLength) res.setHeader("Content-Length", contentLength);
      const contentDisposition = response.headers.get("content-disposition");
      if (contentDisposition) res.setHeader("Content-Disposition", contentDisposition);
      
      res.status(response.status).send(buffer);
    }
  } catch (error: any) {
    console.error("[API Gateway] pmiddleware proxy error:", error);
    res.status(500).json({
      error: "Service communication failed",
      service: "pmiddleware",
      message: error.message,
    });
  }
};

/**
 * Proxy requests to pagents service
 * Handles: Advanced AI agent workflows, Super Flow Agent, MCP integrations
 */
export const proxyToAgents: RequestHandler = async (req, res, next) => {
  if (!SERVICES.pagents.enabled) {
    return res.status(503).json({
      error: "pagents service not available",
      message: "Advanced AI agent features require pagents service to be running",
      documentation: "See replit.md for setup instructions"
    });
  }

  try {
    // Use full URL with query parameters - strip /api/agents-service prefix
    const targetPath = req.originalUrl.replace(/^\/api\/agents-service/, '');
    const targetUrl = `${SERVICES.pagents.baseUrl}${targetPath}`;
    
    // Forward request to pagents with all headers and query params
    const response = await fetch(targetUrl, {
      method: req.method,
      headers: {
        "Content-Type": "application/json",
        ...(req.headers.authorization && { Authorization: req.headers.authorization as string }),
      },
      ...(["POST", "PUT", "PATCH"].includes(req.method) && { body: JSON.stringify(req.body) }),
      signal: AbortSignal.timeout(SERVICES.pagents.timeout),
    });

    // Handle different response types
    if (response.status === 204 || response.headers.get("content-length") === "0") {
      // No content - 204 or empty response
      return res.status(response.status).send();
    }

    const contentType = response.headers.get("content-type");
    if (contentType?.includes("application/json")) {
      // JSON response
      const data = await response.json();
      res.status(response.status).json(data);
    } else {
      // Non-JSON response (text, binary, files, etc.)
      // Use arrayBuffer to preserve binary content without corruption
      const buffer = Buffer.from(await response.arrayBuffer());
      
      // Copy relevant headers from upstream response
      if (contentType) res.setHeader("Content-Type", contentType);
      const contentLength = response.headers.get("content-length");
      if (contentLength) res.setHeader("Content-Length", contentLength);
      const contentDisposition = response.headers.get("content-disposition");
      if (contentDisposition) res.setHeader("Content-Disposition", contentDisposition);
      
      res.status(response.status).send(buffer);
    }
  } catch (error: any) {
    console.error("[API Gateway] pagents proxy error:", error);
    res.status(500).json({
      error: "Service communication failed",
      service: "pagents",
      message: error.message,
    });
  }
};

/**
 * Get status of all microservices
 */
export const getServicesStatus: RequestHandler = async (req, res) => {
  const status = {
    mycx: { status: "running", version: "3.0.0", port: 5000 },
    pmiddleware: { 
      status: SERVICES.pmiddleware.enabled ? "checking" : "disabled",
      url: SERVICES.pmiddleware.baseUrl,
    },
    pagents: { 
      status: SERVICES.pagents.enabled ? "checking" : "disabled",
      url: SERVICES.pagents.baseUrl,
    },
  };

  // Check pmiddleware health
  if (SERVICES.pmiddleware.enabled) {
    try {
      const response = await fetch(`${SERVICES.pmiddleware.baseUrl}/health`, {
        signal: AbortSignal.timeout(5000),
      });
      if (response.ok) {
        const health = await response.json();
        status.pmiddleware.status = "running";
        status.pmiddleware = { ...status.pmiddleware, ...health };
      } else {
        status.pmiddleware.status = "unhealthy";
      }
    } catch (error) {
      status.pmiddleware.status = "unreachable";
    }
  }

  // Check pagents health
  if (SERVICES.pagents.enabled) {
    try {
      const response = await fetch(`${SERVICES.pagents.baseUrl}/health`, {
        signal: AbortSignal.timeout(5000),
      });
      if (response.ok) {
        const health = await response.json();
        status.pagents.status = "running";
        status.pagents = { ...status.pagents, ...health };
      } else {
        status.pagents.status = "unhealthy";
      }
    } catch (error) {
      status.pagents.status = "unreachable";
    }
  }

  res.json(status);
};
