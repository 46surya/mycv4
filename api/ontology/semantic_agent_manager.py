"""
Semantic Agent Manager
Manages semantic analysis, reasoning, and relationships for intelligent agent orchestration.
"""

from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import asyncio
import json

from utils.telemetry import get_logger

logger = get_logger(__name__)

class SemanticAgentManager:
    """Manages semantic aspects of agent intelligence and relationships"""
    
    def __init__(self):
        self.semantic_cache: Dict[str, dict] = {}
        self.relationship_graph: Dict[str, List[str]] = {}
        self.semantic_rules: List[dict] = []
        
        # Load default semantic rules
        self._load_default_semantic_rules()
        
        logger.info("🧠 Semantic Agent Manager initialized")
    
    def _load_default_semantic_rules(self):
        """Load default semantic reasoning rules"""
        self.semantic_rules = [
            {
                "rule_id": "skill_complementarity",
                "description": "Agents with complementary skills work well together",
                "condition": "agent_a.skills ∩ agent_b.skills = ∅ AND agent_a.domain = agent_b.domain",
                "inference": "COMPLEMENTS",
                "confidence": 0.8
            },
            {
                "rule_id": "experience_hierarchy",
                "description": "Senior agents can mentor junior agents in same domain",
                "condition": "agent_a.experience > agent_b.experience AND agent_a.domain = agent_b.domain",
                "inference": "MENTORS",
                "confidence": 0.9
            },
            {
                "rule_id": "domain_expertise",
                "description": "Agents with deep domain knowledge lead domain-specific projects",
                "condition": "agent.domain_expertise > 0.8",
                "inference": "DOMAIN_LEADER",
                "confidence": 0.85
            }
        ]
    
    async def analyze_agent_semantics(self, agent_specification: dict) -> dict:
        """Perform comprehensive semantic analysis of an agent"""
        
        agent_id = agent_specification.get("agent_id", "unknown")
        
        logger.info(f"🔍 Analyzing semantics for agent {agent_id}")
        
        semantic_analysis = {
            "agent_id": agent_id,
            "semantic_class": await self._determine_semantic_class(agent_specification),
            "capability_vector": await self._extract_capability_vector(agent_specification),
            "domain_alignment": await self._analyze_domain_alignment(agent_specification),
            "skill_taxonomy": await self._build_skill_taxonomy(agent_specification),
            "complexity_score": await self._calculate_complexity_score(agent_specification),
            "collaboration_potential": await self._assess_collaboration_potential(agent_specification),
            "reasoning_capabilities": await self._analyze_reasoning_capabilities(agent_specification),
            "adaptation_capacity": await self._assess_adaptation_capacity(agent_specification),
            "semantic_fingerprint": await self._generate_semantic_fingerprint(agent_specification)
        }
        
        # Cache the analysis
        self.semantic_cache[agent_id] = semantic_analysis
        
        logger.info(f"✅ Semantic analysis completed for agent {agent_id}")
        
        return semantic_analysis
    
    async def analyze_requirements(self, requirements: dict) -> dict:
        """Analyze requirements to extract semantic meaning"""
        
        logger.info("🎯 Analyzing semantic requirements")
        
        semantic_requirements = {
            "required_capabilities": await self._extract_required_capabilities(requirements),
            "domain_requirements": await self._extract_domain_requirements(requirements),
            "collaboration_needs": await self._extract_collaboration_needs(requirements),
            "performance_expectations": await self._extract_performance_expectations(requirements),
            "contextual_constraints": await self._extract_contextual_constraints(requirements),
            "semantic_query": await self._build_semantic_query(requirements)
        }
        
        return semantic_requirements
    
    async def find_semantic_matches(self, semantic_requirements: dict) -> List[dict]:
        """Find agents that semantically match the requirements"""
        
        logger.info("🔍 Finding semantic matches")
        
        # This would typically query your ontological database
        # For now, we'll simulate with semantic matching logic
        
        matches = []
        
        # Simulate semantic matching against agent catalog
        for agent_id, analysis in self.semantic_cache.items():
            match_score = await self._calculate_semantic_match_score(
                analysis, semantic_requirements
            )
            
            if match_score > 0.5:  # Threshold for semantic match
                matches.append({
                    "agent_id": agent_id,
                    "semantic_analysis": analysis,
                    "match_score": match_score,
                    "match_reasoning": await self._explain_semantic_match(analysis, semantic_requirements)
                })
        
        # Sort by match score
        matches.sort(key=lambda x: x["match_score"], reverse=True)
        
        return matches
    
    async def analyze_agent_relationships(self, agent_group: List[str]) -> dict:
        """Analyze semantic relationships between agents"""
        
        logger.info(f"🔗 Analyzing relationships for {len(agent_group)} agents")
        
        relationships = {
            "direct_relationships": [],
            "indirect_relationships": [],
            "potential_conflicts": [],
            "collaboration_opportunities": [],
            "hierarchy_suggestions": []
        }
        
        # Analyze pairwise relationships
        for i, agent_a in enumerate(agent_group):
            for agent_b in agent_group[i+1:]:
                relationship = await self._analyze_pairwise_relationship(agent_a, agent_b)
                relationships["direct_relationships"].append(relationship)
                
                # Check for potential conflicts
                if relationship.get("conflict_potential", 0) > 0.7:
                    relationships["potential_conflicts"].append({
                        "agents": [agent_a, agent_b],
                        "conflict_type": relationship.get("conflict_type"),
                        "severity": relationship.get("conflict_potential")
                    })
                
                # Check for collaboration opportunities
                if relationship.get("collaboration_score", 0) > 0.8:
                    relationships["collaboration_opportunities"].append({
                        "agents": [agent_a, agent_b],
                        "collaboration_type": relationship.get("collaboration_type"),
                        "potential": relationship.get("collaboration_score")
                    })
        
        return relationships
    
    async def identify_optimization_opportunities(self, agent_group: List[str], performance_analysis: dict) -> List[dict]:
        """Identify optimization opportunities using semantic analysis"""
        
        logger.info(f"⚡ Identifying optimization opportunities for {len(agent_group)} agents")
        
        opportunities = []
        
        # Analyze performance patterns
        performance_patterns = performance_analysis.get("patterns", [])
        
        for pattern in performance_patterns:
            if pattern["type"] == "BOTTLENECK":
                opportunities.append({
                    "type": "PERFORMANCE_BOTTLENECK",
                    "description": f"Performance bottleneck detected in {pattern['location']}",
                    "affected_agents": pattern.get("affected_agents", []),
                    "optimization_potential": pattern.get("optimization_potential", 0.7),
                    "recommended_actions": [
                        "Scale high-performing agents",
                        "Redistribute workload",
                        "Optimize communication patterns"
                    ]
                })
            elif pattern["type"] == "UNDERUTILIZATION":
                opportunities.append({
                    "type": "RESOURCE_UNDERUTILIZATION",
                    "description": f"Agent underutilization detected",
                    "affected_agents": pattern.get("affected_agents", []),
                    "optimization_potential": pattern.get("optimization_potential", 0.6),
                    "recommended_actions": [
                        "Increase agent workload",
                        "Expand agent responsibilities",
                        "Cross-train with other agents"
                    ]
                })
        
        return opportunities
    
    async def _determine_semantic_class(self, agent_spec: dict) -> str:
        """Determine the semantic class of an agent"""
        agent_type = agent_spec.get("agent_type", "general")
        skills = agent_spec.get("skills", [])
        domain = agent_spec.get("domain", "general")
        
        # Build semantic class name
        if "qa" in agent_type.lower() or any("test" in skill.lower() for skill in skills):
            return "QualityAssuranceAgent"
        elif "dev" in agent_type.lower() or any("code" in skill.lower() for skill in skills):
            return "SoftwareDevelopmentAgent"
        elif "data" in agent_type.lower() or any("analytics" in skill.lower() for skill in skills):
            return "DataAnalysisAgent"
        else:
            return f"{domain.title()}DomainAgent"
    
    async def _extract_capability_vector(self, agent_spec: dict) -> List[float]:
        """Extract capability vector for semantic comparison"""
        capabilities = agent_spec.get("capabilities", [])
        skills = agent_spec.get("skills", [])
        
        # Create capability vector based on predefined dimensions
        capability_dimensions = [
            "technical_proficiency", "domain_expertise", "communication_skills",
            "problem_solving", "collaboration", "leadership", "adaptability",
            "creativity", "analytical_thinking", "project_management"
        ]
        
        vector = []
        for dimension in capability_dimensions:
            score = 0.5  # Default neutral score
            
            # Calculate score based on agent specification
            if dimension == "technical_proficiency":
                score = min(len(skills) * 0.2, 1.0)
            elif dimension == "domain_expertise":
                score = agent_spec.get("experience_level_score", 0.5)
            elif dimension == "collaboration":
                score = 0.8 if "team" in agent_spec.get("description", "").lower() else 0.5
            
            vector.append(score)
        
        return vector
    
    async def _analyze_domain_alignment(self, agent_spec: dict) -> dict:
        """Analyze how well agent aligns with different domains"""
        
        agent_domain = agent_spec.get("domain", "general")
        skills = agent_spec.get("skills", [])
        
        # Domain alignment scoring
        domains = {
            "technology": 0.0,
            "finance": 0.0,
            "healthcare": 0.0,
            "manufacturing": 0.0,
            "retail": 0.0,
            "education": 0.0
        }
        
        # Calculate alignment based on skills and agent type
        for skill in skills:
            skill_lower = skill.lower()
            if any(tech in skill_lower for tech in ["python", "java", "code", "software"]):
                domains["technology"] += 0.2
            elif any(fin in skill_lower for fin in ["finance", "accounting", "trading"]):
                domains["finance"] += 0.2
            elif any(health in skill_lower for health in ["medical", "healthcare", "clinical"]):
                domains["healthcare"] += 0.2
        
        # Normalize scores
        for domain in domains:
            domains[domain] = min(domains[domain], 1.0)
        
        return domains
    
    async def _build_skill_taxonomy(self, agent_spec: dict) -> dict:
        """Build hierarchical skill taxonomy for agent"""
        
        skills = agent_spec.get("skills", [])
        
        taxonomy = {
            "technical_skills": [],
            "soft_skills": [],
            "domain_skills": [],
            "tool_skills": [],
            "methodology_skills": []
        }
        
        for skill in skills:
            skill_lower = skill.lower()
            
            if any(tech in skill_lower for tech in ["python", "java", "sql", "api"]):
                taxonomy["technical_skills"].append(skill)
            elif any(soft in skill_lower for soft in ["communication", "leadership", "teamwork"]):
                taxonomy["soft_skills"].append(skill)
            elif any(tool in skill_lower for tool in ["selenium", "jenkins", "docker"]):
                taxonomy["tool_skills"].append(skill)
            elif any(method in skill_lower for method in ["agile", "scrum", "devops"]):
                taxonomy["methodology_skills"].append(skill)
            else:
                taxonomy["domain_skills"].append(skill)
        
        return taxonomy
    
    async def _calculate_complexity_score(self, agent_spec: dict) -> float:
        """Calculate agent complexity score for intelligent orchestration"""
        
        complexity_factors = [
            len(agent_spec.get("skills", [])) * 0.1,  # Skill diversity
            len(agent_spec.get("capabilities", [])) * 0.15,  # Capability count
            agent_spec.get("experience_level_score", 0.5),  # Experience level
            len(agent_spec.get("specializations", [])) * 0.1,  # Specialization count
        ]
        
        return min(sum(complexity_factors), 1.0)
    
    async def _assess_collaboration_potential(self, agent_spec: dict) -> float:
        """Assess agent's potential for collaboration"""
        
        collaboration_indicators = [
            "team" in agent_spec.get("description", "").lower(),
            "collaboration" in agent_spec.get("skills", []),
            "communication" in agent_spec.get("skills", []),
            agent_spec.get("experience_level", "").lower() in ["senior", "lead"]
        ]
        
        return sum(collaboration_indicators) / len(collaboration_indicators)
    
    async def _analyze_reasoning_capabilities(self, agent_spec: dict) -> dict:
        """Analyze agent's reasoning capabilities"""
        
        skills = agent_spec.get("skills", [])
        description = agent_spec.get("description", "").lower()
        
        reasoning_capabilities = {
            "logical_reasoning": 0.5,
            "analytical_thinking": 0.5,
            "problem_solving": 0.5,
            "pattern_recognition": 0.5,
            "decision_making": 0.5
        }
        
        # Assess based on skills and description
        for skill in skills:
            skill_lower = skill.lower()
            if any(analytical in skill_lower for analytical in ["analysis", "analytics", "data"]):
                reasoning_capabilities["analytical_thinking"] += 0.2
            if any(problem in skill_lower for problem in ["problem", "solving", "debugging"]):
                reasoning_capabilities["problem_solving"] += 0.2
        
        # Normalize scores
        for capability in reasoning_capabilities:
            reasoning_capabilities[capability] = min(reasoning_capabilities[capability], 1.0)
        
        return reasoning_capabilities
    
    async def _assess_adaptation_capacity(self, agent_spec: dict) -> float:
        """Assess agent's capacity to adapt to new contexts"""
        
        adaptation_factors = [
            len(agent_spec.get("skills", [])) > 5,  # Diverse skill set
            "adaptable" in agent_spec.get("description", "").lower(),
            "learning" in agent_spec.get("skills", []),
            agent_spec.get("experience_level", "").lower() in ["senior", "lead"]
        ]
        
        return sum(adaptation_factors) / len(adaptation_factors)
    
    async def _generate_semantic_fingerprint(self, agent_spec: dict) -> str:
        """Generate unique semantic fingerprint for agent"""
        
        # Create fingerprint based on key semantic properties
        fingerprint_components = [
            agent_spec.get("agent_type", ""),
            "|".join(sorted(agent_spec.get("skills", []))),
            agent_spec.get("domain", ""),
            agent_spec.get("experience_level", "")
        ]
        
        fingerprint = "|".join(fingerprint_components)
        
        # Generate hash for compact representation
        import hashlib
        return hashlib.md5(fingerprint.encode()).hexdigest()[:16]
    
    async def _extract_required_capabilities(self, requirements: dict) -> List[str]:
        """Extract required capabilities from requirements"""
        
        capabilities = []
        
        # Extract from explicit requirements
        if "capabilities" in requirements:
            capabilities.extend(requirements["capabilities"])
        
        # Infer from description
        description = requirements.get("description", "").lower()
        if "test" in description or "qa" in description:
            capabilities.extend(["testing", "quality_assurance", "validation"])
        if "develop" in description or "code" in description:
            capabilities.extend(["software_development", "programming", "coding"])
        if "data" in description or "analytics" in description:
            capabilities.extend(["data_analysis", "analytics", "reporting"])
        
        return list(set(capabilities))  # Remove duplicates
    
    async def _extract_domain_requirements(self, requirements: dict) -> dict:
        """Extract domain-specific requirements"""
        
        return {
            "primary_domain": requirements.get("domain", "general"),
            "secondary_domains": requirements.get("secondary_domains", []),
            "domain_expertise_level": requirements.get("expertise_level", "intermediate"),
            "cross_domain_requirements": requirements.get("cross_domain", False)
        }
    
    async def _extract_collaboration_needs(self, requirements: dict) -> dict:
        """Extract collaboration requirements"""
        
        return {
            "team_size": requirements.get("team_size", 1),
            "collaboration_style": requirements.get("collaboration_style", "cooperative"),
            "communication_frequency": requirements.get("communication_frequency", "regular"),
            "coordination_complexity": requirements.get("coordination_complexity", "medium")
        }
    
    async def _extract_performance_expectations(self, requirements: dict) -> dict:
        """Extract performance expectations"""
        
        return {
            "response_time": requirements.get("response_time", "standard"),
            "accuracy_requirements": requirements.get("accuracy", 0.95),
            "throughput_expectations": requirements.get("throughput", "medium"),
            "availability_requirements": requirements.get("availability", 0.99)
        }
    
    async def _extract_contextual_constraints(self, requirements: dict) -> dict:
        """Extract contextual constraints"""
        
        return {
            "regulatory_constraints": requirements.get("regulatory", []),
            "security_requirements": requirements.get("security_level", "standard"),
            "compliance_needs": requirements.get("compliance", []),
            "operational_constraints": requirements.get("operational_constraints", {})
        }
    
    async def _build_semantic_query(self, requirements: dict) -> str:
        """Build semantic query for agent discovery"""
        
        query_components = []
        
        if requirements.get("agent_type"):
            query_components.append(f"agentType:{requirements['agent_type']}")
        
        if requirements.get("skills"):
            skills_query = " OR ".join([f"skill:{skill}" for skill in requirements["skills"]])
            query_components.append(f"({skills_query})")
        
        if requirements.get("domain"):
            query_components.append(f"domain:{requirements['domain']}")
        
        return " AND ".join(query_components)
    
    async def _calculate_semantic_match_score(self, agent_analysis: dict, requirements: dict) -> float:
        """Calculate semantic match score between agent and requirements"""
        
        scores = []
        
        # Capability matching
        agent_capabilities = agent_analysis.get("capability_vector", [])
        required_capabilities = requirements.get("required_capabilities", [])
        
        if agent_capabilities and required_capabilities:
            # Simplified capability matching
            capability_score = len(set(agent_capabilities) & set(required_capabilities)) / len(required_capabilities)
            scores.append(capability_score)
        
        # Domain alignment
        agent_domains = agent_analysis.get("domain_alignment", {})
        required_domain = requirements.get("domain_requirements", {}).get("primary_domain", "general")
        
        domain_score = agent_domains.get(required_domain, 0.5)
        scores.append(domain_score)
        
        # Complexity matching
        agent_complexity = agent_analysis.get("complexity_score", 0.5)
        required_complexity = requirements.get("performance_expectations", {}).get("complexity", 0.5)
        
        complexity_score = 1.0 - abs(agent_complexity - required_complexity)
        scores.append(complexity_score)
        
        return sum(scores) / len(scores) if scores else 0.0
    
    async def _explain_semantic_match(self, agent_analysis: dict, requirements: dict) -> str:
        """Explain why an agent semantically matches requirements"""
        
        explanations = []
        
        # Capability explanation
        agent_capabilities = agent_analysis.get("capability_vector", [])
        required_capabilities = requirements.get("required_capabilities", [])
        
        if agent_capabilities and required_capabilities:
            matching_capabilities = set(agent_capabilities) & set(required_capabilities)
            if matching_capabilities:
                explanations.append(f"Matching capabilities: {', '.join(matching_capabilities)}")
        
        # Domain explanation
        agent_domains = agent_analysis.get("domain_alignment", {})
        required_domain = requirements.get("domain_requirements", {}).get("primary_domain")
        
        if required_domain and agent_domains.get(required_domain, 0) > 0.7:
            explanations.append(f"Strong alignment with {required_domain} domain")
        
        # Semantic class explanation
        semantic_class = agent_analysis.get("semantic_class", "")
        if semantic_class:
            explanations.append(f"Semantic class: {semantic_class}")
        
        return "; ".join(explanations) if explanations else "General semantic compatibility"
    
    async def _analyze_pairwise_relationship(self, agent_a: str, agent_b: str) -> dict:
        """Analyze relationship between two agents"""
        
        # Get cached analyses
        analysis_a = self.semantic_cache.get(agent_a, {})
        analysis_b = self.semantic_cache.get(agent_b, {})
        
        relationship = {
            "agent_a": agent_a,
            "agent_b": agent_b,
            "relationship_type": "NEUTRAL",
            "collaboration_score": 0.5,
            "conflict_potential": 0.1,
            "complementarity": 0.5,
            "semantic_distance": 0.5
        }
        
        # Calculate collaboration score
        if analysis_a and analysis_b:
            collab_a = analysis_a.get("collaboration_potential", 0.5)
            collab_b = analysis_b.get("collaboration_potential", 0.5)
            relationship["collaboration_score"] = (collab_a + collab_b) / 2
            
            # Calculate semantic distance
            fingerprint_a = analysis_a.get("semantic_fingerprint", "")
            fingerprint_b = analysis_b.get("semantic_fingerprint", "")
            
            if fingerprint_a and fingerprint_b:
                # Simple string similarity for semantic distance
                similarity = len(set(fingerprint_a) & set(fingerprint_b)) / len(set(fingerprint_a) | set(fingerprint_b))
                relationship["semantic_distance"] = 1.0 - similarity
                relationship["complementarity"] = similarity
        
        # Determine relationship type
        if relationship["collaboration_score"] > 0.8:
            relationship["relationship_type"] = "COLLABORATIVE"
        elif relationship["complementarity"] > 0.7:
            relationship["relationship_type"] = "COMPLEMENTARY"
        elif relationship["semantic_distance"] < 0.3:
            relationship["relationship_type"] = "SIMILAR"
        
        return relationship

