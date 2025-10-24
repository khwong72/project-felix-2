import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { Plus, FileText, Trash2, Calendar, Sparkles, Loader2, Linkedin, Twitter } from 'lucide-react';
import useStore from '../store/useStore';
import { apiService } from '../services/api';
import { getErrorMessage } from '../utils/errorHandler';
import Modal from './Modal';
import ScrapingStatus from './ScrapingStatus';

function VoiceTraining() {
  const { selectedExecutive } = useStore();
  const [samplePosts, setSamplePosts] = useState([]);
  const [loading, setLoading] = useState(false);
  const [showModal, setShowModal] = useState(false);
  const [creating, setCreating] = useState(false);
  const [scraping, setScraping] = useState(false);
  const [scrapingStatus, setScrapingStatus] = useState(null);
  const [newPost, setNewPost] = useState({
    content: '',
    platform: 'linkedin',
    posted_date: '',
    engagement_metrics: null
  });

  useEffect(() => {
    if (selectedExecutive) {
      loadSamplePosts();
    }
  }, [selectedExecutive]);

  const loadSamplePosts = async () => {
    if (!selectedExecutive) return;

    setLoading(true);
    try {
      const data = await apiService.getSamplePosts(selectedExecutive.id);
      setSamplePosts(data);
    } catch (error) {
      toast.error('Failed to load sample posts');
      console.error('Failed to load sample posts:', error);
      setSamplePosts([]);
    } finally {
      setLoading(false);
    }
  };

  const handleCreatePost = async (e) => {
    e.preventDefault();
    setCreating(true);
    try {
      const created = await apiService.createSamplePost({
        ...newPost,
        executive_id: selectedExecutive.id,
      });
      setSamplePosts([created, ...samplePosts]);
      setNewPost({ content: '', platform: 'linkedin', posted_date: '', engagement_metrics: null });
      setShowModal(false);
      toast.success('Sample post added!');
    } catch (error) {
      toast.error('Failed to create sample post');
      console.error('Failed to create sample post:', error);
    } finally {
      setCreating(false);
    }
  };

  const handleDeletePost = async (postId) => {
    if (!confirm('Delete this sample post?')) return;

    try {
      await apiService.deleteSamplePost(postId);
      setSamplePosts(samplePosts.filter(p => p.id !== postId));
      toast.success('Sample post deleted');
    } catch (error) {
      toast.error('Failed to delete post');
      console.error('Failed to delete post:', error);
    }
  };

  const handleScrapeLinkedIn = async () => {
    if (!selectedExecutive?.linkedin_url) {
      toast.error('No LinkedIn URL found for this executive');
      return;
    }

    setScraping(true);
    try {
      const response = await apiService.triggerScraping(selectedExecutive.id, 'linkedin');
      console.log('LinkedIn scraping triggered:', response);

      // Set initial scraping status to trigger polling
      setScrapingStatus({
        scraping_status: 'pending',
        posts_scraped_count: 0
      });

      toast.success('LinkedIn scraping started! This may take 30-60 seconds.');
    } catch (error) {
      const errorMessage = getErrorMessage(error, 'Failed to start scraping');
      toast.error(errorMessage);
      console.error('Failed to trigger scraping:', error);
    } finally {
      setScraping(false);
    }
  };

  const handleScrapeTwitter = async () => {
    if (!selectedExecutive?.twitter_url) {
      toast.error('No Twitter URL found for this executive');
      return;
    }

    setScraping(true);
    try {
      const response = await apiService.triggerScraping(selectedExecutive.id, 'twitter');
      console.log('Twitter scraping triggered:', response);

      // Set initial scraping status to trigger polling
      setScrapingStatus({
        scraping_status: 'pending',
        posts_scraped_count: 0
      });

      toast.success('Twitter scraping started! This may take 30-60 seconds.');
    } catch (error) {
      const errorMessage = getErrorMessage(error, 'Failed to start scraping');
      toast.error(errorMessage);
      console.error('Failed to trigger scraping:', error);
    } finally {
      setScraping(false);
    }
  };

  const handleScrapingUpdate = (status) => {
    console.log('Scraping status update:', status);
    setScrapingStatus(status);

    // Reload posts when scraping completes
    if (status.scraping_status === 'completed') {
      console.log('Scraping completed, reloading posts...');
      loadSamplePosts();
      if (status.posts_scraped_count > 0) {
        toast.success(`Successfully scraped ${status.posts_scraped_count} posts!`);
      } else {
        toast.info('Scraping completed but no posts found. The executive may not have recent LinkedIn posts.');
      }
    } else if (status.scraping_status === 'failed') {
      console.error('Scraping failed:', status.error);
      toast.error(status.error || 'Scraping failed. Please try again.');
    }
  };

  if (!selectedExecutive) {
    return (
      <div className="p-6 text-center">
        <div className="inline-flex items-center justify-center w-16 h-16 bg-gray-100 rounded-full mb-4">
          <FileText className="text-gray-400" size={32} />
        </div>
        <p className="text-gray-500">Select an executive first</p>
        <p className="text-sm text-gray-400 mt-1">to manage voice training</p>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="p-6 flex items-center justify-center">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="p-6">
      <div className="mb-6">
        <div className="flex justify-between items-start mb-4">
          <div>
            <h2 className="text-xl font-bold text-gray-900">Voice Training</h2>
            <p className="text-sm text-gray-500 mt-1">Add sample posts to train the AI</p>
          </div>
        </div>
        <div className="flex flex-col gap-2">
          <div className="grid grid-cols-2 gap-2">
            {selectedExecutive?.linkedin_url && (
              <button
                onClick={handleScrapeLinkedIn}
                disabled={scraping || scrapingStatus?.scraping_status === 'in_progress'}
                className="flex items-center justify-center gap-2 px-4 py-2.5 bg-gradient-to-r from-blue-600 to-blue-700 text-white rounded-lg hover:from-blue-700 hover:to-blue-800 transition-all shadow-md disabled:opacity-50 disabled:cursor-not-allowed font-medium"
              >
                {scraping || scrapingStatus?.scraping_status === 'in_progress' ? (
                  <>
                    <Loader2 size={18} className="animate-spin" />
                    Scraping...
                  </>
                ) : (
                  <>
                    <Linkedin size={18} />
                    Scrape LinkedIn
                  </>
                )}
              </button>
            )}
            {selectedExecutive?.twitter_url && (
              <button
                onClick={handleScrapeTwitter}
                disabled={scraping || scrapingStatus?.scraping_status === 'in_progress'}
                className="flex items-center justify-center gap-2 px-4 py-2.5 bg-gradient-to-r from-black to-gray-900 text-white rounded-lg hover:from-gray-900 hover:to-black transition-all shadow-md disabled:opacity-50 disabled:cursor-not-allowed font-medium"
              >
                {scraping || scrapingStatus?.scraping_status === 'in_progress' ? (
                  <>
                    <Loader2 size={18} className="animate-spin" />
                    Scraping...
                  </>
                ) : (
                  <>
                    <Twitter size={18} />
                    Scrape Twitter
                  </>
                )}
              </button>
            )}
          </div>
          <button
            onClick={() => setShowModal(true)}
            className="w-full flex items-center justify-center gap-2 px-4 py-2.5 bg-white text-gray-700 border-2 border-gray-300 rounded-lg hover:bg-gray-50 hover:border-gray-400 transition-all font-medium"
          >
            <Plus size={18} />
            Add Manually
          </button>
        </div>
      </div>

      {/* Scraping Status Banner */}
      {scrapingStatus && (scrapingStatus.scraping_status === 'pending' || scrapingStatus.scraping_status === 'in_progress') && (
        <div className="mb-4 p-4 bg-purple-50 border border-purple-200 rounded-lg">
          <div className="flex items-center gap-3">
            <ScrapingStatus executiveId={selectedExecutive.id} onUpdate={handleScrapingUpdate} />
            <span className="text-sm text-purple-700">
              This may take 30-60 seconds. You can continue working while we scrape posts.
            </span>
          </div>
        </div>
      )}

      {samplePosts.length > 0 && (
        <div className="mb-4 p-3 bg-blue-50 border border-blue-200 rounded-lg">
          <div className="flex items-center justify-between">
            <div className="text-sm text-blue-800">
              <strong>{samplePosts.length} posts</strong> available for voice training
            </div>
            {scrapingStatus?.posts_scraped_count > 0 && (
              <div className="flex items-center gap-1.5 text-xs text-purple-700">
                <Sparkles size={12} />
                {scrapingStatus.posts_scraped_count} from LinkedIn
              </div>
            )}
          </div>
        </div>
      )}

      <div className="space-y-3">
        {samplePosts.map((post) => (
          <div
            key={post.id}
            className="group relative p-4 bg-white/60 backdrop-blur-sm border-2 border-gray-200 rounded-xl hover:border-blue-200 hover:shadow-md transition-all"
          >
            <div className="flex items-start justify-between gap-3">
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-2">
                  <span className="inline-flex items-center px-2 py-1 rounded-md text-xs font-medium bg-blue-100 text-blue-700">
                    {post.platform}
                  </span>
                  {post.posted_date && (
                    <span className="flex items-center gap-1 text-xs text-gray-500">
                      <Calendar size={12} />
                      {new Date(post.posted_date).toLocaleDateString()}
                    </span>
                  )}
                </div>
                <p className="text-sm text-gray-700 whitespace-pre-wrap line-clamp-3">{post.content}</p>
              </div>
              <button
                onClick={() => handleDeletePost(post.id)}
                className="opacity-0 group-hover:opacity-100 p-2 text-red-600 hover:bg-red-50 rounded-lg transition-all"
              >
                <Trash2 size={16} />
              </button>
            </div>
          </div>
        ))}
      </div>

      {samplePosts.length === 0 && (
        <div className="text-center py-12">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-gray-100 rounded-full mb-4">
            <FileText className="text-gray-400" size={32} />
          </div>
          <p className="text-gray-500 mb-2">No sample posts yet</p>
          <p className="text-sm text-gray-400">
            {selectedExecutive?.linkedin_url
              ? 'Click "Scrape LinkedIn" above to automatically import posts, or add manually'
              : `Add 3-5 posts manually to train the AI on ${selectedExecutive.name}'s voice`
            }
          </p>
        </div>
      )}

      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title="Add Sample Post">
        <form onSubmit={handleCreatePost} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Platform *
            </label>
            <select
              value={newPost.platform}
              onChange={(e) => setNewPost({ ...newPost, platform: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              required
            >
              <option value="linkedin">LinkedIn</option>
              <option value="twitter">Twitter</option>
              <option value="blog">Blog</option>
              <option value="other">Other</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Content *
            </label>
            <textarea
              placeholder="Paste the full content of a previous post by this executive..."
              value={newPost.content}
              onChange={(e) => setNewPost({ ...newPost, content: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              rows="8"
              required
            />
            <p className="mt-1 text-xs text-gray-500">Paste authentic content to train the AI on writing style</p>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Posted Date
            </label>
            <input
              type="date"
              value={newPost.posted_date}
              onChange={(e) => setNewPost({ ...newPost, posted_date: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div className="flex gap-3 pt-4">
            <button
              type="submit"
              disabled={creating}
              className="flex-1 bg-gradient-to-r from-blue-600 to-cyan-600 text-white py-2 px-4 rounded-lg hover:from-blue-700 hover:to-cyan-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
            >
              {creating ? 'Adding...' : 'Add Sample Post'}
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

export default VoiceTraining;
