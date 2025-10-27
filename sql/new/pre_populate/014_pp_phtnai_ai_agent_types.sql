-- =============================================================================
-- Pre-populate: AI Agent Types
-- Sample AI agent type definitions based on architecture paradigms
-- File: 014_pp_phtnai_ai_agent_types.sql
-- Version: 1.0 (Idempotent)
-- =============================================================================

-- Note: Using ON CONFLICT to make this idempotent
-- If agent types already exist, skip insertion

INSERT INTO phtnai_ai_agent_types (
    agent_type_id,
    name,
    display_name,
    description,
    architecture_paradigm,
    agent_model,
    reasoning_type,
    status
) VALUES
    -- Reactive Agent Type
    (
        'REACTIVE-SIMPLE-REFLEX', 
        'Reactive Simple Reflex Agent', 
        'Simple Reflex Agent', 
        'Basic reactive agent that responds directly to current percepts without maintaining state', 
        'REACTIVE', 
        'SIMPLE_REFLEX', 
        'RULE_BASED', 
        'ACTIVE'
    ),
    
    -- Deliberative Model-Based Agent Type
    (
        'DELIBERATIVE-MODEL-BASED', 
        'Deliberative Model-Based Agent', 
        'Model-Based Reflex Agent',
        'Agent that maintains an internal state model of the world for better decision making',
        'DELIBERATIVE', 
        'MODEL_BASED', 
        'LOGIC_BASED', 
        'ACTIVE'
    ),
    
    -- Goal-Based Agent Type
    (
        'GOAL-BASED-AGENT', 
        'Goal-Based Rational Agent', 
        'Goal-Based Agent',
        'Agent that acts to achieve specific predefined goals using planning',
        'DELIBERATIVE', 
        'GOAL_BASED', 
        'LOGIC_BASED', 
        'ACTIVE'
    ),
    
    -- Utility-Based Agent Type
    (
        'UTILITY-BASED-AGENT', 
        'Utility-Based Rational Agent', 
        'Utility-Based Agent',
        'Agent that maximizes expected utility by evaluating multiple outcomes',
        'DELIBERATIVE', 
        'UTILITY_BASED', 
        'PROBABILISTIC', 
        'ACTIVE'
    ),
    
    -- Learning Agent Type
    (
        'LEARNING-AGENT', 
        'Learning Agent', 
        'Adaptive Learning Agent',
        'Agent that learns from experience and improves performance over time',
        'LEARNING', 
        'LEARNING', 
        'NEURAL', 
        'ACTIVE'
    )
ON CONFLICT (agent_type_id) DO NOTHING;

-- Verification
DO $$
DECLARE
    agent_type_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO agent_type_count 
    FROM phtnai_ai_agent_types 
    WHERE is_deleted = FALSE;
    
    IF agent_type_count > 0 THEN
        RAISE NOTICE '  ✓ AI Agent Types created: % types', agent_type_count;
    ELSE
        RAISE EXCEPTION 'Failed to create AI agent types';
    END IF;
END $$;
