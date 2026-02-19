import React, { useState, useEffect } from 'react';
import './ThinkingDisplay.css';

const ThinkingDisplay = ({ trace, isVisible, onComplete }) => {
  const [steps, setSteps] = useState([]);
  const [currentStep, setCurrentStep] = useState(-1);
  const [showingSimulation, setShowingSimulation] = useState(true);
  const [hasCompleted, setHasCompleted] = useState(false);

  useEffect(() => {
    if (!isVisible) {
      // Reset when hidden
      setSteps([]);
      setCurrentStep(-1);
      setShowingSimulation(true);
      setHasCompleted(false);
      return;
    }

    if (hasCompleted) return; // Don't re-run if already completed

    // Start with simulation steps
    const simulationSteps = getSimulationSteps();
    setSteps(simulationSteps);
    setCurrentStep(-1);
    setShowingSimulation(true);

    // Animate through simulation steps
    let simulationInterval;
    if (!trace || !trace.intermediate_steps) {
      // No trace data - just show simulation and complete
      simulationInterval = setInterval(() => {
        setCurrentStep(prev => {
          const next = prev + 1;
          if (next >= simulationSteps.length) {
            clearInterval(simulationInterval);
            setHasCompleted(true);
            // Complete after a short delay
            setTimeout(() => {
              if (onComplete) onComplete();
            }, 1000);
            return prev;
          }
          return next;
        });
      }, 800);
    } else {
      // We have trace data, animate simulation then switch to real trace
      simulationInterval = setInterval(() => {
        setCurrentStep(prev => {
          const next = prev + 1;
          if (next >= simulationSteps.length) {
            clearInterval(simulationInterval);
            // Switch to real trace after simulation
            setTimeout(() => {
              try {
                const traceSteps = formatTraceSteps(trace.intermediate_steps || []);
                setSteps(traceSteps);
                setCurrentStep(-1);
                setShowingSimulation(false);
                
                // Animate through trace steps
                const traceInterval = setInterval(() => {
                  setCurrentStep(prev => {
                    const next = prev + 1;
                    if (next >= traceSteps.length) {
                      clearInterval(traceInterval);
                      setHasCompleted(true);
                      // Complete after a short delay
                      setTimeout(() => {
                        if (onComplete) onComplete();
                      }, 1500);
                      return prev;
                    }
                    return next;
                  });
                }, 500);
              } catch (error) {
                console.error('Error processing trace:', error);
                setHasCompleted(true);
                // Complete immediately on error
                if (onComplete) onComplete();
              }
            }, 500);
            return prev;
          }
          return next;
        });
      }, 500);
    }

    return () => {
      if (simulationInterval) clearInterval(simulationInterval);
    };
  }, [trace, isVisible, onComplete, hasCompleted]);

  const getSimulationSteps = () => {
    return [
      {
        icon: '🔌',
        title: 'Connecting to TNEA database',
        description: 'Establishing secure connection to Tamil Nadu admission records...',
        isSimulation: true
      },
      {
        icon: '🗃️',
        title: 'Viewing SQL tables',
        description: 'Scanning colleges, courses, cutoffs, and seat allocation data...',
        isSimulation: true
      },
      {
        icon: '🔍',
        title: 'Analyzing OC category admissions',
        description: 'Filtering computer science branch for Open Competition category...',
        isSimulation: true
      },
      {
        icon: '📊',
        title: 'Calculating seat fill patterns',
        description: 'Determining which colleges filled OC seats first...',
        isSimulation: true
      },
      {
        icon: '🎯',
        title: 'Selecting top colleges',
        description: 'Ranking colleges by OC category completion speed...',
        isSimulation: true
      },
      {
        icon: '📋',
        title: 'Compiling final list',
        description: 'Organizing results with college codes and admission data...',
        isSimulation: true
      }
    ];
  };

  const formatTraceSteps = (intermediateSteps) => {
    const steps = [];
    
    if (!intermediateSteps || !Array.isArray(intermediateSteps)) {
      return [{
        icon: '✅',
        title: 'Query completed',
        description: 'Successfully processed your request',
        isSimulation: false
      }];
    }
    
    intermediateSteps.forEach((step, index) => {
      if (!step) return; // Skip null/undefined steps
      
      try {
        if (step.tool) {
          steps.push({
            icon: '🔧',
            title: `Using ${step.tool}`,
            description: step.tool_input ? `Input: ${JSON.stringify(step.tool_input)}` : 'Executing tool...',
            detail: step.tool_input,
            result: step.observation,
            rawTrace: step,
            isSimulation: false
          });
        }
        
        if (step.action && step.action.tool) {
          steps.push({
            icon: '⚡',
            title: `Executing ${step.action.tool}`,
            description: step.action.tool_input || 'Processing...',
            detail: step.action.tool_input,
            result: step.observation,
            rawTrace: step,
            isSimulation: false
          });
        }
      } catch (error) {
        console.error('Error processing trace step:', error, step);
        // Add a fallback step for this error
        steps.push({
          icon: '⚠️',
          title: 'Error processing step',
          description: 'Could not process this trace step',
          isSimulation: false
        });
      }
    });

    if (steps.length === 0) {
      steps.push({
        icon: '✅',
        title: 'Query completed',
        description: 'Successfully processed your request',
        isSimulation: false
      });
    }

    return steps;
  };

  if (!isVisible) return null;

  return (
    <div className="thinking-display">
      <div className="thinking-header">
        <div className="thinking-title">
          {showingSimulation ? '🤔 Processing your query...' : '🔍 Query execution trace'}
        </div>
      </div>
      
      <div className="thinking-steps">
        {steps.map((step, index) => (
          <div 
            key={index} 
            className={`thinking-step ${index <= currentStep ? 'visible' : 'hidden'}`}
          >
            <div className="step-icon">{step.icon}</div>
            <div className="step-content">
              <div className="step-title">{step.title}</div>
              <div className="step-description">{step.description}</div>
              
              {/* Show detailed trace only for real steps (not simulation) */}
              {!showingSimulation && step.detail && (
                <details className="trace-details">
                  <summary className="trace-summary">View SQL Query</summary>
                  <div className="step-detail">{step.detail}</div>
                </details>
              )}
              {!showingSimulation && step.result && (
                <details className="trace-details">
                  <summary className="trace-summary">View Results</summary>
                  <div className="step-result">{step.result}</div>
                </details>
              )}
              {!showingSimulation && step.rawTrace && (
                <details className="trace-details">
                  <summary className="trace-summary">View Raw Trace</summary>
                  <pre className="raw-trace">{JSON.stringify(step.rawTrace, null, 2)}</pre>
                </details>
              )}
            </div>
            {index <= currentStep && (
              <div className="step-indicator">
                {index === currentStep && showingSimulation ? (
                  <div className="loading-spinner"></div>
                ) : index === currentStep && !showingSimulation ? (
                  <div className="loading-spinner"></div>
                ) : (
                  <div className="check-mark">✓</div>
                )}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

export default ThinkingDisplay;