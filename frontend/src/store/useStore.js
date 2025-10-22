import { create } from 'zustand';

const useStore = create((set) => ({
  // Projects
  projects: [],
  selectedProject: null,

  setProjects: (projects) => set({ projects }),
  selectProject: (project) => set({ selectedProject: project, selectedExecutive: null }),
  updateProject: (updatedProject) => set((state) => ({
    projects: state.projects.map(p => p.id === updatedProject.id ? updatedProject : p),
    selectedProject: state.selectedProject?.id === updatedProject.id ? updatedProject : state.selectedProject,
  })),

  // Executives
  executives: [],
  selectedExecutive: null,

  setExecutives: (executives) => set({ executives }),
  selectExecutive: (executive) => set({ selectedExecutive: executive }),

  // Generated content
  generatedContent: null,
  isGenerating: false,
  contentForm: {
    topic: '',
    platform: 'linkedin',
    style_preset: 'thought_leadership',
  },

  setGeneratedContent: (content) => set({ generatedContent: content }),
  setIsGenerating: (status) => set({ isGenerating: status }),
  setContentForm: (form) => set({ contentForm: form }),
}));

export default useStore;
