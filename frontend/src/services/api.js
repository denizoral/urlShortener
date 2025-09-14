import axios from 'axios';

const API_BASE = 'http://localhost:5000';

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const urlService = {
  // Shorten a URL
  shortenUrl: async (url) => {
    try {
      const response = await api.post('/shorten', { url });
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Failed to shorten URL');
    }
  },

  // Get URL statistics
  getStats: async (shortCode) => {
    try {
      const response = await api.get(`/stats/${shortCode}`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Failed to get statistics');
    }
  },

  // Get redirect URL (for preview purposes)
  getRedirectUrl: async (shortCode) => {
    try {
      const response = await api.get(`/redirect/${shortCode}`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'URL not found');
    }
  },

  // Health check
  healthCheck: async () => {
    try {
      const response = await api.get('/health');
      return response.data;
    } catch (error) {
      throw new Error('Backend is not responding');
    }
  },
};

export default api;