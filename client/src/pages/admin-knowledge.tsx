import { useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { queryClient, apiRequest } from "@/lib/queryClient";
import type { KnowledgeDocument } from "@shared/schema";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { BookOpen, Upload, FileText, Search, Trash2, X } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { useToast } from "@/hooks/use-toast";
import { ScrollArea } from "@/components/ui/scroll-area";

export default function AdminKnowledgePage() {
  const [searchQuery, setSearchQuery] = useState("");
  const [uploadDialogOpen, setUploadDialogOpen] = useState(false);
  const [documentTitle, setDocumentTitle] = useState("");
  const [documentContent, setDocumentContent] = useState("");
  const [documentTags, setDocumentTags] = useState("");
  const { toast } = useToast();

  const { data: documents = [], isLoading } = useQuery<KnowledgeDocument[]>({
    queryKey: ["/api/knowledge-documents", searchQuery],
    queryFn: async () => {
      const url = searchQuery 
        ? `/api/knowledge-documents?search=${encodeURIComponent(searchQuery)}`
        : "/api/knowledge-documents";
      const response = await fetch(url);
      if (!response.ok) throw new Error("Failed to fetch documents");
      return response.json();
    },
  });

  const uploadMutation = useMutation({
    mutationFn: async (data: any) => {
      const response = await apiRequest("POST", "/api/knowledge-documents", data);
      return response.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["/api/knowledge-documents"] });
      setUploadDialogOpen(false);
      setDocumentTitle("");
      setDocumentContent("");
      setDocumentTags("");
      toast({ title: "Document uploaded successfully" });
    },
    onError: () => {
      toast({ title: "Failed to upload document", variant: "destructive" });
    },
  });

  const deleteMutation = useMutation({
    mutationFn: async (id: number) => {
      const response = await apiRequest("DELETE", `/api/knowledge-documents/${id}`);
      return response;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["/api/knowledge-documents"] });
      toast({ title: "Document deleted successfully" });
    },
    onError: () => {
      toast({ title: "Failed to delete document", variant: "destructive" });
    },
  });

  const handleUpload = () => {
    if (!documentTitle || !documentContent) {
      toast({ title: "Please fill in required fields", variant: "destructive" });
      return;
    }

    const tags = documentTags
      .split(",")
      .map(tag => tag.trim())
      .filter(tag => tag.length > 0);

    uploadMutation.mutate({
      title: documentTitle,
      content: documentContent,
      fileType: "text/plain",
      fileSize: documentContent.length,
      uploadedBy: "current-user@company.com",
      tags,
    });
  };

  const handleSearch = (value: string) => {
    setSearchQuery(value);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Knowledge Base</h1>
        <p className="text-sm text-muted-foreground">Manage organizational knowledge and documentation</p>
      </div>

      <div className="flex items-center gap-3">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            placeholder="Search knowledge base..."
            className="pl-9 pr-9"
            value={searchQuery}
            onChange={(e) => handleSearch(e.target.value)}
            data-testid="input-search-kb"
          />
          {searchQuery && (
            <button
              onClick={() => handleSearch("")}
              className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
            >
              <X className="h-4 w-4" />
            </button>
          )}
        </div>
        <Button onClick={() => setUploadDialogOpen(true)} data-testid="button-upload-document">
          <Upload className="mr-2 h-4 w-4" />
          Upload Document
        </Button>
      </div>

      {searchQuery && (
        <div className="text-sm text-muted-foreground">
          {documents.length} {documents.length === 1 ? "result" : "results"} for "{searchQuery}"
        </div>
      )}

      <ScrollArea className="h-[calc(100vh-16rem)]">
        {isLoading ? (
          <div className="flex h-64 items-center justify-center">
            <p className="text-sm text-muted-foreground">Loading documents...</p>
          </div>
        ) : documents.length === 0 ? (
          <Card>
            <CardContent className="p-12">
              <div className="flex flex-col items-center justify-center space-y-3">
                <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-primary/10">
                  <BookOpen className="h-6 w-6 text-primary" />
                </div>
                <div className="text-center">
                  <p className="text-sm font-semibold">
                    {searchQuery ? "No documents found" : "No documents yet"}
                  </p>
                  <p className="text-xs text-muted-foreground">
                    {searchQuery ? "Try a different search term" : "Upload your first document to get started"}
                  </p>
                </div>
                {!searchQuery && (
                  <Button onClick={() => setUploadDialogOpen(true)} size="sm">
                    Upload Document
                  </Button>
                )}
              </div>
            </CardContent>
          </Card>
        ) : (
          <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
            {documents.map((doc) => (
              <Card key={doc.id} data-testid={`card-document-${doc.id}`}>
                <CardHeader>
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex items-start gap-3 flex-1">
                      <FileText className="h-5 w-5 text-muted-foreground mt-0.5" />
                      <div className="flex-1 space-y-1">
                        <CardTitle className="text-lg">{doc.title}</CardTitle>
                        <p className="text-xs text-muted-foreground">
                          Uploaded by {doc.uploadedBy} • {new Date(doc.createdAt).toLocaleDateString()}
                        </p>
                      </div>
                    </div>
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={() => deleteMutation.mutate(doc.id)}
                      disabled={deleteMutation.isPending}
                      data-testid={`button-delete-${doc.id}`}
                    >
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                </CardHeader>
                <CardContent className="space-y-3">
                  <p className="text-sm line-clamp-3">{doc.content}</p>
                  {doc.tags && doc.tags.length > 0 && (
                    <div className="flex flex-wrap gap-1">
                      {doc.tags.map((tag, index) => (
                        <Badge key={index} variant="secondary" className="text-xs">
                          {tag}
                        </Badge>
                      ))}
                    </div>
                  )}
                  <div className="text-xs text-muted-foreground">
                    {doc.fileType} • {(doc.fileSize / 1024).toFixed(1)} KB
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </ScrollArea>

      <Dialog open={uploadDialogOpen} onOpenChange={setUploadDialogOpen}>
        <DialogContent data-testid="dialog-upload-document">
          <DialogHeader>
            <DialogTitle>Upload Document</DialogTitle>
            <DialogDescription>
              Add a new document to the knowledge base
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4 py-4">
            <div className="space-y-2">
              <Label htmlFor="doc-title">Title</Label>
              <Input
                id="doc-title"
                placeholder="Document title"
                value={documentTitle}
                onChange={(e) => setDocumentTitle(e.target.value)}
                data-testid="input-doc-title"
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="doc-content">Content</Label>
              <Textarea
                id="doc-content"
                placeholder="Document content..."
                className="min-h-[200px]"
                value={documentContent}
                onChange={(e) => setDocumentContent(e.target.value)}
                data-testid="input-doc-content"
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="doc-tags">Tags (comma separated)</Label>
              <Input
                id="doc-tags"
                placeholder="e.g., architecture, guide, tutorial"
                value={documentTags}
                onChange={(e) => setDocumentTags(e.target.value)}
                data-testid="input-doc-tags"
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="secondary" onClick={() => setUploadDialogOpen(false)}>
              Cancel
            </Button>
            <Button
              onClick={handleUpload}
              disabled={!documentTitle || !documentContent || uploadMutation.isPending}
              data-testid="button-upload"
            >
              {uploadMutation.isPending ? "Uploading..." : "Upload"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
