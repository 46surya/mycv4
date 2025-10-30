import { usePermissions } from "@/contexts/PermissionContext";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Clock, Mail } from "lucide-react";
import { useAuth } from "@/hooks/useAuth";
import { Redirect } from "wouter";

export default function PendingApprovalPage() {
  const { user, isPending, isLoading } = usePermissions();
  const { logout } = useAuth();

  // Redirect if user is not pending (already active or not logged in)
  if (!isLoading && !isPending) {
    return <Redirect to="/" />;
  }

  if (isLoading) {
    return (
      <div className="flex h-screen items-center justify-center">
        <div className="text-muted-foreground">Loading...</div>
      </div>
    );
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-background p-4">
      <Card className="w-full max-w-md">
        <CardHeader className="space-y-1 text-center">
          <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-primary/10">
            <Clock className="h-6 w-6 text-primary" />
          </div>
          <CardTitle className="text-2xl">Account Pending Approval</CardTitle>
          <CardDescription>
            Your account is awaiting approval from a Super User
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2 rounded-md border border-border bg-card p-4">
            <div className="flex items-center gap-2 text-sm">
              <Mail className="h-4 w-4 text-muted-foreground" />
              <span className="text-muted-foreground">Email:</span>
              <span className="font-medium" data-testid="text-user-email">{user?.email}</span>
            </div>
            <div className="flex items-center gap-2 text-sm">
              <span className="text-muted-foreground">Status:</span>
              <span className="inline-flex items-center rounded-full bg-yellow-100 px-2.5 py-0.5 text-xs font-medium text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200" data-testid="badge-status">
                Pending
              </span>
            </div>
          </div>

          <div className="space-y-2 text-sm text-muted-foreground">
            <p>
              Your account has been created successfully. A Super User will review and approve your
              access to the MYC-X platform.
            </p>
            <p>
              You will receive an email notification once your account has been approved. Please
              check back later or contact your administrator if you have questions.
            </p>
          </div>

          <Button
            onClick={logout}
            variant="outline"
            className="w-full"
            data-testid="button-logout"
          >
            Sign Out
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}
