import { Switch, Route, Redirect, useLocation } from "wouter";
import { ReactNode } from "react";
import { queryClient } from "./lib/queryClient";
import { QueryClientProvider } from "@tanstack/react-query";
import { Toaster } from "@/components/ui/toaster";
import { TooltipProvider } from "@/components/ui/tooltip";
import { SidebarProvider, SidebarTrigger } from "@/components/ui/sidebar";
import { ThemeProvider } from "@/components/theme-provider";
import { ThemeToggle } from "@/components/theme-toggle";
import { AppSidebar } from "@/components/app-sidebar";
import { PermissionProvider, usePermissions } from "@/contexts/PermissionContext";
import { useAuth } from "@/hooks/useAuth";
import LandingPage from "@/pages/landing";
import HomePage from "@/pages/home";
import LetsDoItPage from "@/pages/lets-do-it";
import FinOpsPage from "@/pages/finops";
import TechOpsPage from "@/pages/techops";
import CatalogAgentsPage from "@/pages/catalog-agents";
import CatalogToolsPage from "@/pages/catalog-tools";
import AdminUsersPage from "@/pages/admin-users";
import AdminPendingUsersPage from "@/pages/admin-pending-users";
import AdminSecurityPage from "@/pages/admin-security";
import AdminKnowledgePage from "@/pages/admin-knowledge";
import StudioPage from "@/pages/studio";
import ProfilePage from "@/pages/profile";
import PendingApprovalPage from "@/pages/pending-approval";
import ServicesStatusPage from "@/pages/services-status";
import NotFound from "@/pages/not-found";

function Router() {
  const { isAuthenticated, isLoading } = useAuth();

  if (isLoading || !isAuthenticated) {
    return (
      <Switch>
        <Route path="/" component={LandingPage} />
        <Route component={LandingPage} />
      </Switch>
    );
  }

  return (
    <Switch>
      <Route path="/" component={HomePage} />
      <Route path="/lets-do-it" component={LetsDoItPage} />
      <Route path="/pending-approval" component={PendingApprovalPage} />
      <Route path="/dashboards/finops" component={FinOpsPage} />
      <Route path="/dashboards/techops" component={TechOpsPage} />
      <Route path="/catalog/agents" component={CatalogAgentsPage} />
      <Route path="/catalog/tools" component={CatalogToolsPage} />
      <Route path="/admin/users" component={AdminUsersPage} />
      <Route path="/admin/pending-users" component={AdminPendingUsersPage} />
      <Route path="/admin/security" component={AdminSecurityPage} />
      <Route path="/admin/knowledge" component={AdminKnowledgePage} />
      <Route path="/studio" component={StudioPage} />
      <Route path="/profile" component={ProfilePage} />
      <Route path="/services/status" component={ServicesStatusPage} />
      <Route component={NotFound} />
    </Switch>
  );
}

function AppContent() {
  const { isAuthenticated, isLoading } = useAuth();
  const style = {
    "--sidebar-width": "15rem",
  };

  if (isLoading || !isAuthenticated) {
    return (
      <div className="flex h-screen w-full">
        <Router />
      </div>
    );
  }

  return (
    <SidebarProvider style={style as React.CSSProperties}>
      <div className="flex h-screen w-full">
        <AppSidebar />
        <div className="flex flex-1 flex-col">
          <header className="flex items-center justify-between border-b border-border p-4">
            <SidebarTrigger data-testid="button-sidebar-toggle" />
            <ThemeToggle />
          </header>
          <main className="flex-1 overflow-auto">
            <div className="mx-auto max-w-7xl p-6">
              <PendingUserGuard>
                <Router />
              </PendingUserGuard>
            </div>
          </main>
        </div>
      </div>
    </SidebarProvider>
  );
}

function PendingUserGuard({ children }: { children: ReactNode }) {
  const { isPending, isLoading } = usePermissions();
  const [location] = useLocation();
  
  if (isLoading) {
    return null;
  }
  
  // Redirect pending users to approval page, but allow them to view that page
  if (isPending && location !== "/pending-approval") {
    return <Redirect to="/pending-approval" />;
  }
  
  return <>{children}</>;
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <ThemeProvider defaultTheme="light">
        <TooltipProvider>
          <PermissionProvider>
            <AppContent />
            <Toaster />
          </PermissionProvider>
        </TooltipProvider>
      </ThemeProvider>
    </QueryClientProvider>
  );
}
