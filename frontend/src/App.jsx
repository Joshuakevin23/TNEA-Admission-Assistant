import React, { useState, useEffect } from 'react';
import ChatWindow from './components/ChatWindow';
import VisualizationPanel from './components/VisualizationPanel';
import FileManager from './components/FileManager';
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

    loadConfig();
  }, []);

  const handleSendMessage = async (message) => {
    if (!message.trim()) return;

    setIsLoading(true);
    setLastQuestion(message);

    // Add user message to chat
    const newMessages = [...messages, { type: 'user', content: message }];
    setMessages(newMessages);

    // Initialize thinking state
    const messageId = Date.now();
    setThinkingState({ 
      messageId, 
      isVisible: true, 
      trace: null 
    });

    try {
      // Convert messages to history format expected by backend
      const history = newMessages.map(msg => [
        msg.type === 'user' ? msg.content : '',
        msg.type === 'bot' ? msg.content : ''
      ]).filter(([user, bot]) => user || bot);

      const response = await chatAPI.sendMessage(message, history);
      
      // Update thinking state with trace
      setThinkingState(prev => ({
        ...prev,
        trace: response.trace
      }));
      
      // Store trace for visualization
      setLastTrace(response.trace);
      
      // Add bot response after thinking completes
      setTimeout(() => {
        setMessages(prev => [...prev, { 
          type: 'bot', 
          content: response.reply,
          messageId 
        }]);
      }, 100); // Small delay to ensure thinking display processes the trace
      
    } catch (error) {
      console.error('Chat error:', error);
      setThinkingState(null);
      setMessages(prev => [...prev, { 
        type: 'bot', 
        content: 'Sorry, I encountered an error processing your message. Please try again.' 
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleThinkingComplete = () => {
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
      <ChatWindow
        messages={messages}
        onSendMessage={handleSendMessage}
        onFileUpload={handleFileUpload}
        isLoading={isLoading}
        thinkingState={thinkingState}
        onThinkingComplete={handleThinkingComplete}
      />
      <VisualizationPanel
        question={lastQuestion}
        trace={lastTrace}
        config={config}
      />
      <FileManager onTableDeleted={handleTableDeleted} />
    </div>
  );
}

export default App;
