import React, { useState, useEffect } from 'react';
import ChatWindow from './components/ChatWindow';
import VisualizationPanel from './components/VisualizationPanel';
import FileManager from './components/FileManager';
import ErrorBoundary from './components/ErrorBoundary';
import { chatAPI } from './api/client';

function App() {
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [lastTrace, setLastTrace] = useState(null);
  const [lastQuestion, setLastQuestion] = useState('');
  const [config, setConfig] = useState(null);
  const [thinkingState, setThinkingState] = useState(null);

  useEffect(() => {
    // Load configuration on startup
    const loadConfig = async () => {
      try {
        const configData = await chatAPI.getConfig();
        setConfig(configData);
      } catch (error) {
        console.error('Failed to load config:', error);
      }
    };

    // Add global error handlers
    const handleUnhandledRejection = (event) => {
      console.error('Unhandled promise rejection:', event.reason);
      event.preventDefault();
    };

    const handleError = (event) => {
      console.error('Global error:', event.error);
      event.preventDefault();
    };

    window.addEventListener('unhandledrejection', handleUnhandledRejection);
    window.addEventListener('error', handleError);

    loadConfig();

    return () => {
      window.removeEventListener('unhandledrejection', handleUnhandledRejection);
      window.removeEventListener('error', handleError);
    };
  }, []);

  const handleSendMessage = async (message) => {
    if (!message.trim()) return;

    setIsLoading(true);
    setLastQuestion(message);

    // Add user message to chat
    const newMessages = [...messages, { type: 'user', content: message }];
    setMessages(newMessages);

    try {
      // Convert messages to history format expected by backend
      const history = newMessages.map(msg => [
        msg.type === 'user' ? msg.content : '',
        msg.type === 'bot' ? msg.content : ''
      ]).filter(([user, bot]) => user || bot);

      const response = await chatAPI.sendMessage(message, history);
      
      // Store trace for visualization
      setLastTrace(response.trace);
      
      // Add bot response immediately
      setMessages(prev => [...prev, { 
        type: 'bot', 
        content: response.reply
      }]);
      
    } catch (error) {
      console.error('Chat error:', error);
      setMessages(prev => [...prev, { 
        type: 'bot', 
        content: 'Sorry, I encountered an error processing your message. Please try again.' 
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleThinkingComplete = () => {
    console.log('Thinking completed, clearing thinking state');
    setThinkingState(null);
  };

  const handleFileUpload = async (files) => {
    if (!files || files.length === 0) return;

    setIsLoading(true);

    try {
      const response = await chatAPI.uploadFiles(Array.from(files));
      
      // Add system message about file upload
      setMessages(prev => [...prev, { 
        type: 'bot', 
        content: response.message 
      }]);
      
    } catch (error) {
      console.error('Upload error:', error);
      setMessages(prev => [...prev, { 
        type: 'bot', 
        content: 'Sorry, I encountered an error uploading your files. Please try again.' 
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleTableDeleted = (tableName) => {
    // Add system message about table deletion
    setMessages(prev => [...prev, { 
      type: 'bot', 
      content: `Table "${tableName}" has been deleted from the database.` 
    }]);
  };

  return (
    <div className="app">
      <ErrorBoundary>
        <ChatWindow
          messages={messages}
          onSendMessage={handleSendMessage}
          onFileUpload={handleFileUpload}
          isLoading={isLoading}
          thinkingState={thinkingState}
          onThinkingComplete={handleThinkingComplete}
        />
      </ErrorBoundary>
      <ErrorBoundary>
        <VisualizationPanel
          question={lastQuestion}
          trace={lastTrace}
          config={config}
        />
      </ErrorBoundary>
      <ErrorBoundary>
        <FileManager onTableDeleted={handleTableDeleted} />
      </ErrorBoundary>
    </div>
  );
}

export default App;
