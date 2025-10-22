import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { Plus, Building2, Briefcase, Zap, Trash2 } from 'lucide-react';
import useStore from '../store/useStore';
import { apiService } from '../services/api';
import Modal from './Modal';
import QuickOnboard from './QuickOnboard';

function ProjectList() {
  const { projects, setProjects, selectProject, selectedProject } = useStore();
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [showQuickOnboard, setShowQuickOnboard] = useState(false);
  const [creating, setCreating] = useState(false);
  const [newProject, setNewProject] = useState({ name: '', industry: '', content_goals: '' });

  useEffect(() => {
    loadProjects();
  }, []);

  const loadProjects = async () => {
    try {
      const data = await apiService.getProjects();
      setProjects(data);
    } catch (error) {
      toast.error('Failed to load projects');
      console.error('Failed to load projects:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateProject = async (e) => {
    e.preventDefault();
    setCreating(true);
    try {
      const created = await apiService.createProject(newProject);
      setProjects([...projects, created]);
      setNewProject({ name: '', industry: '', content_goals: '' });
      setShowModal(false);
      toast.success('Project created successfully!');
    } catch (error) {
      toast.error('Failed to create project');
      console.error('Failed to create project:', error);
    } finally {
      setCreating(false);
    }
  };

  const handleQuickOnboardSuccess = (result) => {
    // Add the new project to the list and select it
    setProjects([...projects, result.project]);
    selectProject(result.project);

    // Show info about executives
    if (result.executives.length > 0) {
      toast.success(`Added ${result.executives.length} executives. You can now add sample posts to train their voice!`);
    }
  };

  const handleDeleteProject = async (project, e) => {
    e.stopPropagation(); // Prevent selecting the project when clicking delete

    // Confirm deletion
    if (!window.confirm(`Are you sure you want to delete "${project.name}"? This will also delete all associated executives and posts. This action cannot be undone.`)) {
      return;
    }

    try {
      await apiService.deleteProject(project.id);

      // Remove from local state
      const updatedProjects = projects.filter(p => p.id !== project.id);
      setProjects(updatedProjects);

      // If this was the selected project, clear selection
      if (selectedProject?.id === project.id) {
        selectProject(null);
      }

      toast.success(`Project "${project.name}" deleted successfully`);
    } catch (error) {
      toast.error('Failed to delete project');
      console.error('Failed to delete project:', error);
    }
  };

  if (loading) {
    return (
      <div className="p-6 flex items-center justify-center">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-purple-600"></div>
      </div>
    );
  }

  return (
    <div className="p-6">
      <div className="mb-6 space-y-4">
        <div className="flex justify-between items-center">
          <h2 className="text-xl font-bold text-gray-900">Projects</h2>
        </div>

        {/* Primary CTA - Quick Onboard */}
        <button
          onClick={() => setShowQuickOnboard(true)}
          className="w-full flex items-center justify-center gap-3 px-6 py-4 bg-gradient-to-r from-purple-600 to-indigo-600 text-white rounded-xl hover:from-purple-700 hover:to-indigo-700 transition-all transform hover:scale-[1.02] shadow-lg font-semibold text-base group"
        >
          <Zap size={22} className="group-hover:rotate-12 transition-transform" />
          Quick Onboard Company
        </button>

        {/* Secondary option */}
        <button
          onClick={() => setShowModal(true)}
          className="w-full flex items-center justify-center gap-2 px-4 py-2.5 bg-white text-gray-600 border border-gray-300 rounded-lg hover:bg-gray-50 hover:border-gray-400 transition-all text-sm"
        >
          <Plus size={16} />
          Create Manually
        </button>
      </div>

      <div className="space-y-3">
        {projects.map((project) => (
          <div
            key={project.id}
            onClick={() => selectProject(project)}
            className={`group relative p-4 rounded-xl cursor-pointer transition-all ${
              selectedProject?.id === project.id
                ? 'bg-gradient-to-r from-purple-50 to-indigo-50 border-2 border-purple-300 shadow-md'
                : 'bg-white/60 backdrop-blur-sm border-2 border-gray-200 hover:border-purple-200 hover:shadow-md'
            }`}
          >
            <div className="flex items-start gap-3">
              <div className={`p-2 rounded-lg ${
                selectedProject?.id === project.id
                  ? 'bg-purple-100'
                  : 'bg-gray-100 group-hover:bg-purple-50'
              }`}>
                <Building2 className={`${
                  selectedProject?.id === project.id
                    ? 'text-purple-600'
                    : 'text-gray-600 group-hover:text-purple-600'
                }`} size={20} />
              </div>
              <div className="flex-1 min-w-0">
                <h3 className="font-semibold text-gray-900">{project.name}</h3>
                {project.industry && (
                  <p className="text-sm text-gray-600 mt-1 flex items-center gap-1">
                    <Briefcase size={14} />
                    {project.industry}
                  </p>
                )}
                {project.content_goals && (
                  <p className="text-xs text-gray-500 mt-1 line-clamp-2">{project.content_goals}</p>
                )}
              </div>
              {/* Delete Button - appears on hover */}
              <button
                onClick={(e) => handleDeleteProject(project, e)}
                className="absolute top-2 right-2 p-1.5 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-all opacity-0 group-hover:opacity-100"
                title="Delete project"
              >
                <Trash2 size={16} />
              </button>
            </div>
          </div>
        ))}
      </div>

      {projects.length === 0 && (
        <div className="text-center py-12">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-r from-purple-100 to-indigo-100 rounded-full mb-4">
            <Zap className="text-purple-600" size={32} />
          </div>
          <p className="text-gray-900 font-semibold mb-2">No projects yet</p>
          <p className="text-sm text-gray-500 mb-4">Get started in seconds with Quick Onboard</p>
          <button
            onClick={() => setShowQuickOnboard(true)}
            className="inline-flex items-center gap-2 px-6 py-3 bg-gradient-to-r from-purple-600 to-indigo-600 text-white rounded-lg hover:from-purple-700 hover:to-indigo-700 transition-all transform hover:scale-105 shadow-md font-medium"
          >
            <Zap size={18} />
            Quick Onboard Company
          </button>
        </div>
      )}

      <QuickOnboard
        isOpen={showQuickOnboard}
        onClose={() => setShowQuickOnboard(false)}
        onSuccess={handleQuickOnboardSuccess}
      />

      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title="Manual Project Creation">
        <form onSubmit={handleCreateProject} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Project Name *
            </label>
            <input
              type="text"
              placeholder="e.g., Tech Innovations Inc."
              value={newProject.name}
              onChange={(e) => setNewProject({ ...newProject, name: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Industry
            </label>
            <input
              type="text"
              placeholder="e.g., Technology, Healthcare, Finance"
              value={newProject.industry}
              onChange={(e) => setNewProject({ ...newProject, industry: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Content Goals
            </label>
            <textarea
              placeholder="What are your content goals for this project?"
              value={newProject.content_goals}
              onChange={(e) => setNewProject({ ...newProject, content_goals: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500"
              rows="3"
            />
          </div>

          <div className="flex gap-3 pt-4">
            <button
              type="submit"
              disabled={creating}
              className="flex-1 bg-gradient-to-r from-purple-600 to-indigo-600 text-white py-2 px-4 rounded-lg hover:from-purple-700 hover:to-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
            >
              {creating ? 'Creating...' : 'Create Project'}
            </button>
            <button
              type="button"
              onClick={() => setShowModal(false)}
              className="px-4 py-2 text-gray-700 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
            >
              Cancel
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
}

export default ProjectList;
