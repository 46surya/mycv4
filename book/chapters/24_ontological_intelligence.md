# Chapter 24: Ontological Intelligence - Knowledge Graphs in PHTN

**Chapter Goal:** Understand PHTN's ontological layer for intelligent agent routing and recommendations.

**Time to Complete:** 1 week  
**Hands-On Projects:** 3  
**Exercises:** 10  

---

## Table of Contents
24.1 What is Ontology?  
24.2 Knowledge Graphs  
24.3 Semantic Relationships  
24.4 PHTN's Ontology Model  
24.5 Intelligent Routing  
24.6 Agent Recommendations  
24.7 Implementation  
24.8 Hands-On Projects  
24.9 Key Takeaways  

---

## 24.1 What is Ontology?

### Ontology Definition

**Ontology** = Formal representation of knowledge and relationships

**In PHTN:**
- Catalog of agents, models, tools
- Relationships between entities
- Capabilities and requirements
- Semantic understanding

### Why Ontology?

**Without ontology:**
```
User: "I need help with customer support"
System: Shows all 1000 agents (overwhelming)
```

**With ontology:**
```
User: "I need help with customer support"
System: Understands intent → Filters to support agents → Recommends best match
```

---

## 24.2 Knowledge Graphs

### Graph Structure

```
Nodes: Entities (agents, models, tools, capabilities)
Edges: Relationships (uses, requires, belongs_to, similar_to)
```

**Example:**
```
(Agent: Customer Support Bot)
  --[uses]--> (Model: GPT-4)
  --[uses]--> (Tool: Database Query)
  --[has_capability]--> (Capability: Answer Questions)
  --[belongs_to]--> (Category: Customer Service)
```

### PHTN Ontology Schema

```python
class OntologyNode(Base):
    __tablename__ = "ontology_nodes"
    
    node_id = Column(String, primary_key=True)
    node_type = Column(String)  # "agent", "model", "tool", "capability"
    name = Column(String)
    description = Column(String)
    properties = Column(JSON)
    
    # Metadata
    created_at = Column(DateTime)
    updated_at = Column(DateTime)

class OntologyRelationship(Base):
    __tablename__ = "ontology_relationships"
    
    relationship_id = Column(String, primary_key=True)
    source_node_id = Column(String, ForeignKey("ontology_nodes.node_id"))
    target_node_id = Column(String, ForeignKey("ontology_nodes.node_id"))
    relationship_type = Column(String)  # "uses", "requires", "similar_to"
    properties = Column(JSON)
    strength = Column(Float, default=1.0)  # Relationship strength (0-1)
```

---

## 24.3 Semantic Relationships

### Relationship Types

**1. Hierarchical (is_a, belongs_to)**
```
Agent → is_a → Chatbot → is_a → AI System
```

**2. Compositional (has_part, uses)**
```
Agent → uses → GPT-4 Model
Agent → has_part → Prompt Template
```

**3. Associative (similar_to, related_to)**
```
Agent A → similar_to → Agent B
Tool X → related_to → Tool Y
```

**4. Capability-based (has_capability, requires_capability)**
```
Agent → has_capability → "Text Generation"
Task → requires_capability → "Text Generation"
```

### Implementation

```python
class OntologyService:
    """Manage ontology graph"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def add_node(
        self,
        node_type: str,
        name: str,
        properties: dict
    ) -> str:
        """Add node to ontology"""
        node = OntologyNode(
            node_id=str(uuid.uuid4()),
            node_type=node_type,
            name=name,
            description=properties.get("description"),
            properties=properties,
            created_at=datetime.utcnow()
        )
        
        self.db.add(node)
        await self.db.commit()
        
        return node.node_id
    
    async def add_relationship(
        self,
        source_id: str,
        target_id: str,
        rel_type: str,
        strength: float = 1.0
    ):
        """Add relationship between nodes"""
        relationship = OntologyRelationship(
            relationship_id=str(uuid.uuid4()),
            source_node_id=source_id,
            target_node_id=target_id,
            relationship_type=rel_type,
            strength=strength
        )
        
        self.db.add(relationship)
        await self.db.commit()
    
    async def find_related(
        self,
        node_id: str,
        relationship_type: Optional[str] = None,
        max_depth: int = 2
    ) -> List[OntologyNode]:
        """Find related nodes (graph traversal)"""
        # Recursive graph traversal
        # Returns nodes within max_depth hops
        pass
```

---

## 24.4 PHTN's Ontology Model

### Agent Ontology

```python
# When agent is created
async def register_agent_in_ontology(agent: Agent):
    """Register agent in ontology graph"""
    ontology = OntologyService(db)
    
    # Create agent node
    agent_node_id = await ontology.add_node(
        node_type="agent",
        name=agent.name,
        properties={
            "description": agent.description,
            "agent_id": agent.agent_id,
            "capabilities": extract_capabilities(agent),
            "input_schema": agent.configuration.get("input_schema"),
            "output_schema": agent.configuration.get("output_schema")
        }
    )
    
    # Link to models used
    models = extract_models(agent.configuration)
    for model_name in models:
        model_node = await ontology.get_or_create_model_node(model_name)
        await ontology.add_relationship(
            agent_node_id,
            model_node.node_id,
            "uses_model"
        )
    
    # Link to tools used
    tools = extract_tools(agent.configuration)
    for tool_name in tools:
        tool_node = await ontology.get_or_create_tool_node(tool_name)
        await ontology.add_relationship(
            agent_node_id,
            tool_node.node_id,
            "uses_tool"
        )
    
    # Link to capabilities
    capabilities = extract_capabilities(agent)
    for capability in capabilities:
        cap_node = await ontology.get_or_create_capability_node(capability)
        await ontology.add_relationship(
            agent_node_id,
            cap_node.node_id,
            "has_capability"
        )
```

### Capability Extraction

```python
def extract_capabilities(agent: Agent) -> List[str]:
    """Extract capabilities from agent configuration"""
    capabilities = []
    
    # From description (using NLP/LLM)
    if agent.description:
        capabilities.extend(
            extract_capabilities_from_text(agent.description)
        )
    
    # From components
    config = agent.configuration
    
    if "text_generation" in config:
        capabilities.append("text_generation")
    
    if "question_answering" in config:
        capabilities.append("question_answering")
    
    if "data_extraction" in config:
        capabilities.append("data_extraction")
    
    return capabilities

def extract_capabilities_from_text(text: str) -> List[str]:
    """Use LLM to extract capabilities from text"""
    prompt = f"""
    Extract the capabilities from this agent description.
    Return a list of capability keywords.
    
    Description: {text}
    
    Capabilities:
    """
    
    # Call LLM
    response = call_llm(prompt)
    capabilities = parse_capabilities(response)
    
    return capabilities
```

---

## 24.5 Intelligent Routing

### Intent-Based Routing

```python
class IntentRouter:
    """Route user queries to appropriate agents"""
    
    def __init__(self, ontology: OntologyService):
        self.ontology = ontology
    
    async def route_query(
        self,
        query: str,
        context: HierarchyContext
    ) -> List[Agent]:
        """Find best agents for query"""
        
        # Extract intent
        intent = await self.extract_intent(query)
        
        # Find capabilities required
        required_capabilities = intent["capabilities"]
        
        # Find agents with those capabilities
        matching_agents = await self.find_agents_by_capabilities(
            required_capabilities,
            context.tenant_id
        )
        
        # Rank by relevance
        ranked_agents = await self.rank_agents(
            query,
            matching_agents
        )
        
        return ranked_agents
    
    async def extract_intent(self, query: str) -> dict:
        """Extract user intent from query"""
        prompt = f"""
        Analyze this user query and extract the intent.
        
        Query: {query}
        
        Return JSON with:
        - intent: main intent
        - capabilities: list of required capabilities
        - domain: application domain
        """
        
        response = call_llm(prompt)
        return json.loads(response)
    
    async def find_agents_by_capabilities(
        self,
        capabilities: List[str],
        tenant_id: str
    ) -> List[Agent]:
        """Find agents with required capabilities"""
        
        # Find capability nodes
        cap_nodes = []
        for cap in capabilities:
            node = await self.ontology.get_capability_node(cap)
            if node:
                cap_nodes.append(node)
        
        # Find agents connected to these capabilities
        agent_nodes = []
        for cap_node in cap_nodes:
            related = await self.ontology.find_related(
                cap_node.node_id,
                relationship_type="has_capability",
                reverse=True
            )
            agent_nodes.extend(related)
        
        # Get actual agents (with tenant filter)
        agents = []
        for node in agent_nodes:
            agent_id = node.properties["agent_id"]
            agent = await get_agent(agent_id, tenant_id)
            if agent:
                agents.append(agent)
        
        return agents
    
    async def rank_agents(
        self,
        query: str,
        agents: List[Agent]
    ) -> List[Agent]:
        """Rank agents by relevance"""
        
        # Calculate similarity scores
        scores = []
        for agent in agents:
            score = await self.calculate_similarity(query, agent)
            scores.append((agent, score))
        
        # Sort by score (descending)
        scores.sort(key=lambda x: x[1], reverse=True)
        
        return [agent for agent, score in scores]
    
    async def calculate_similarity(
        self,
        query: str,
        agent: Agent
    ) -> float:
        """Calculate query-agent similarity"""
        
        # Use embeddings
        query_embedding = get_embedding(query)
        agent_embedding = get_embedding(
            f"{agent.name} {agent.description}"
        )
        
        # Cosine similarity
        similarity = cosine_similarity(query_embedding, agent_embedding)
        
        return similarity
```

---

## 24.6 Agent Recommendations

### Recommendation System

```python
class AgentRecommender:
    """Recommend agents to users"""
    
    def __init__(self, ontology: OntologyService):
        self.ontology = ontology
    
    async def recommend_similar(
        self,
        agent_id: str,
        limit: int = 5
    ) -> List[Agent]:
        """Recommend similar agents"""
        
        # Get agent node
        agent_node = await self.ontology.get_agent_node(agent_id)
        
        # Find similar agents (graph-based)
        similar_nodes = await self.find_similar_agents(agent_node)
        
        # Convert to agents
        agents = []
        for node in similar_nodes[:limit]:
            agent = await get_agent(node.properties["agent_id"])
            agents.append(agent)
        
        return agents
    
    async def find_similar_agents(
        self,
        agent_node: OntologyNode
    ) -> List[OntologyNode]:
        """Find similar agents using graph similarity"""
        
        # Get agent's connections
        models = await self.ontology.find_related(
            agent_node.node_id,
            relationship_type="uses_model"
        )
        
        tools = await self.ontology.find_related(
            agent_node.node_id,
            relationship_type="uses_tool"
        )
        
        capabilities = await self.ontology.find_related(
            agent_node.node_id,
            relationship_type="has_capability"
        )
        
        # Find other agents with similar connections
        similar_agents = set()
        
        # Agents using same models
        for model in models:
            agents = await self.ontology.find_related(
                model.node_id,
                relationship_type="uses_model",
                reverse=True
            )
            similar_agents.update(agents)
        
        # Agents with same capabilities
        for capability in capabilities:
            agents = await self.ontology.find_related(
                capability.node_id,
                relationship_type="has_capability",
                reverse=True
            )
            similar_agents.update(agents)
        
        # Calculate similarity scores
        scored_agents = []
        for similar_agent in similar_agents:
            if similar_agent.node_id == agent_node.node_id:
                continue
            
            score = await self.calculate_graph_similarity(
                agent_node,
                similar_agent
            )
            scored_agents.append((similar_agent, score))
        
        # Sort by score
        scored_agents.sort(key=lambda x: x[1], reverse=True)
        
        return [agent for agent, score in scored_agents]
```

---

## 24.7 Implementation

### Complete Ontology System

```python
class PHTNOntologySystem:
    """PHTN's complete ontology system"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.ontology = OntologyService(db)
        self.router = IntentRouter(self.ontology)
        self.recommender = AgentRecommender(self.ontology)
    
    async def initialize(self):
        """Initialize ontology with base nodes"""
        
        # Create capability nodes
        capabilities = [
            "text_generation",
            "question_answering",
            "data_extraction",
            "summarization",
            "translation",
            "code_generation"
        ]
        
        for cap in capabilities:
            await self.ontology.add_node(
                node_type="capability",
                name=cap,
                properties={"name": cap}
            )
        
        # Create model nodes
        models = ["gpt-4", "gpt-3.5-turbo", "claude-3", "llama-2"]
        for model in models:
            await self.ontology.add_node(
                node_type="model",
                name=model,
                properties={"name": model}
            )
```

---

## 24.8 Hands-On Projects

### Project 24.1: Ontology Graph
Build knowledge graph for agents.

### Project 24.2: Intent Router
Implement intelligent routing.

### Project 24.3: Recommendation Engine
Build agent recommendation system.

---

## 24.9 Key Takeaways

✅ **Ontology = Knowledge representation**  
✅ **Graph structure: nodes + relationships**  
✅ **Capabilities extracted from agents**  
✅ **Intent-based routing**  
✅ **Similarity-based recommendations**  
✅ **PHTN uses ontology for smart agent discovery**  

---

## What's Next?

In **Chapter 25: Complete Request Flow**, you'll learn:
- End-to-end request walkthrough
- All layers working together
- Performance characteristics
- Debugging techniques

**Continue to:** `book/chapters/25_request_flow.md`

---

**End of Chapter 24**

Total Pages: ~40
