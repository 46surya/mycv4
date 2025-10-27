-- =============================================================================
-- PHTN AI Platform - AI Agent Types Table
-- Database: phtnai-platform-db
-- Fundamental AI agent architecture types (Reactive, Goal-Directed, etc.)
-- Created: 2025-10-09
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_agent_types CASCADE;

-- Create AI agent types table
CREATE TABLE phtnai_ai_agent_types (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_type_id VARCHAR(100) UNIQUE NOT NULL,
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    
    -- Agent architecture classification
    architecture_paradigm VARCHAR(50) NOT NULL, -- REACTIVE, DELIBERATIVE, HYBRID, LEARNING, MULTI_AGENT
    agent_model VARCHAR(50) NOT NULL, -- SIMPLE_REFLEX, MODEL_BASED, GOAL_BASED, UTILITY_BASED, LEARNING
    reasoning_type VARCHAR(50) DEFAULT 'RULE_BASED', -- RULE_BASED, PROBABILISTIC, LOGIC_BASED, NEURAL, HYBRID
    
    -- Agent characteristics
    autonomy_level VARCHAR(20) DEFAULT 'SEMI_AUTONOMOUS', -- MANUAL, SEMI_AUTONOMOUS, AUTONOMOUS, FULLY_AUTONOMOUS
    decision_making VARCHAR(30) DEFAULT 'DETERMINISTIC', -- DETERMINISTIC, PROBABILISTIC, FUZZY, NEURAL, EVOLUTIONARY
    learning_capability VARCHAR(30) DEFAULT 'STATIC', -- STATIC, SUPERVISED, UNSUPERVISED, REINFORCEMENT, TRANSFER
    
    -- Environment interaction
    environment_type VARCHAR(30) DEFAULT 'DETERMINISTIC', -- DETERMINISTIC, STOCHASTIC, PARTIALLY_OBSERVABLE, DYNAMIC
    state_representation VARCHAR(30) DEFAULT 'DISCRETE', -- DISCRETE, CONTINUOUS, HYBRID, SYMBOLIC, DISTRIBUTED
    action_space VARCHAR(30) DEFAULT 'FINITE', -- FINITE, INFINITE, CONTINUOUS, DISCRETE, HYBRID
    
    -- Knowledge and memory
    knowledge_representation VARCHAR(30) DEFAULT 'SYMBOLIC', -- SYMBOLIC, CONNECTIONIST, HYBRID, PROBABILISTIC, FUZZY
    memory_type VARCHAR(30) DEFAULT 'SHORT_TERM', -- SHORT_TERM, LONG_TERM, EPISODIC, SEMANTIC, WORKING
    belief_system VARCHAR(30) DEFAULT 'CLOSED_WORLD', -- CLOSED_WORLD, OPEN_WORLD, PROBABILISTIC, FUZZY, MODAL
    
    -- Communication and collaboration
    communication_capability BOOLEAN DEFAULT FALSE, -- Whether agent can communicate with other agents
    collaboration_model VARCHAR(30) DEFAULT 'NONE', -- NONE, COOPERATIVE, COMPETITIVE, NEGOTIATION, AUCTION
    multi_agent_coordination BOOLEAN DEFAULT FALSE, -- Whether agent supports multi-agent coordination
    
    -- Planning and execution
    planning_capability BOOLEAN DEFAULT FALSE, -- Whether agent can plan
    planning_horizon VARCHAR(20) DEFAULT 'SHORT_TERM', -- SHORT_TERM, MEDIUM_TERM, LONG_TERM, INFINITE
    execution_model VARCHAR(30) DEFAULT 'SEQUENTIAL', -- SEQUENTIAL, PARALLEL, CONCURRENT, DISTRIBUTED, PIPELINE
    
    -- Adaptation and evolution
    adaptation_mechanism VARCHAR(30) DEFAULT 'NONE', -- NONE, PARAMETER_TUNING, STRUCTURE_MODIFICATION, EVOLUTIONARY
    evolution_capability BOOLEAN DEFAULT FALSE, -- Whether agent can evolve its structure
    self_modification BOOLEAN DEFAULT FALSE, -- Whether agent can modify itself
    
    -- Performance characteristics
    response_time_class VARCHAR(20) DEFAULT 'REAL_TIME', -- REAL_TIME, NEAR_REAL_TIME, BATCH, OFFLINE
    scalability_pattern VARCHAR(30) DEFAULT 'VERTICAL', -- VERTICAL, HORIZONTAL, ELASTIC, DISTRIBUTED
    fault_tolerance VARCHAR(20) DEFAULT 'BASIC', -- NONE, BASIC, INTERMEDIATE, ADVANCED, SELF_HEALING
    
    -- Implementation requirements
    computational_complexity VARCHAR(20) DEFAULT 'POLYNOMIAL', -- CONSTANT, LINEAR, POLYNOMIAL, EXPONENTIAL, UNDECIDABLE
    resource_requirements VARCHAR(20) DEFAULT 'MEDIUM', -- LOW, MEDIUM, HIGH, VERY_HIGH, EXTREME
    deployment_complexity VARCHAR(20) DEFAULT 'MEDIUM', -- SIMPLE, MEDIUM, COMPLEX, VERY_COMPLEX, EXPERT
    
    -- Quality attributes
    reliability_class VARCHAR(20) DEFAULT 'STANDARD', -- BASIC, STANDARD, HIGH, MISSION_CRITICAL, SAFETY_CRITICAL
    predictability VARCHAR(20) DEFAULT 'DETERMINISTIC', -- DETERMINISTIC, PROBABILISTIC, CHAOTIC, EMERGENT
    explainability VARCHAR(20) DEFAULT 'TRANSPARENT', -- TRANSPARENT, INTERPRETABLE, BLACK_BOX, EXPLAINABLE
    
    -- Standards and compliance
    ai_ethics_compliance BOOLEAN DEFAULT TRUE, -- Whether agent follows AI ethics guidelines
    safety_certification VARCHAR(30) DEFAULT 'STANDARD', -- BASIC, STANDARD, HIGH_ASSURANCE, SAFETY_CRITICAL
    regulatory_compliance JSONB DEFAULT '[]', -- Array of regulatory frameworks supported
    
    -- Research and academic foundation
    theoretical_foundation VARCHAR(50), -- Academic or theoretical foundation
    research_papers JSONB DEFAULT '[]', -- Array of foundational research papers
    academic_references JSONB DEFAULT '[]', -- Array of academic references
    
    -- Status and lifecycle
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, DEPRECATED, EXPERIMENTAL, THEORETICAL
    maturity_level VARCHAR(20) DEFAULT 'ESTABLISHED', -- THEORETICAL, EXPERIMENTAL, PROTOTYPE, ESTABLISHED, MATURE
    
    -- Audit fields
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_by UUID,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_by UUID,
    version INTEGER DEFAULT 1,
    
    -- Soft delete
    deleted_at TIMESTAMP WITH TIME ZONE,
    deleted_by UUID,
    is_deleted BOOLEAN DEFAULT FALSE
);

-- Create indexes for performance
CREATE INDEX idx_phtnai_ai_agent_types_agent_type_id ON phtnai_ai_agent_types(agent_type_id);
CREATE INDEX idx_phtnai_ai_agent_types_name ON phtnai_ai_agent_types(name);
CREATE INDEX idx_phtnai_ai_agent_types_architecture_paradigm ON phtnai_ai_agent_types(architecture_paradigm);
CREATE INDEX idx_phtnai_ai_agent_types_agent_model ON phtnai_ai_agent_types(agent_model);
CREATE INDEX idx_phtnai_ai_agent_types_reasoning_type ON phtnai_ai_agent_types(reasoning_type);
CREATE INDEX idx_phtnai_ai_agent_types_autonomy_level ON phtnai_ai_agent_types(autonomy_level);
CREATE INDEX idx_phtnai_ai_agent_types_learning_capability ON phtnai_ai_agent_types(learning_capability);
CREATE INDEX idx_phtnai_ai_agent_types_status ON phtnai_ai_agent_types(status);
CREATE INDEX idx_phtnai_ai_agent_types_maturity_level ON phtnai_ai_agent_types(maturity_level);
CREATE INDEX idx_phtnai_ai_agent_types_created_at ON phtnai_ai_agent_types(created_at);
CREATE INDEX idx_phtnai_ai_agent_types_not_deleted ON phtnai_ai_agent_types(id) WHERE is_deleted = FALSE;

-- Add comments for documentation
COMMENT ON TABLE phtnai_ai_agent_types IS 'Fundamental AI agent architecture types and paradigms (Reactive, Goal-Directed, etc.)';
COMMENT ON COLUMN phtnai_ai_agent_types.agent_type_id IS 'Unique identifier for agent architecture type';
COMMENT ON COLUMN phtnai_ai_agent_types.architecture_paradigm IS 'Fundamental agent architecture paradigm';
COMMENT ON COLUMN phtnai_ai_agent_types.agent_model IS 'Core agent model type based on AI research';
COMMENT ON COLUMN phtnai_ai_agent_types.reasoning_type IS 'Type of reasoning mechanism used by agent';
COMMENT ON COLUMN phtnai_ai_agent_types.autonomy_level IS 'Level of autonomy in decision making';
COMMENT ON COLUMN phtnai_ai_agent_types.learning_capability IS 'Learning and adaptation capabilities';

-- Create trigger for updated_at
CREATE OR REPLACE FUNCTION update_phtnai_ai_agent_types_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    NEW.version = OLD.version + 1;
    
    -- Auto-generate display_name if not provided
    IF NEW.display_name IS NULL OR NEW.display_name = '' THEN
        NEW.display_name = NEW.name;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_ai_agent_types_updated_at
    BEFORE UPDATE ON phtnai_ai_agent_types
    FOR EACH ROW
    EXECUTE FUNCTION update_phtnai_ai_agent_types_updated_at();

-- Create trigger for display_name on insert
CREATE OR REPLACE FUNCTION set_phtnai_ai_agent_types_display_name()
RETURNS TRIGGER AS $$
BEGIN
    -- Auto-generate display_name if not provided
    IF NEW.display_name IS NULL OR NEW.display_name = '' THEN
        NEW.display_name = NEW.name;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_ai_agent_types_set_display_name
    BEFORE INSERT ON phtnai_ai_agent_types
    FOR EACH ROW
    EXECUTE FUNCTION set_phtnai_ai_agent_types_display_name();

-- Insert fundamental AI agent types based on AI research
INSERT INTO phtnai_ai_agent_types (
    agent_type_id,
    name,
    display_name,
    description,
    architecture_paradigm,
    agent_model,
    reasoning_type,
    autonomy_level,
    decision_making,
    learning_capability,
    environment_type,
    state_representation,
    action_space,
    knowledge_representation,
    memory_type,
    belief_system,
    communication_capability,
    collaboration_model,
    multi_agent_coordination,
    planning_capability,
    planning_horizon,
    execution_model,
    adaptation_mechanism,
    evolution_capability,
    self_modification,
    response_time_class,
    scalability_pattern,
    fault_tolerance,
    computational_complexity,
    resource_requirements,
    deployment_complexity,
    reliability_class,
    predictability,
    explainability,
    ai_ethics_compliance,
    safety_certification,
    theoretical_foundation,
    status,
    maturity_level,
    created_by
) VALUES

-- 1. REACTIVE AGENTS
('REACTIVE_SIMPLE_REFLEX', 'Simple Reflex Agent', 'Simple Reactive Agent', 'Basic reactive agent that responds to current perceptions without internal state or memory. Acts purely on stimulus-response patterns.', 'REACTIVE', 'SIMPLE_REFLEX', 'RULE_BASED', 'SEMI_AUTONOMOUS', 'DETERMINISTIC', 'STATIC', 'DETERMINISTIC', 'DISCRETE', 'FINITE', 'SYMBOLIC', 'SHORT_TERM', 'CLOSED_WORLD', false, 'NONE', false, false, 'SHORT_TERM', 'SEQUENTIAL', 'NONE', false, false, 'REAL_TIME', 'VERTICAL', 'BASIC', 'LINEAR', 'LOW', 'SIMPLE', 'STANDARD', 'DETERMINISTIC', 'TRANSPARENT', true, 'STANDARD', 'Russell & Norvig - Artificial Intelligence: A Modern Approach', 'ACTIVE', 'ESTABLISHED', '00000000-0000-0000-0000-000000000001'::uuid),

('REACTIVE_MODEL_BASED', 'Model-Based Reflex Agent', 'Model-Based Reactive Agent', 'Reactive agent that maintains internal state and model of the world to handle partially observable environments.', 'REACTIVE', 'MODEL_BASED', 'RULE_BASED', 'SEMI_AUTONOMOUS', 'DETERMINISTIC', 'STATIC', 'PARTIALLY_OBSERVABLE', 'DISCRETE', 'FINITE', 'SYMBOLIC', 'WORKING', 'CLOSED_WORLD', false, 'NONE', false, false, 'SHORT_TERM', 'SEQUENTIAL', 'NONE', false, false, 'REAL_TIME', 'VERTICAL', 'BASIC', 'POLYNOMIAL', 'MEDIUM', 'MEDIUM', 'STANDARD', 'DETERMINISTIC', 'INTERPRETABLE', true, 'STANDARD', 'Russell & Norvig - AI: Modern Approach, Chapter 2', 'ACTIVE', 'ESTABLISHED', '00000000-0000-0000-0000-000000000001'::uuid),

-- 2. GOAL-DIRECTED AGENTS
('GOAL_DIRECTED_BASIC', 'Goal-Based Agent', 'Goal-Directed Agent', 'Agent that acts to achieve specific goals, using search and planning to find action sequences that lead to goal states.', 'DELIBERATIVE', 'GOAL_BASED', 'LOGIC_BASED', 'AUTONOMOUS', 'PROBABILISTIC', 'SUPERVISED', 'STOCHASTIC', 'DISCRETE', 'FINITE', 'SYMBOLIC', 'LONG_TERM', 'OPEN_WORLD', false, 'COOPERATIVE', false, true, 'MEDIUM_TERM', 'SEQUENTIAL', 'PARAMETER_TUNING', false, false, 'NEAR_REAL_TIME', 'VERTICAL', 'INTERMEDIATE', 'POLYNOMIAL', 'MEDIUM', 'MEDIUM', 'HIGH', 'PROBABILISTIC', 'INTERPRETABLE', true, 'STANDARD', 'Stuart Russell, Peter Norvig - Goal-Based Agents', 'ACTIVE', 'ESTABLISHED', '00000000-0000-0000-0000-000000000001'::uuid),

('GOAL_DIRECTED_UTILITY', 'Utility-Based Agent', 'Utility-Maximizing Agent', 'Agent that acts to maximize expected utility, making rational decisions by comparing different possible actions and their outcomes.', 'DELIBERATIVE', 'UTILITY_BASED', 'PROBABILISTIC', 'AUTONOMOUS', 'PROBABILISTIC', 'REINFORCEMENT', 'STOCHASTIC', 'CONTINUOUS', 'CONTINUOUS', 'PROBABILISTIC', 'LONG_TERM', 'PROBABILISTIC', false, 'COMPETITIVE', false, true, 'LONG_TERM', 'PARALLEL', 'PARAMETER_TUNING', false, false, 'NEAR_REAL_TIME', 'HORIZONTAL', 'ADVANCED', 'EXPONENTIAL', 'HIGH', 'COMPLEX', 'HIGH', 'PROBABILISTIC', 'EXPLAINABLE', true, 'HIGH_ASSURANCE', 'Decision Theory, Utility Theory, Rational Choice', 'ACTIVE', 'ESTABLISHED', '00000000-0000-0000-0000-000000000001'::uuid),

-- 3. HYBRID AGENTS
('HYBRID_REACTIVE_DELIBERATIVE', 'Hybrid Agent', 'Hybrid Reactive-Deliberative Agent', 'Agent combining reactive and deliberative capabilities, using layered architecture for both immediate responses and long-term planning.', 'HYBRID', 'UTILITY_BASED', 'HYBRID', 'AUTONOMOUS', 'HYBRID', 'CONTINUOUS', 'DYNAMIC', 'HYBRID', 'HYBRID', 'HYBRID', 'EPISODIC', 'PROBABILISTIC', true, 'COOPERATIVE', true, true, 'LONG_TERM', 'CONCURRENT', 'STRUCTURE_MODIFICATION', true, false, 'REAL_TIME', 'ELASTIC', 'ADVANCED', 'EXPONENTIAL', 'HIGH', 'COMPLEX', 'HIGH', 'PROBABILISTIC', 'EXPLAINABLE', true, 'HIGH_ASSURANCE', 'Layered Architecture, BDI (Belief-Desire-Intention)', 'ACTIVE', 'ESTABLISHED', '00000000-0000-0000-0000-000000000001'::uuid),

('HYBRID_BDI', 'BDI Agent', 'Belief-Desire-Intention Agent', 'Agent based on BDI architecture with beliefs about the world, desires (goals), and intentions (planned actions).', 'HYBRID', 'GOAL_BASED', 'LOGIC_BASED', 'AUTONOMOUS', 'PROBABILISTIC', 'CONTINUOUS', 'PARTIALLY_OBSERVABLE', 'SYMBOLIC', 'FINITE', 'SYMBOLIC', 'EPISODIC', 'OPEN_WORLD', true, 'NEGOTIATION', true, true, 'LONG_TERM', 'CONCURRENT', 'STRUCTURE_MODIFICATION', true, false, 'NEAR_REAL_TIME', 'HORIZONTAL', 'ADVANCED', 'EXPONENTIAL', 'HIGH', 'VERY_COMPLEX', 'MISSION_CRITICAL', 'PROBABILISTIC', 'EXPLAINABLE', true, 'HIGH_ASSURANCE', 'Michael Bratman - BDI Architecture, Anand Rao & Michael Georgeff', 'ACTIVE', 'ESTABLISHED', '00000000-0000-0000-0000-000000000001'::uuid),

-- 4. LEARNING AGENTS
('LEARNING_REINFORCEMENT', 'Reinforcement Learning Agent', 'RL Agent', 'Agent that learns optimal behavior through trial and error interaction with environment, using rewards and punishments.', 'LEARNING', 'LEARNING', 'NEURAL', 'AUTONOMOUS', 'PROBABILISTIC', 'REINFORCEMENT', 'STOCHASTIC', 'CONTINUOUS', 'CONTINUOUS', 'CONNECTIONIST', 'EPISODIC', 'PROBABILISTIC', false, 'COMPETITIVE', false, true, 'LONG_TERM', 'PARALLEL', 'EVOLUTIONARY', true, true, 'BATCH', 'HORIZONTAL', 'SELF_HEALING', 'EXPONENTIAL', 'VERY_HIGH', 'COMPLEX', 'HIGH', 'PROBABILISTIC', 'BLACK_BOX', true, 'HIGH_ASSURANCE', 'Richard Sutton & Andrew Barto - Reinforcement Learning', 'ACTIVE', 'ESTABLISHED', '00000000-0000-0000-0000-000000000001'::uuid),

('LEARNING_DEEP_RL', 'Deep Reinforcement Learning Agent', 'Deep RL Agent', 'Agent combining deep neural networks with reinforcement learning for complex decision making in high-dimensional spaces.', 'LEARNING', 'LEARNING', 'NEURAL', 'FULLY_AUTONOMOUS', 'NEURAL', 'REINFORCEMENT', 'STOCHASTIC', 'CONTINUOUS', 'CONTINUOUS', 'CONNECTIONIST', 'LONG_TERM', 'PROBABILISTIC', false, 'COMPETITIVE', false, true, 'LONG_TERM', 'DISTRIBUTED', 'EVOLUTIONARY', true, true, 'BATCH', 'ELASTIC', 'SELF_HEALING', 'EXPONENTIAL', 'EXTREME', 'EXPERT', 'MISSION_CRITICAL', 'CHAOTIC', 'BLACK_BOX', true, 'SAFETY_CRITICAL', 'Deep Q-Networks (DQN), Actor-Critic Methods, Policy Gradients', 'ACTIVE', 'MATURE', '00000000-0000-0000-0000-000000000001'::uuid),

-- 5. MULTI-AGENT SYSTEMS
('MULTI_AGENT_COOPERATIVE', 'Cooperative Multi-Agent', 'Cooperative Agent', 'Agent designed to work cooperatively with other agents to achieve shared goals through coordination and collaboration.', 'MULTI_AGENT', 'UTILITY_BASED', 'HYBRID', 'AUTONOMOUS', 'PROBABILISTIC', 'CONTINUOUS', 'DYNAMIC', 'DISTRIBUTED', 'HYBRID', 'DISTRIBUTED', 'SEMANTIC', 'OPEN_WORLD', true, 'COOPERATIVE', true, true, 'LONG_TERM', 'DISTRIBUTED', 'EVOLUTIONARY', true, false, 'NEAR_REAL_TIME', 'DISTRIBUTED', 'ADVANCED', 'EXPONENTIAL', 'HIGH', 'VERY_COMPLEX', 'MISSION_CRITICAL', 'EMERGENT', 'EXPLAINABLE', true, 'HIGH_ASSURANCE', 'Distributed AI, Multi-Agent Systems Theory', 'ACTIVE', 'ESTABLISHED', '00000000-0000-0000-0000-000000000001'::uuid),

('MULTI_AGENT_COMPETITIVE', 'Competitive Multi-Agent', 'Competitive Agent', 'Agent designed to compete with other agents in game-theoretic environments, optimizing for individual or team advantage.', 'MULTI_AGENT', 'UTILITY_BASED', 'PROBABILISTIC', 'AUTONOMOUS', 'PROBABILISTIC', 'REINFORCEMENT', 'STOCHASTIC', 'CONTINUOUS', 'CONTINUOUS', 'PROBABILISTIC', 'EPISODIC', 'PROBABILISTIC', true, 'COMPETITIVE', true, true, 'MEDIUM_TERM', 'CONCURRENT', 'EVOLUTIONARY', true, false, 'REAL_TIME', 'HORIZONTAL', 'ADVANCED', 'EXPONENTIAL', 'HIGH', 'COMPLEX', 'HIGH', 'CHAOTIC', 'EXPLAINABLE', true, 'STANDARD', 'Game Theory, Nash Equilibrium, Multi-Agent Learning', 'ACTIVE', 'ESTABLISHED', '00000000-0000-0000-0000-000000000001'::uuid),

-- 6. SPECIALIZED ARCHITECTURES
('SPECIALIZED_BLACKBOARD', 'Blackboard Architecture Agent', 'Blackboard Agent', 'Agent using blackboard architecture for collaborative problem solving with multiple knowledge sources.', 'HYBRID', 'UTILITY_BASED', 'HYBRID', 'SEMI_AUTONOMOUS', 'PROBABILISTIC', 'CONTINUOUS', 'PARTIALLY_OBSERVABLE', 'SYMBOLIC', 'DISCRETE', 'SYMBOLIC', 'SEMANTIC', 'OPEN_WORLD', true, 'COOPERATIVE', true, true, 'MEDIUM_TERM', 'CONCURRENT', 'STRUCTURE_MODIFICATION', true, false, 'NEAR_REAL_TIME', 'HORIZONTAL', 'INTERMEDIATE', 'POLYNOMIAL', 'MEDIUM', 'COMPLEX', 'STANDARD', 'PROBABILISTIC', 'INTERPRETABLE', true, 'STANDARD', 'Blackboard Systems, Expert Systems Architecture', 'ACTIVE', 'ESTABLISHED', '00000000-0000-0000-0000-000000000001'::uuid),

('SPECIALIZED_SUBSUMPTION', 'Subsumption Architecture Agent', 'Subsumption Agent', 'Agent using subsumption architecture with layered behavioral competences for robust real-world operation.', 'REACTIVE', 'SIMPLE_REFLEX', 'RULE_BASED', 'SEMI_AUTONOMOUS', 'DETERMINISTIC', 'STATIC', 'DYNAMIC', 'CONTINUOUS', 'CONTINUOUS', 'CONNECTIONIST', 'SHORT_TERM', 'CLOSED_WORLD', false, 'NONE', false, false, 'SHORT_TERM', 'PARALLEL', 'NONE', false, false, 'REAL_TIME', 'VERTICAL', 'SELF_HEALING', 'LINEAR', 'LOW', 'MEDIUM', 'HIGH', 'DETERMINISTIC', 'TRANSPARENT', true, 'SAFETY_CRITICAL', 'Rodney Brooks - Subsumption Architecture, Behavior-Based Robotics', 'ACTIVE', 'ESTABLISHED', '00000000-0000-0000-0000-000000000001'::uuid),

-- 7. COGNITIVE ARCHITECTURES
('COGNITIVE_ACT_R', 'ACT-R Cognitive Agent', 'ACT-R Agent', 'Agent based on ACT-R cognitive architecture modeling human cognitive processes and learning mechanisms.', 'LEARNING', 'LEARNING', 'HYBRID', 'SEMI_AUTONOMOUS', 'PROBABILISTIC', 'TRANSFER', 'PARTIALLY_OBSERVABLE', 'HYBRID', 'DISCRETE', 'HYBRID', 'EPISODIC', 'PROBABILISTIC', false, 'NONE', false, true, 'LONG_TERM', 'SEQUENTIAL', 'PARAMETER_TUNING', true, false, 'NEAR_REAL_TIME', 'VERTICAL', 'INTERMEDIATE', 'POLYNOMIAL', 'MEDIUM', 'COMPLEX', 'STANDARD', 'PROBABILISTIC', 'EXPLAINABLE', true, 'STANDARD', 'John Anderson - ACT-R Cognitive Architecture', 'ACTIVE', 'ESTABLISHED', '00000000-0000-0000-0000-000000000001'::uuid),

('COGNITIVE_SOAR', 'SOAR Cognitive Agent', 'SOAR Agent', 'Agent based on SOAR cognitive architecture for general intelligence with learning, reasoning, and problem-solving capabilities.', 'LEARNING', 'LEARNING', 'HYBRID', 'AUTONOMOUS', 'HYBRID', 'TRANSFER', 'PARTIALLY_OBSERVABLE', 'SYMBOLIC', 'DISCRETE', 'SYMBOLIC', 'LONG_TERM', 'OPEN_WORLD', true, 'COOPERATIVE', true, true, 'LONG_TERM', 'CONCURRENT', 'STRUCTURE_MODIFICATION', true, true, 'NEAR_REAL_TIME', 'HORIZONTAL', 'ADVANCED', 'EXPONENTIAL', 'HIGH', 'VERY_COMPLEX', 'MISSION_CRITICAL', 'PROBABILISTIC', 'EXPLAINABLE', true, 'HIGH_ASSURANCE', 'John Laird, Allen Newell, Paul Rosenbloom - SOAR Architecture', 'ACTIVE', 'ESTABLISHED', '00000000-0000-0000-0000-000000000001'::uuid);

-- Verify all agent types were created
DO $$
DECLARE
    agent_type_count INTEGER;
    paradigms_list TEXT;
    models_list TEXT;
BEGIN
    SELECT COUNT(*) INTO agent_type_count FROM phtnai_ai_agent_types WHERE is_deleted = FALSE;
    
    SELECT string_agg(DISTINCT architecture_paradigm, ', ' ORDER BY architecture_paradigm)
    INTO paradigms_list
    FROM phtnai_ai_agent_types WHERE is_deleted = FALSE;
    
    SELECT string_agg(DISTINCT agent_model, ', ' ORDER BY agent_model)
    INTO models_list
    FROM phtnai_ai_agent_types WHERE is_deleted = FALSE;
    
    RAISE NOTICE '✅ Successfully created % fundamental AI agent types', agent_type_count;
    RAISE NOTICE '   Architecture Paradigms: %', paradigms_list;
    RAISE NOTICE '   Agent Models: %', models_list;
    RAISE NOTICE '   Coverage: Reactive, Goal-Directed, Hybrid, Learning, Multi-Agent, Cognitive';
    RAISE NOTICE '   Based on: AI research foundations and established architectures';
    RAISE NOTICE '   Ready for: Agent instance creation with type references';
END $$;

\echo 'Fundamental AI agent types (architecture paradigms) created successfully!';