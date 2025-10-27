/**
 * AI Conversation Component for PHTN Agent Management Platform
 * Frontend Intelligence Pattern - Industry Standard Implementation
 * 
 * Features:
 * ✅ Multi-turn conversation with AI
 * ✅ Agent specification builder
 * ✅ Real-time agent creation streaming
 * ✅ Professional chat interface
 * ✅ Complete conversation management
 */

import React, { useState, useEffect, useRef } from 'react';

const AIConversationComponent = ({ userId, onAgentCreated }) => {
  const [conversation, setConversation] = useState([]);
  const [userInput, setUserInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [conversationComplete, setConversationComplete] = useState(false);
  const [agentSpec, setAgentSpec] = useState(null);
  const [agentCreationProgress, setAgentCreationProgress] = useState(null);
  const [eventSource, setEventSource] = useState(null);
  const messagesEndRef = useRef(null);

  // Auto-scroll to bottom of conversation
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [conversation]);

  // Initialize conversation
  useEffect(() => {
    setConversation([{
      role: 'assistant',
      content: 'Hello! I\'m your AI assistant for the Agent Management Platform. I\'ll help you create the perfect agent for your needs. What type of agent would you like to create today?',
      timestamp: new Date().toISOString(),
      suggestions: [
        'QE Automation Engineer',
        'Code Conversion Specialist', 
        'Data Analysis Expert',
        'DevOps Engineer',
        'Content Creation Specialist'
      ]
    }]);
  }, []);

  const sendMessage = async (message) => {
    if (!message.trim()) return;

    setIsLoading(true);
    
    // Add user message to conversation
    const userMessage = {
      role: 'user',
      content: message,
      timestamp: new Date().toISOString()
    };
    
    const updatedConversation = [...conversation, userMessage];
    setConversation(updatedConversation);
    setUserInput('');

    try {
      // Send conversation to AI endpoint
      const response = await fetch('/api/v1/ai/conversation', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          messages: updatedConversation,
          context: 'agent_creation',
          user_id: userId,
          session_id: `session_${Date.now()}`
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const aiResponse = await response.json();

      // Add AI response to conversation
      const assistantMessage = {
        role: 'assistant',
        content: aiResponse.message,
        timestamp: new Date().toISOString(),
        confidence: aiResponse.analysis_confidence,
        next_questions: aiResponse.next_questions
      };

      setConversation(prev => [...prev, assistantMessage]);

      // Check if conversation is complete
      if (aiResponse.conversation_complete && aiResponse.agent_specification) {
        setConversationComplete(true);
        setAgentSpec(aiResponse.agent_specification);
        
        // Show agent specification summary
        const specSummary = {
          role: 'assistant',
          content: `Perfect! I have all the information needed. Here's your agent specification:

**Agent Type:** ${aiResponse.agent_specification.role_title}
**Skills:** ${aiResponse.agent_specification.skills.join(', ')}
**Experience Level:** ${aiResponse.agent_specification.experience_level}
**Specializations:** ${aiResponse.agent_specification.specializations.join(', ')}

Would you like me to create this agent now?`,
          timestamp: new Date().toISOString(),
          isSpecSummary: true,
          agentSpec: aiResponse.agent_specification
        };
        
        setConversation(prev => [...prev, specSummary]);
      }

    } catch (error) {
      console.error('Conversation error:', error);
      
      const errorMessage = {
        role: 'assistant',
        content: 'I apologize, but I encountered an issue. Could you please try rephrasing your request?',
        timestamp: new Date().toISOString(),
        isError: true
      };
      
      setConversation(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const startAgentCreation = async () => {
    if (!agentSpec) return;

    try {
      // Start SSE stream for agent creation
      const agentSpecParam = encodeURIComponent(JSON.stringify(agentSpec));
      const sseUrl = `/api/v1/sse/agent-creation-stream?agent_spec=${agentSpecParam}&user_id=${userId}&priority=5`;
      
      const eventSource = new EventSource(sseUrl);
      setEventSource(eventSource);

      eventSource.addEventListener('connected', (event) => {
        const data = JSON.parse(event.data);
        setAgentCreationProgress({
          status: 'connected',
          message: 'Connected to Agent Management Platform',
          timestamp: data.timestamp
        });
      });

      eventSource.addEventListener('orchestrator_response', (event) => {
        const data = JSON.parse(event.data);
        setAgentCreationProgress({
          status: 'alm_accepted',
          message: `ALM Orchestrator accepted: ${data.task_id}`,
          taskId: data.task_id,
          almResponse: data.alm_response
        });
      });

      eventSource.addEventListener('agent_update', (event) => {
        const data = JSON.parse(event.data);
        setAgentCreationProgress({
          status: 'creating',
          stage: data.stage,
          progress: data.progress,
          message: data.message,
          taskId: data.task_id
        });
      });

      eventSource.addEventListener('complete', (event) => {
        const data = JSON.parse(event.data);
        setAgentCreationProgress({
          status: 'completed',
          message: 'Agent creation completed successfully!',
          duration: data.duration_seconds,
          taskId: data.task_id
        });
        
        eventSource.close();
        setEventSource(null);
        
        // Notify parent component
        if (onAgentCreated) {
          onAgentCreated({
            agentSpec,
            taskId: data.task_id,
            duration: data.duration_seconds
          });
        }
      });

      eventSource.addEventListener('error', (event) => {
        const data = JSON.parse(event.data);
        setAgentCreationProgress({
          status: 'error',
          message: `Error: ${data.error}`,
          error: data.error
        });
        eventSource.close();
        setEventSource(null);
      });

    } catch (error) {
      console.error('Agent creation error:', error);
      setAgentCreationProgress({
        status: 'error',
        message: 'Failed to start agent creation',
        error: error.message
      });
    }
  };

  const handleSuggestionClick = (suggestion) => {
    setUserInput(suggestion);
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage(userInput);
    }
  };

  return (
    <div className="ai-conversation-container" style={{ maxWidth: '800px', margin: '0 auto', padding: '20px' }}>
      <div className="conversation-header">
        <h2>🤖 AI Agent Specification Assistant</h2>
        <p>Let's create the perfect agent for your needs through conversation</p>
      </div>

      {/* Conversation Messages */}
      <div className="conversation-messages" style={{ 
        height: '400px', 
        overflowY: 'auto', 
        border: '1px solid #ddd', 
        padding: '15px',
        marginBottom: '20px',
        backgroundColor: '#f9f9f9'
      }}>
        {conversation.map((message, index) => (
          <div key={index} className={`message ${message.role}`} style={{
            marginBottom: '15px',
            padding: '10px',
            borderRadius: '8px',
            backgroundColor: message.role === 'user' ? '#007bff' : '#ffffff',
            color: message.role === 'user' ? 'white' : 'black',
            marginLeft: message.role === 'user' ? '20%' : '0',
            marginRight: message.role === 'assistant' ? '20%' : '0',
            boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
          }}>
            <div className="message-content">
              {message.content}
            </div>
            
            {/* Show suggestions for assistant messages */}
            {message.role === 'assistant' && message.suggestions && (
              <div className="suggestions" style={{ marginTop: '10px' }}>
                {message.suggestions.map((suggestion, idx) => (
                  <button
                    key={idx}
                    onClick={() => handleSuggestionClick(suggestion)}
                    style={{
                      margin: '2px',
                      padding: '5px 10px',
                      border: '1px solid #007bff',
                      borderRadius: '15px',
                      backgroundColor: 'transparent',
                      color: '#007bff',
                      cursor: 'pointer',
                      fontSize: '12px'
                    }}
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
            )}

            {/* Show agent specification summary */}
            {message.isSpecSummary && (
              <div className="agent-spec-actions" style={{ marginTop: '15px' }}>
                <button
                  onClick={startAgentCreation}
                  style={{
                    padding: '10px 20px',
                    backgroundColor: '#28a745',
                    color: 'white',
                    border: 'none',
                    borderRadius: '5px',
                    cursor: 'pointer',
                    fontSize: '14px'
                  }}
                >
                  🚀 Create This Agent
                </button>
              </div>
            )}
            
            <div className="message-time" style={{ 
              fontSize: '10px', 
              opacity: 0.7, 
              marginTop: '5px' 
            }}>
              {new Date(message.timestamp).toLocaleTimeString()}
              {message.confidence && ` • Confidence: ${(message.confidence * 100).toFixed(0)}%`}
            </div>
          </div>
        ))}
        
        {isLoading && (
          <div className="loading-message" style={{
            padding: '10px',
            fontStyle: 'italic',
            color: '#666'
          }}>
            🤔 AI is thinking...
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {/* User Input */}
      {!conversationComplete && (
        <div className="user-input-section">
          <div style={{ display: 'flex', gap: '10px' }}>
            <textarea
              value={userInput}
              onChange={(e) => setUserInput(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Type your response here..."
              disabled={isLoading}
              style={{
                flex: 1,
                padding: '10px',
                border: '1px solid #ddd',
                borderRadius: '5px',
                resize: 'vertical',
                minHeight: '50px'
              }}
            />
            <button
              onClick={() => sendMessage(userInput)}
              disabled={isLoading || !userInput.trim()}
              style={{
                padding: '10px 20px',
                backgroundColor: '#007bff',
                color: 'white',
                border: 'none',
                borderRadius: '5px',
                cursor: 'pointer'
              }}
            >
              Send
            </button>
          </div>
        </div>
      )}

      {/* Agent Creation Progress */}
      {agentCreationProgress && (
        <div className="agent-creation-progress" style={{
          marginTop: '20px',
          padding: '15px',
          border: '1px solid #ddd',
          borderRadius: '5px',
          backgroundColor: '#f8f9fa'
        }}>
          <h3>🤖 Agent Creation Progress</h3>
          
          <div className="progress-info">
            <p><strong>Status:</strong> {agentCreationProgress.status}</p>
            <p><strong>Message:</strong> {agentCreationProgress.message}</p>
            
            {agentCreationProgress.progress && (
              <div className="progress-bar" style={{ marginTop: '10px' }}>
                <div style={{
                  width: '100%',
                  backgroundColor: '#e0e0e0',
                  borderRadius: '10px',
                  overflow: 'hidden'
                }}>
                  <div style={{
                    width: `${agentCreationProgress.progress}%`,
                    backgroundColor: '#28a745',
                    height: '20px',
                    transition: 'width 0.3s ease',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: 'white',
                    fontSize: '12px'
                  }}>
                    {agentCreationProgress.progress}%
                  </div>
                </div>
              </div>
            )}
            
            {agentCreationProgress.taskId && (
              <p style={{ marginTop: '10px', fontSize: '12px', color: '#666' }}>
                <strong>Task ID:</strong> {agentCreationProgress.taskId}
              </p>
            )}
          </div>
        </div>
      )}

      {/* Agent Specification Display */}
      {agentSpec && (
        <div className="agent-specification" style={{
          marginTop: '20px',
          padding: '15px',
          border: '1px solid #28a745',
          borderRadius: '5px',
          backgroundColor: '#d4edda'
        }}>
          <h3>📋 Agent Specification</h3>
          <div className="spec-details">
            <p><strong>Role:</strong> {agentSpec.role_title}</p>
            <p><strong>Experience:</strong> {agentSpec.experience_level}</p>
            <p><strong>Skills:</strong> {agentSpec.skills.join(', ')}</p>
            <p><strong>Specializations:</strong> {agentSpec.specializations.join(', ')}</p>
            <p><strong>Complexity:</strong> {agentSpec.estimated_complexity}</p>
            <p><strong>Recommended Agents:</strong> {agentSpec.recommended_agent_count}</p>
            
            {agentSpec.specific_requirements && Object.keys(agentSpec.specific_requirements).length > 0 && (
              <div style={{ marginTop: '10px' }}>
                <strong>Specific Requirements:</strong>
                <ul style={{ marginTop: '5px' }}>
                  {Object.entries(agentSpec.specific_requirements).map(([key, value]) => (
                    <li key={key}><strong>{key}:</strong> {value}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

// Example usage in your main React app
const ExampleUsage = () => {
  const [createdAgents, setCreatedAgents] = useState([]);

  const handleAgentCreated = (agentInfo) => {
    console.log('Agent created:', agentInfo);
    setCreatedAgents(prev => [...prev, agentInfo]);
    
    // You can add notifications, redirect to agent dashboard, etc.
    alert(`Agent "${agentInfo.agentSpec.role_title}" created successfully!`);
  };

  return (
    <div className="agent-management-platform">
      <h1>🏗️ PHTN Agent Management Platform</h1>
      
      <div className="main-content">
        <AIConversationComponent 
          userId="user123"
          onAgentCreated={handleAgentCreated}
        />
      </div>

      {/* Display created agents */}
      {createdAgents.length > 0 && (
        <div className="created-agents" style={{ marginTop: '30px' }}>
          <h2>🤖 Created Agents</h2>
          {createdAgents.map((agent, index) => (
            <div key={index} style={{
              padding: '10px',
              border: '1px solid #ddd',
              borderRadius: '5px',
              marginBottom: '10px'
            }}>
              <h3>{agent.agentSpec.role_title}</h3>
              <p>Task ID: {agent.taskId}</p>
              <p>Created in: {agent.duration}s</p>
              <p>Skills: {agent.agentSpec.skills.join(', ')}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default AIConversationComponent;
export { ExampleUsage };
