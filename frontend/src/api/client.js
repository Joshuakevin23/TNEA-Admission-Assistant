import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const chatAPI = {
  // Send chat message
  sendMessage: async (message, history = []) => {
    const response = await api.post('/api/chat', {
      message,
      history,
    });
    return response.data;
  },

  // Upload files
  uploadFiles: async (files) => {
    const formData = new FormData();
    files.forEach((file) => {
      formData.append('files', file);
    });

    const response = await api.post('/api/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // Get visualization
  getVisualization: async (question, trace) => {
    const response = await api.post('/api/visualize', {
      question,
      trace,
    });
    return response.data;
  },

  // Get configuration
  getConfig: async () => {
    const response = await api.get('/api/config');
    return response.data;
  },

  // Health check
  healthCheck: async () => {
    const response = await api.get('/health');
    return response.data;
  },

  // List tables
  listTables: async () => {
    const response = await api.get('/api/tables');
    return response.data;
  },

  // Delete table
  deleteTable: async (tableName) => {
    const response = await api.delete(`/api/tables/${tableName}`);
    return response.data;
  },
};

export default api;
