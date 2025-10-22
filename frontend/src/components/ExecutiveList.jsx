import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { Plus, User, Linkedin, Twitter, RefreshCw } from 'lucide-react';
import useStore from '../store/useStore';
import { apiService } from '../services/api';
import Modal from './Modal';
import ScrapingStatus from './ScrapingStatus';

function ExecutiveList() {
  const { selectedProject, executives, setExecutives, selectExecutive, selectedExecutive } = useStore();
  const [showModal, setShowModal] = useState(false);
  const [loading, setLoading] = useState(false);
  const [creating, setCreating] = useState(false);
  const [refreshingId, setRefreshingId] = useState(null);
  const [newExecutive, setNewExecutive] = useState({
    name: '',
    title: '',
    linkedin_url: '',
    twitter_url: '',
    bio: ''
  });

  useEffect(() => {
    if (selectedProject) {
      loadExecutives();
    }
  }, [selectedProject]);

  const loadExecutives = async () => {
    if (!selectedProject) return;

    setLoading(true);
    try {
      const data = await apiService.getExecutivesByProject(selectedProject.id);
      setExecutives(data);
    } catch (error) {
      toast.error('Failed to load executives');
      console.error('Failed to load executives:', error);
      setExecutives([]);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateExecutive = async (e) => {
    e.preventDefault();
    setCreating(true);
    try {
      const created = await apiService.createExecutive({
        ...newExecutive,
        project_id: selectedProject.id,
      });
      setExecutives([...executives, created]);
      setNewExecutive({ name: '', title: '', linkedin_url: '', twitter_url: '', bio: '' });
      setShowModal(false);
      toast.success('Executive profile created!');
    } catch (error) {
      toast.error('Failed to create executive');
      console.error('Failed to create executive:', error);
    } finally {
      setCreating(false);
    }
  };

  const handleRefreshPosts = async (executive, e) => {
    e.stopPropagation(); // Prevent selecting executive

    setRefreshingId(executive.id);
    try {
      const result = await apiService.refreshPostsForExecutive(executive.id, false);

      toast.success(
        `${executive.name}: Generated ${result.total_generated} posts!`,
        { duration: 3000 }
      );
    } catch (error) {
      toast.error('Failed to refresh posts');
      console.error('Failed to refresh posts:', error);
    } finally {
      setRefreshingId(null);
    }
  };

  if (!selectedProject) {
    return (
      <div className="p-6 text-center">
        <div className="inline-flex items-center justify-center w-16 h-16 bg-gray-100 rounded-full mb-4">
          <User className="text-gray-400" size={32} />
        </div>
        <p className="text-gray-500">Select a project first</p>
        <p className="text-sm text-gray-400 mt-1">to manage executives</p>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="p-6 flex items-center justify-center">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600"></div>
      </div>
    );
  }

  return (
    <div className="p-6">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-xl font-bold text-gray-900">Executives</h2>
        <button
          onClick={() => setShowModal(true)}
          className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-indigo-600 to-blue-600 text-white rounded-lg hover:from-indigo-700 hover:to-blue-700 transition-all transform hover:scale-105 shadow-md"
        >
          <Plus size={18} />
          New
        </button>
      </div>

      <div className="space-y-3">
        {executives.map((executive) => (
          <div
            key={executive.id}
            onClick={() => selectExecutive(executive)}
            className={`group relative p-4 rounded-xl cursor-pointer transition-all ${
              selectedExecutive?.id === executive.id
                ? 'bg-gradient-to-r from-indigo-50 to-blue-50 border-2 border-indigo-300 shadow-md'
                : 'bg-white/60 backdrop-blur-sm border-2 border-gray-200 hover:border-indigo-200 hover:shadow-md'
            }`}
          >
            <div className="flex items-start gap-3">
              <div className={`p-2 rounded-lg ${
                selectedExecutive?.id === executive.id
                  ? 'bg-indigo-100'
                  : 'bg-gray-100 group-hover:bg-indigo-50'
              }`}>
                <User className={`${
                  selectedExecutive?.id === executive.id
                    ? 'text-indigo-600'
                    : 'text-gray-600 group-hover:text-indigo-600'
                }`} size={20} />
              </div>
              <div className="flex-1 min-w-0">
                <h3 className="font-semibold text-gray-900">{executive.name}</h3>
                {executive.title && (
                  <p className="text-sm text-gray-600 mt-1">{executive.title}</p>
                )}
                <div className="mt-2">
                  <ScrapingStatus executiveId={executive.id} />
                </div>
                <div className="flex items-center justify-between gap-3 mt-2">
                  <div className="flex items-center gap-3">
                    {executive.linkedin_url && (
                      <a
                        href={executive.linkedin_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        onClick={(e) => e.stopPropagation()}
                        className="inline-flex items-center gap-1 text-xs text-blue-600 hover:text-blue-700"
                      >
                        <Linkedin size={12} />
                        LinkedIn
                      </a>
                    )}
                    {executive.twitter_url && (
                      <a
                        href={executive.twitter_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        onClick={(e) => e.stopPropagation()}
                        className="inline-flex items-center gap-1 text-xs text-black hover:text-gray-700"
                      >
                        <Twitter size={12} />
                        Twitter
                      </a>
                    )}
                  </div>
                  <button
                    onClick={(e) => handleRefreshPosts(executive, e)}
                    disabled={refreshingId === executive.id}
                    className="inline-flex items-center gap-1 px-2 py-1 text-xs bg-purple-100 text-purple-700 rounded hover:bg-purple-200 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                    title="Check news & generate posts"
                  >
                    <RefreshCw size={12} className={refreshingId === executive.id ? 'animate-spin' : ''} />
                    {refreshingId === executive.id ? 'Generating...' : 'Refresh'}
                  </button>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>

      {executives.length === 0 && (
        <div className="text-center py-12">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-gray-100 rounded-full mb-4">
            <User className="text-gray-400" size={32} />
          </div>
          <p className="text-gray-500 mb-2">No executives yet</p>
          <p className="text-sm text-gray-400">Create your first executive profile</p>
        </div>
      )}

      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title="Create Executive Profile">
        <form onSubmit={handleCreateExecutive} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Name *
            </label>
            <input
              type="text"
              placeholder="e.g., Jane Smith"
              value={newExecutive.name}
              onChange={(e) => setNewExecutive({ ...newExecutive, name: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Title *
            </label>
            <input
              type="text"
              placeholder="e.g., CEO, CTO, VP of Marketing"
              value={newExecutive.title}
              onChange={(e) => setNewExecutive({ ...newExecutive, title: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              LinkedIn URL
            </label>
            <input
              type="url"
              placeholder="https://linkedin.com/in/..."
              value={newExecutive.linkedin_url}
              onChange={(e) => setNewExecutive({ ...newExecutive, linkedin_url: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Twitter/X URL
            </label>
            <input
              type="url"
              placeholder="https://twitter.com/... or https://x.com/..."
              value={newExecutive.twitter_url}
              onChange={(e) => setNewExecutive({ ...newExecutive, twitter_url: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Bio
            </label>
            <textarea
              placeholder="Brief professional background..."
              value={newExecutive.bio}
              onChange={(e) => setNewExecutive({ ...newExecutive, bio: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
              rows="3"
            />
          </div>

          <div className="flex gap-3 pt-4">
            <button
              type="submit"
              disabled={creating}
              className="flex-1 bg-gradient-to-r from-indigo-600 to-blue-600 text-white py-2 px-4 rounded-lg hover:from-indigo-700 hover:to-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
            >
              {creating ? 'Creating...' : 'Create Executive'}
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

export default ExecutiveList;
