import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// API methods
export const apiService = {
  // Health check
  checkHealth: async () => {
    const response = await api.get('/health');
    return response.data;
  },

  // Projects
  getProjects: async () => {
    const response = await api.get('/api/projects');
    return response.data;
  },

  createProject: async (data) => {
    const response = await api.post('/api/projects', data);
    return response.data;
  },

  updateProjectTags: async (projectId, tags) => {
    const response = await api.put(`/api/projects/${projectId}/tags`, { tags });
    return response.data;
  },

  deleteProject: async (projectId) => {
    await api.delete(`/api/projects/${projectId}`);
    // No return needed - 204 NO_CONTENT means success with no body
  },

  // Onboarding
  onboardCompany: async (companyUrl) => {
    const response = await api.post('/api/onboard', { company_url: companyUrl });
    return response.data;
  },

  // Executives
  getExecutive: async (id) => {
    const response = await api.get(`/api/executives/${id}`);
    return response.data;
  },

  getExecutivesByProject: async (projectId) => {
    const response = await api.get(`/api/executives/project/${projectId}`);
    return response.data;
  },

  createExecutive: async (data) => {
    const response = await api.post('/api/executives', data);
    return response.data;
  },

  // Scraping
  getScrapingStatus: async (executiveId) => {
    const response = await api.get(`/api/executives/${executiveId}/scraping-status`);
    return response.data;
  },

  triggerScraping: async (executiveId, platform = 'linkedin') => {
    const response = await api.post(`/api/executives/${executiveId}/scrape`, { platform });
    return response.data;
  },

  // Posts
  getPosts: async (executiveId, platform = null) => {
    const params = platform ? { platform } : {};
    const response = await api.get(`/api/posts/executive/${executiveId}`, { params });
    return response.data;
  },

  getPostCalendar: async (executiveId, daysAhead = 7, platform = null) => {
    const params = { days_ahead: daysAhead };
    if (platform) params.platform = platform;
    const response = await api.get(`/api/posts/executive/${executiveId}/calendar`, { params });
    return response.data;
  },

  // Sample Posts (Voice Training)
  getSamplePosts: async (executiveId) => {
    const response = await api.get(`/api/sample-posts/executive/${executiveId}`);
    return response.data;
  },

  createSamplePost: async (data) => {
    const response = await api.post('/api/sample-posts', data);
    return response.data;
  },

  deleteSamplePost: async (postId) => {
    const response = await api.delete(`/api/sample-posts/${postId}`);
    return response.data;
  },

  // Content generation (Phase 2)
  generateContent: async (data) => {
    const response = await api.post('/api/generate', data);
    return response.data;
  },

  // Publish post
  publishPost: async (data) => {
    const response = await api.post('/api/posts', data);
    return response.data;
  },

  // Refresh posts for executive (check news & generate)
  refreshPostsForExecutive: async (executiveId, clearExisting = false) => {
    const response = await api.post(
      `/api/posts/executive/${executiveId}/refresh-posts`,
      { clear_existing: clearExisting }
    );
    return response.data;
  },

  // TEST: Generate just 1 post quickly
  testGenerateSinglePost: async (executiveId, platform = 'linkedin') => {
    const response = await api.post(
      `/api/posts/executive/${executiveId}/test-generate?platform=${platform}`
    );
    return response.data;
  },

  // Delete a generated post
  deleteGeneratedPost: async (postId) => {
    await api.delete(`/api/posts/${postId}`);
    // 204 NO CONTENT means success with no body
  },
};

export default api;
