import OpenAI from "openai";

/*
AI Agents using OpenAI API
- Uses GPT-4 for text summarization
- Uses GPT-4o for JSON-mode responses (document analysis, email processing)
- Includes proper error handling for all API calls
*/

// This is using OpenAI's API, which points to OpenAI's API servers and requires your own API key.
const openai = new OpenAI({ apiKey: process.env.OPENAI_API_KEY });

// Calculate cost based on model and token usage
function calculateCost(model: string, promptTokens: number, completionTokens: number): number {
  const pricing: Record<string, { prompt: number; completion: number }> = {
    "gpt-4": { prompt: 0.03, completion: 0.06 },
    "gpt-4o": { prompt: 0.005, completion: 0.015 },
    "gpt-4o-mini": { prompt: 0.00015, completion: 0.0006 },
  };

  const modelPricing = pricing[model] || { prompt: 0, completion: 0 };

  const promptCost = (promptTokens / 1000) * modelPricing.prompt;
  const completionCost = (completionTokens / 1000) * modelPricing.completion;

  return promptCost + completionCost;
}

export interface SummarizeRequest {
  text: string;
  maxLength?: number;
}

export interface UsageMetrics {
  promptTokens: number;
  completionTokens: number;
  totalTokens: number;
  model: string;
  latencyMs: number;
  cost: number;
}

export interface SummarizeResponse {
  summary: string;
  originalLength: number;
  summaryLength: number;
  usage: UsageMetrics;
}

export interface AnalyzeDocumentRequest {
  content: string;
  documentType: "excel" | "word" | "text";
}

export interface AnalyzeDocumentResponse {
  insights: string;
  keyPoints: string[];
  sentiment: string;
  actionItems: string[];
  usage: UsageMetrics;
}

export interface ProcessEmailRequest {
  subject: string;
  body: string;
  sender?: string;
}

export interface ProcessEmailResponse {
  category: string;
  priority: "high" | "medium" | "low";
  summary: string;
  suggestedActions: string[];
  sentiment: string;
  usage: UsageMetrics;
}

// Text Summarizer Agent
export async function summarizeText(request: SummarizeRequest): Promise<SummarizeResponse> {
  const startTime = Date.now();
  try {
    const { text, maxLength = 200 } = request;

    const prompt = `Please summarize the following text concisely in approximately ${maxLength} words while maintaining key points:\n\n${text}`;

    const response = await openai.chat.completions.create({
      model: "gpt-4o-mini",
      messages: [{ role: "user", content: prompt }],
      max_tokens: 1024,
    });

    const summary = response.choices[0].message.content || "";
    const latencyMs = Date.now() - startTime;

    const usage = response.usage || { prompt_tokens: 0, completion_tokens: 0, total_tokens: 0 };
    const cost = calculateCost("gpt-4o-mini", usage.prompt_tokens, usage.completion_tokens);

    return {
      summary,
      originalLength: text.length,
      summaryLength: summary.length,
      usage: {
        promptTokens: usage.prompt_tokens,
        completionTokens: usage.completion_tokens,
        totalTokens: usage.total_tokens,
        model: "gpt-4o-mini",
        latencyMs,
        cost,
      },
    };
  } catch (error: any) {
    throw new Error(`Text summarization failed: ${error.message}`);
  }
}

// Document Analyzer Agent
export async function analyzeDocument(request: AnalyzeDocumentRequest): Promise<AnalyzeDocumentResponse> {
  const startTime = Date.now();
  try {
    const { content, documentType } = request;

    const systemPrompt = `You are a document analysis expert. Analyze the ${documentType} document and provide:
1. Overall insights about the document
2. Key points (3-5 bullet points)
3. Overall sentiment (positive, neutral, or negative)
4. Action items or recommendations (if any)

Respond with JSON in this format:
{
  "insights": "overall analysis",
  "keyPoints": ["point 1", "point 2", "point 3"],
  "sentiment": "positive|neutral|negative",
  "actionItems": ["action 1", "action 2"]
}`;

    const response = await openai.chat.completions.create({
      model: "gpt-4o",
      messages: [
        { role: "system", content: systemPrompt },
        { role: "user", content: content },
      ],
      response_format: { type: "json_object" },
      max_tokens: 2048,
    });

    const result = JSON.parse(response.choices[0].message.content || "{}");
    const latencyMs = Date.now() - startTime;

    const usage = response.usage || { prompt_tokens: 0, completion_tokens: 0, total_tokens: 0 };
    const cost = calculateCost("gpt-4o", usage.prompt_tokens, usage.completion_tokens);

    return {
      insights: result.insights || "No insights generated",
      keyPoints: result.keyPoints || [],
      sentiment: result.sentiment || "neutral",
      actionItems: result.actionItems || [],
      usage: {
        promptTokens: usage.prompt_tokens,
        completionTokens: usage.completion_tokens,
        totalTokens: usage.total_tokens,
        model: "gpt-4o",
        latencyMs,
        cost,
      },
    };
  } catch (error: any) {
    throw new Error(`Document analysis failed: ${error.message}`);
  }
}

// Email Assistant Agent
export async function processEmail(request: ProcessEmailRequest): Promise<ProcessEmailResponse> {
  const startTime = Date.now();
  try {
    const { subject, body, sender } = request;

    const emailContent = `
Subject: ${subject}
From: ${sender || "Unknown"}

${body}
    `.trim();

    const systemPrompt = `You are an email processing assistant. Analyze the email and provide:
1. Category (e.g., "Work", "Personal", "Marketing", "Support", "Urgent")
2. Priority level (high, medium, or low)
3. Brief summary (1-2 sentences)
4. Suggested actions (2-4 specific actions)
5. Sentiment (positive, neutral, or negative)

Respond with JSON in this format:
{
  "category": "category name",
  "priority": "high|medium|low",
  "summary": "brief summary",
  "suggestedActions": ["action 1", "action 2"],
  "sentiment": "positive|neutral|negative"
}`;

    const response = await openai.chat.completions.create({
      model: "gpt-4o",
      messages: [
        { role: "system", content: systemPrompt },
        { role: "user", content: emailContent },
      ],
      response_format: { type: "json_object" },
      max_tokens: 1024,
    });

    const result = JSON.parse(response.choices[0].message.content || "{}");
    const latencyMs = Date.now() - startTime;

    const usage = response.usage || { prompt_tokens: 0, completion_tokens: 0, total_tokens: 0 };
    const cost = calculateCost("gpt-4o", usage.prompt_tokens, usage.completion_tokens);

    return {
      category: result.category || "Uncategorized",
      priority: result.priority || "medium",
      summary: result.summary || "No summary available",
      suggestedActions: result.suggestedActions || [],
      sentiment: result.sentiment || "neutral",
      usage: {
        promptTokens: usage.prompt_tokens,
        completionTokens: usage.completion_tokens,
        totalTokens: usage.total_tokens,
        model: "gpt-4o",
        latencyMs,
        cost,
      },
    };
  } catch (error: any) {
    throw new Error(`Email processing failed: ${error.message}`);
  }
}
