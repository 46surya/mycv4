import OpenAI from "openai";
import type { IStorage } from "./storage";

const openai = new OpenAI({ apiKey: process.env.OPENAI_API_KEY });

interface OrchestrationStep {
  type: "info" | "success" | "error" | "creating";
  message: string;
  details?: string;
}

interface OrchestrationResult {
  superAgent: {
    name: string;
    description: string;
    created: boolean;
  };
  subAgents: Array<{
    name: string;
    description: string;
    created: boolean;
  }>;
  tools: Array<{
    name: string;
    description: string;
    created: boolean;
  }>;
  steps: OrchestrationStep[];
}

export async function orchestrateAgents(
  storage: IStorage,
  userPrompt: string
): Promise<OrchestrationResult> {
  const steps: OrchestrationStep[] = [];

  steps.push({
    type: "info",
    message: "Analyzing your request",
    details: "Using AI to understand your requirements",
  });

  // Get existing agents and tools from catalog
  const existingAgents = await storage.getAgents();
  const existingTools = await storage.getTools();

  const agentsList = existingAgents.map(a => ({
    name: a.name,
    type: a.type,
    description: a.description,
    domain: a.domain,
  }));

  const toolsList = existingTools.map(t => ({
    name: t.name,
    type: t.type,
    description: t.description,
    provider: t.provider,
  }));

  // Ask LLM to analyze the request and suggest agent hierarchy
  steps.push({
    type: "creating",
    message: "Designing agent architecture",
    details: "Creating optimal Super Agent and Sub Agent structure",
  });

  const analysisPrompt = `You are an AI orchestration expert. Analyze the following user request and design an optimal agent hierarchy.

User Request: "${userPrompt}"

Existing Agents in Catalog:
${JSON.stringify(agentsList, null, 2)}

Existing Tools in Catalog:
${JSON.stringify(toolsList, null, 2)}

Your task:
1. Determine if any existing Super Agent can handle this request. If yes, use it. If not, design a new Super Agent.
2. Identify what Sub Agents are needed to accomplish this task. Check if they exist, if not, design new ones.
3. Identify what tools/APIs these Sub Agents might need. Check if they exist, if not, suggest new ones.

IMPORTANT:
- Only create new agents/tools if they DON'T already exist in the catalog
- Prioritize reusing existing resources
- Ensure no duplication
- Super Agent names should be descriptive and end with "Orchestrator" or "Manager"
- Sub Agent names should be specific and action-oriented
- Tool names should match their actual API/service provider

Respond in JSON format:
{
  "superAgent": {
    "name": "string (use existing or create new)",
    "description": "string",
    "exists": boolean,
    "reasoning": "why this super agent is suitable"
  },
  "subAgents": [
    {
      "name": "string (use existing or create new)",
      "description": "string",
      "exists": boolean,
      "domain": "string (e.g., Data Analysis, NLP, etc.)",
      "linkedToSuper": "name of super agent"
    }
  ],
  "tools": [
    {
      "name": "string (use existing or create new)",
      "description": "string",
      "exists": boolean,
      "type": "API|SDK|Webhook|Tool Agent",
      "provider": "string (e.g., OpenAI, Slack, GitHub)",
      "endpoint": "string (hypothetical endpoint URL)"
    }
  ]
}`;

  let completion;
  try {
    completion = await openai.chat.completions.create({
      model: "gpt-4o",
      messages: [
        { role: "system", content: "You are an expert AI orchestration architect. Always respond with valid JSON." },
        { role: "user", content: analysisPrompt },
      ],
      temperature: 0.3,
      response_format: { type: "json_object" },
    });
  } catch (error: any) {
    if (error.status === 429 || error.message?.includes("quota")) {
      throw new Error("OpenAI API quota exceeded. Please check your API key or try again later.");
    }
    throw error;
  }

  const analysis = JSON.parse(completion.choices[0].message.content || "{}");

  // Validate LLM response
  if (!analysis.superAgent || !analysis.superAgent.name || !analysis.subAgents || !analysis.tools) {
    throw new Error("Invalid orchestration response from AI. Please try again with a clearer prompt.");
  }

  steps.push({
    type: "success",
    message: "Architecture designed",
    details: `Super Agent: ${analysis.superAgent.name}`,
  });

  // Create or link Super Agent - use deterministic catalog check
  let superAgentCreated = false;
  const existingSuperAgent = existingAgents.find(
    a => a.name.toLowerCase() === analysis.superAgent.name.toLowerCase() && a.type === "Super Agent"
  );

  if (!existingSuperAgent) {
    steps.push({
      type: "creating",
      message: `Creating Super Agent: ${analysis.superAgent.name}`,
    });

    await storage.createAgent({
      name: analysis.superAgent.name,
      type: "Super Agent",
      version: "v1.0.0",
      status: "success",
      owner: "System",
      environment: "MYC-X Platform",
      domain: "Orchestration",
      linkedTo: [],
      description: analysis.superAgent.description,
    });

    superAgentCreated = true;
    steps.push({
      type: "success",
      message: `Super Agent created: ${analysis.superAgent.name}`,
    });
  } else {
    steps.push({
      type: "info",
      message: `Using existing Super Agent: ${analysis.superAgent.name}`,
    });
  }

  // Create or link Sub Agents - use deterministic catalog check
  const subAgentsResult = [];
  for (const subAgent of analysis.subAgents) {
    const existingSubAgent = existingAgents.find(
      a => a.name.toLowerCase() === subAgent.name.toLowerCase()
    );

    if (!existingSubAgent) {
      steps.push({
        type: "creating",
        message: `Creating Sub Agent: ${subAgent.name}`,
      });

      await storage.createAgent({
        name: subAgent.name,
        type: "Sub Agent",
        version: "v1.0.0",
        status: "success",
        owner: "System",
        environment: "MYC-X Platform",
        domain: subAgent.domain || "General",
        linkedTo: [analysis.superAgent.name],
        description: subAgent.description,
      });

      subAgentsResult.push({
        name: subAgent.name,
        description: subAgent.description,
        created: true,
      });

      steps.push({
        type: "success",
        message: `Sub Agent created: ${subAgent.name}`,
      });
    } else {
      subAgentsResult.push({
        name: subAgent.name,
        description: subAgent.description,
        created: false,
      });

      steps.push({
        type: "info",
        message: `Using existing Sub Agent: ${subAgent.name}`,
      });
    }
  }

  // Create or link Tools - use deterministic catalog check
  const toolsResult = [];
  for (const tool of analysis.tools) {
    const existingTool = existingTools.find(
      t => t.name.toLowerCase() === tool.name.toLowerCase()
    );

    if (!existingTool) {
      steps.push({
        type: "creating",
        message: `Connecting tool: ${tool.name}`,
      });

      await storage.createTool({
        name: tool.name,
        type: tool.type || "API",
        version: "v1.0.0",
        status: "active",
        provider: tool.provider,
        endpoint: tool.endpoint || `https://api.${tool.provider.toLowerCase()}.com`,
        description: tool.description,
      });

      toolsResult.push({
        name: tool.name,
        description: tool.description,
        created: true,
      });

      steps.push({
        type: "success",
        message: `Tool connected: ${tool.name}`,
      });
    } else {
      toolsResult.push({
        name: tool.name,
        description: tool.description,
        created: false,
      });

      steps.push({
        type: "info",
        message: `Using existing tool: ${tool.name}`,
      });
    }
  }

  steps.push({
    type: "success",
    message: "Orchestration complete",
    details: `Created ${superAgentCreated ? 1 : 0} Super Agent, ${subAgentsResult.filter(s => s.created).length} Sub Agents, and ${toolsResult.filter(t => t.created).length} tools`,
  });

  return {
    superAgent: {
      name: analysis.superAgent.name,
      description: analysis.superAgent.description,
      created: superAgentCreated,
    },
    subAgents: subAgentsResult,
    tools: toolsResult,
    steps,
  };
}
