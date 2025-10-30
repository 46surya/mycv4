import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Bot, Gauge, Shield, Workflow } from "lucide-react";

export default function LandingPage() {
  return (
    <div className="min-h-screen flex flex-col">
      {/* Hero Section */}
      <section className="relative flex-1 flex items-center justify-center bg-gradient-to-br from-primary/10 via-background to-accent/10 overflow-hidden">
        <div className="absolute inset-0 bg-grid-pattern opacity-5"></div>
        
        <div className="container mx-auto px-6 py-8 relative z-10">
          <div className="grid lg:grid-cols-2 gap-8 items-center">
            {/* Left: Content */}
            <div className="space-y-6">
              <div className="inline-flex items-center gap-2 bg-primary/10 text-primary px-4 py-2 rounded-full text-sm font-medium">
                <Bot className="w-4 h-4" />
                Enterprise AI Agent Operating System
              </div>
              
              <h1 className="text-4xl md:text-5xl font-bold tracking-tight">
                MYC-X
                <span className="block text-muted-foreground mt-2">
                  AI Agent OS
                </span>
              </h1>
              
              <p className="text-lg text-muted-foreground max-w-lg">
                Enterprise-grade multi-agent orchestration platform. Deploy, monitor, and scale your AI agents with confidence.
              </p>
              
              <div className="flex flex-wrap gap-3">
                <Button 
                  size="lg" 
                  onClick={() => window.location.href = "/api/login"}
                  data-testid="button-login"
                  className="text-base px-8"
                >
                  Sign Up
                </Button>
                <Button 
                  size="lg" 
                  variant="outline"
                  onClick={() => window.location.href = "/api/login"}
                  data-testid="button-signup"
                  className="text-base px-8"
                >
                  Sign In
                </Button>
              </div>
              
              {/* Feature Pills */}
              <div className="flex flex-wrap gap-3 pt-2 max-w-full">
                <div className="flex items-center gap-2 bg-card border px-3 py-2 rounded-lg text-sm whitespace-nowrap">
                  <Workflow className="w-4 h-4 text-primary flex-shrink-0" />
                  <span className="text-xs sm:text-sm">Multi-Agent Workflows</span>
                </div>
                <div className="flex items-center gap-2 bg-card border px-3 py-2 rounded-lg text-sm whitespace-nowrap">
                  <Gauge className="w-4 h-4 text-primary flex-shrink-0" />
                  <span className="text-xs sm:text-sm">Real-time Monitoring</span>
                </div>
                <div className="flex items-center gap-2 bg-card border px-3 py-2 rounded-lg text-sm whitespace-nowrap">
                  <Shield className="w-4 h-4 text-primary flex-shrink-0" />
                  <span className="text-xs sm:text-sm">Enterprise Security</span>
                </div>
              </div>
            </div>
            
            {/* Right: Demo Video */}
            <div className="relative">
              <Card className="overflow-hidden shadow-2xl">
                <div className="aspect-video bg-gradient-to-br from-primary/20 to-accent/20 flex items-center justify-center relative">
                  {/* Video placeholder with looping animation */}
                  <div className="absolute inset-0 flex items-center justify-center">
                    <video
                      autoPlay
                      loop
                      muted
                      playsInline
                      className="w-full h-full object-cover"
                      data-testid="demo-video"
                    >
                      {/* Placeholder: In production, replace with actual demo video URL */}
                      <source src="https://www.w3schools.com/html/mov_bbb.mp4" type="video/mp4" />
                    </video>
                  </div>
                </div>
              </Card>
            </div>
          </div>
        </div>
      </section>
      
      {/* Features Section */}
      <section className="border-t bg-card/50 py-10">
        <div className="container mx-auto px-6">
          <div className="text-center mb-8">
            <h2 className="text-2xl font-bold mb-2">Why MYC-X?</h2>
            <p className="text-sm text-muted-foreground max-w-2xl mx-auto">
              Built for enterprise teams who need reliability, observability, and control over their AI infrastructure
            </p>
          </div>
          
          <div className="grid md:grid-cols-3 gap-6">
            <Card className="p-5 hover-elevate">
              <div className="w-10 h-10 bg-primary/10 rounded-lg flex items-center justify-center mb-3">
                <Bot className="w-5 h-5 text-primary" />
              </div>
              <h3 className="text-lg font-bold mb-2">Multi-Agent Hierarchy</h3>
              <p className="text-sm text-muted-foreground">
                Orchestrate Super Agents, Sub Agents, and Tool Agents with built-in governance
              </p>
            </Card>
            
            <Card className="p-5 hover-elevate">
              <div className="w-10 h-10 bg-primary/10 rounded-lg flex items-center justify-center mb-3">
                <Gauge className="w-5 h-5 text-primary" />
              </div>
              <h3 className="text-lg font-bold mb-2">FinOps & TechOps</h3>
              <p className="text-sm text-muted-foreground">
                Track costs, monitor performance, and optimize resource allocation in real-time
              </p>
            </Card>
            
            <Card className="p-5 hover-elevate">
              <div className="w-10 h-10 bg-primary/10 rounded-lg flex items-center justify-center mb-3">
                <Workflow className="w-5 h-5 text-primary" />
              </div>
              <h3 className="text-lg font-bold mb-2">Visual Studio</h3>
              <p className="text-sm text-muted-foreground">
                Drag-and-drop workflow builder for creating complex agent orchestrations
              </p>
            </Card>
          </div>
        </div>
      </section>
    </div>
  );
}
