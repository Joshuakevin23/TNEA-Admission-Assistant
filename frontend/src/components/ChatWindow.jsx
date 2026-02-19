import React, { useState, useRef, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import ThinkingDisplay from './ThinkingDisplay';

const ChatWindow = ({ messages, onSendMessage, onFileUpload, isLoading, thinkingState, onThinkingComplete }) => {
  const [inputValue, setInputValue] = useState('');
  const messagesEndRef = useRef(null);
  const fileInputRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (inputValue.trim() && !isLoading) {
      onSendMessage(inputValue);
      setInputValue('');
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const handleFileChange = (e) => {
    const files = e.target.files;
    if (files && files.length > 0) {
      onFileUpload(files);
      // Reset file input
      e.target.value = '';
    }
  };

  return (
    <div className="chat-container">
      <div className="chat-header">
        <h1>CSV Chatbot</h1>
        <p>Ask questions about your data • Upload CSV/XLSX files • Get intelligent visualizations</p>
      </div>

      <div className="messages-container">
        {messages.length === 0 && (
          <div style={{ 
            textAlign: 'center', 
            padding: '2rem', 
            color: '#718096',
            fontSize: '0.9rem'
          }}>
            <p>👋 Welcome! I can help you analyze your data.</p>
            <p style={{ marginTop: '0.5rem' }}>
              Try asking: "What's on the table?" or upload your CSV/XLSX files.
            </p>
          </div>
        )}

        {messages.map((message, index) => {
          // Safety check for malformed messages
          if (!message || !message.type || !message.content) {
            console.warn('Skipping malformed message:', message);
            return null;
          }
          
          return (
            <div key={index}>
              <div className={`message ${message.type}`}>
                <div className="message-avatar">
                  {message.type === 'user' ? 'U' : '🤖'}
                </div>
                <div className="message-content">
                  {message.type === 'bot' ? (
                    <ReactMarkdown 
                      remarkPlugins={[remarkGfm]}
                      components={{
                        table: ({children}) => (
                          <table className="markdown-table">{children}</table>
                        ),
                        th: ({children}) => (
                          <th className="markdown-th">{children}</th>
                        ),
                        td: ({children}) => (
                          <td className="markdown-td">{children}</td>
                        )
                      }}
                    >
                      {message.content}
                    </ReactMarkdown>
                  ) : (
                    message.content
                  )}
                </div>
              </div>
            </div>
          );
        })}

        {/* Show thinking display after all messages if thinking is active */}
        {false && thinkingState && thinkingState.isVisible && (
          <>
            {console.log('Rendering ThinkingDisplay:', thinkingState)}
            <ThinkingDisplay
              trace={thinkingState.trace}
              isVisible={thinkingState.isVisible}
              onComplete={onThinkingComplete}
            />
          </>
        )}

        <div ref={messagesEndRef} />
      </div>

      <div className="input-container">
        <div className="upload-container">
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileChange}
            accept=".csv,.xlsx"
            multiple
            style={{ display: 'none' }}
          />
          <button
            className="upload-button"
            onClick={() => fileInputRef.current?.click()}
            disabled={isLoading}
          >
            📁 Upload CSV/XLSX
          </button>
        </div>

        <form onSubmit={handleSubmit} className="input-form">
          <textarea
            className="input-textarea"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask about your data..."
            disabled={isLoading}
            rows={1}
          />
          <button
            type="submit"
            className="send-button"
            disabled={isLoading || !inputValue.trim()}
          >
            Send
          </button>
        </form>
      </div>
    </div>
  );
};

export default ChatWindow;
