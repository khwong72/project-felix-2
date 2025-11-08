import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { Calendar, Loader2, ChevronLeft, ChevronRight, RefreshCw, ChevronDown, ChevronUp, Trash2 } from 'lucide-react';
import useStore from '../store/useStore';
import { apiService } from '../services/api';
import { Button } from '@/components/ui/button';

function PostCalendar() {
  const { selectedExecutive } = useStore();
  const [calendarData, setCalendarData] = useState({});
  const [loading, setLoading] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [selectedPlatform, setSelectedPlatform] = useState(null); // null = all platforms
  const [daysAhead, setDaysAhead] = useState(7);
  const [expandedPosts, setExpandedPosts] = useState(new Set());

  useEffect(() => {
    if (selectedExecutive) {
      loadCalendar();
    }
  }, [selectedExecutive, selectedPlatform, daysAhead]);

  const loadCalendar = async () => {
    if (!selectedExecutive) return;

    setLoading(true);
    try {
      const data = await apiService.getPostCalendar(
        selectedExecutive.id,
        daysAhead,
        selectedPlatform
      );
      // Extract just the calendar object from the response
      setCalendarData(data.calendar || {});
    } catch (error) {
      toast.error('Failed to load calendar');
      console.error('Failed to load calendar:', error);
      setCalendarData({});
    } finally {
      setLoading(false);
    }
  };

  const handleRefreshPosts = async () => {
    if (!selectedExecutive) return;

    setRefreshing(true);
    try {
      const result = await apiService.refreshPostsForExecutive(
        selectedExecutive.id,
        false // don't clear existing posts
      );

      toast.success(
        `Generated ${result.total_generated} posts! Check the news for updates.`,
        { duration: 4000 }
      );

      // Reload calendar to show new posts
      await loadCalendar();
    } catch (error) {
      toast.error('Failed to refresh posts');
      console.error('Failed to refresh posts:', error);
    } finally {
      setRefreshing(false);
    }
  };

  const handleTestGenerate = async () => {
    if (!selectedExecutive) return;

    setRefreshing(true);
    try {
      const result = await apiService.testGenerateSinglePost(
        selectedExecutive.id,
        selectedPlatform || 'linkedin'
      );

      toast.success(
        `TEST: Generated ${result.generated} post for ${result.platform}!`,
        { duration: 3000 }
      );

      // Reload calendar to show new post
      await loadCalendar();
    } catch (error) {
      toast.error('Failed to test generate');
      console.error('Failed to test generate:', error);
    } finally {
      setRefreshing(false);
    }
  };

  const togglePostExpand = (postId) => {
    setExpandedPosts(prev => {
      const newSet = new Set(prev);
      if (newSet.has(postId)) {
        newSet.delete(postId);
      } else {
        newSet.add(postId);
      }
      return newSet;
    });
  };

  const handleDeletePost = async (postId, postTopic) => {
    // Confirm deletion
    if (!window.confirm(`Delete this post?\n\nTopic: ${postTopic}`)) {
      return;
    }

    try {
      await apiService.deleteGeneratedPost(postId);
      toast.success('Post deleted successfully');
      
      // Reload calendar to show updated posts
      await loadCalendar();
    } catch (error) {
      toast.error('Failed to delete post');
      console.error('Failed to delete post:', error);
    }
  };

  if (!selectedExecutive) {
    return (
      <div className="p-6 text-center">
        <div className="inline-flex items-center justify-center w-16 h-16 bg-gray-100 rounded-full mb-4">
          <Calendar className="text-gray-400" size={32} />
        </div>
        <p className="text-gray-500">Select an executive first</p>
        <p className="text-sm text-gray-400 mt-1">to view their content calendar</p>
      </div>
    );
  }

  const dates = Object.keys(calendarData).sort();

  // Debug log to see what dates we're getting
  if (dates.length > 0) {
    console.log('[PostCalendar] Calendar dates:', dates);
    console.log('[PostCalendar] Sample date parse:', dates[0], '→', new Date(dates[0]));
  }

  // Helper function to get relative date label
  const getRelativeDateLabel = (date) => {
    const today = new Date();
    today.setHours(0, 0, 0, 0);

    const targetDate = new Date(date);
    targetDate.setHours(0, 0, 0, 0);

    const diffTime = today - targetDate;
    const diffDays = Math.floor(diffTime / (1000 * 60 * 60 * 24));

    if (diffDays === 0) {
      return 'Today (0 days ago)';
    } else if (diffDays === 1) {
      return 'Yesterday (1 day ago)';
    } else if (diffDays > 1 && diffDays <= 7) {
      const dayName = targetDate.toLocaleDateString('en-US', { weekday: 'long' });
      return `${dayName} (${diffDays} days ago)`;
    } else {
      return `${diffDays} days ago`;
    }
  };

  return (
    <div className="p-6">
      <div className="flex justify-between items-center mb-6">
        <div>
          <h2 className="text-xl font-bold text-gray-900">Content Calendar</h2>
          <p className="text-sm text-gray-500 mt-1">Scheduled posts for {selectedExecutive.name}</p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={handleTestGenerate}
            disabled={refreshing}
            className="flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-all shadow-md disabled:opacity-50 disabled:cursor-not-allowed font-medium"
          >
            <RefreshCw size={18} className={refreshing ? 'animate-spin' : ''} />
            {refreshing ? 'Testing...' : 'TEST (1 post)'}
          </button>
          <Button
            onClick={handleRefreshPosts}
            disabled={refreshing}
          >
            <RefreshCw size={18} className={refreshing ? 'animate-spin' : ''} />
            {refreshing ? 'Checking News...' : 'Check News & Generate'}
          </Button>
          <div className="flex items-center gap-2 border-l border-gray-300 pl-3">
            <button
              onClick={() => setDaysAhead(Math.max(1, daysAhead - 7))}
              className="p-2 text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
            >
              <ChevronLeft size={20} />
            </button>
            <span className="text-sm text-gray-700 font-medium px-3">
              Past {daysAhead} days
            </span>
            <button
              onClick={() => setDaysAhead(daysAhead + 7)}
              className="p-2 text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
            >
              <ChevronRight size={20} />
            </button>
          </div>
        </div>
      </div>

      {/* Platform Filter */}
      <div className="mb-6 flex gap-2">
        <button
          onClick={() => setSelectedPlatform(null)}
          className={`px-4 py-2 rounded-lg border-2 transition-all font-medium text-sm ${
            selectedPlatform === null
              ? 'bg-gray-900 border-gray-900 text-white'
              : 'bg-white border-gray-300 text-gray-700 hover:border-gray-400'
          }`}
        >
          All Platforms
        </button>
        <button
          onClick={() => setSelectedPlatform('linkedin')}
          className={`flex items-center gap-2 px-4 py-2 rounded-lg border-2 transition-all font-medium text-sm ${
            selectedPlatform === 'linkedin'
              ? 'bg-blue-600 border-blue-600 text-white'
              : 'bg-white border-gray-300 text-gray-700 hover:border-gray-400'
          }`}
        >
          LinkedIn
        </button>
        <button
          onClick={() => setSelectedPlatform('twitter')}
          className={`flex items-center gap-2 px-4 py-2 rounded-lg border-2 transition-all font-medium text-sm ${
            selectedPlatform === 'twitter'
              ? 'bg-black border-black text-white'
              : 'bg-white border-gray-300 text-gray-700 hover:border-gray-400'
          }`}
        >
          Twitter
        </button>
      </div>

      {/* Loading State */}
      {loading && (
        <div className="flex items-center justify-center py-12">
          <Loader2 className="animate-spin text-gray-600" size={32} />
        </div>
      )}

      {/* Calendar Grid */}
      {!loading && dates.length === 0 && (
        <div className="text-center py-12">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-gray-100 rounded-full mb-4">
            <Calendar className="text-gray-400" size={32} />
          </div>
          <p className="text-gray-500 mb-2">No scheduled posts</p>
          <p className="text-sm text-gray-400">
            Generate content to see it appear in the calendar
          </p>
        </div>
      )}

      {!loading && dates.length > 0 && (
        <div className="space-y-4">
          {dates.map((dateStr) => {
            const date = new Date(dateStr);
            const platforms = calendarData[dateStr];
            const isToday = new Date().toDateString() === date.toDateString();

            // Check if date is invalid
            const isInvalidDate = isNaN(date.getTime());

            return (
              <div
                key={dateStr}
                className={`p-5 rounded-xl border-2 transition-all ${
                  isToday
                    ? 'bg-blue-50 border-blue-300'
                    : 'bg-white border-gray-200 hover:border-gray-300'
                }`}
              >
                {/* Date Header */}
                <div className="flex items-center justify-between mb-4">
                  <div>
                    <h3 className="font-bold text-gray-900">
                      {isInvalidDate ? (
                        `${dateStr} (Invalid Date Format)`
                      ) : (
                        <>
                          {date.toLocaleDateString('en-US', {
                            weekday: 'long',
                            month: 'long',
                            day: 'numeric',
                          })}
                        </>
                      )}
                    </h3>
                    {!isInvalidDate && (
                      <span className={`inline-block mt-1 px-2 py-0.5 text-xs font-medium rounded-full ${
                        isToday
                          ? 'bg-gray-900 text-white'
                          : 'bg-gray-200 text-gray-700'
                      }`}>
                        {getRelativeDateLabel(dateStr)}
                      </span>
                    )}
                  </div>
                  <div className="text-sm text-gray-500">
                    {Object.values(platforms).flat().length} post(s)
                  </div>
                </div>

                {/* Posts by Platform */}
                <div className="space-y-3">
                  {platforms.linkedin && platforms.linkedin.length > 0 && (
                    <div>
                      <div className="flex items-center gap-2 mb-2">
                        <span className="text-sm font-semibold text-blue-900">
                          LinkedIn ({platforms.linkedin.length})
                        </span>
                      </div>
                      <div className="space-y-2 pl-6">
                        {platforms.linkedin.map((post) => {
                          const isExpanded = expandedPosts.has(post.id);
                          return (
                            <div
                              key={post.id}
                              className="p-3 bg-blue-50 border border-blue-200 rounded-lg"
                            >
                              <p className={`text-sm text-blue-900 whitespace-pre-wrap ${!isExpanded ? 'line-clamp-2' : ''}`}>
                                {post.content}
                              </p>
                              <div className="flex items-center justify-between gap-2 mt-2">
                                <div className="flex items-center gap-2">
                                  <span className="text-xs text-blue-700">
                                    Topic: {post.topic}
                                  </span>
                                  {post.confidence_score && (
                                    <span className="text-xs text-blue-700">
                                      • {(post.confidence_score * 100).toFixed(0)}% confidence
                                    </span>
                                  )}
                                </div>
                                <div className="flex items-center gap-1">
                                  <button
                                    onClick={() => handleDeletePost(post.id, post.topic)}
                                    className="flex items-center gap-1 text-xs text-red-600 hover:text-red-800 hover:bg-red-100 px-2 py-1 rounded transition-colors"
                                    title="Delete post"
                                  >
                                    <Trash2 size={12} />
                                  </button>
                                  <button
                                    onClick={() => togglePostExpand(post.id)}
                                    className="flex items-center gap-1 text-xs text-blue-600 hover:text-blue-800 hover:bg-blue-100 px-2 py-1 rounded transition-colors"
                                  >
                                    {isExpanded ? (
                                      <>
                                        <ChevronUp size={12} />
                                        Show less
                                      </>
                                    ) : (
                                      <>
                                        <ChevronDown size={12} />
                                        Show more
                                      </>
                                    )}
                                  </button>
                                </div>
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  )}

                  {platforms.twitter && platforms.twitter.length > 0 && (
                    <div>
                      <div className="flex items-center gap-2 mb-2">
                        <span className="text-sm font-semibold text-gray-900">
                          Twitter ({platforms.twitter.length})
                        </span>
                      </div>
                      <div className="space-y-2 pl-6">
                        {platforms.twitter.map((post) => {
                          const isExpanded = expandedPosts.has(post.id);
                          return (
                            <div
                              key={post.id}
                              className="p-3 bg-gray-50 border border-gray-300 rounded-lg"
                            >
                              <p className={`text-sm text-gray-900 whitespace-pre-wrap ${!isExpanded ? 'line-clamp-2' : ''}`}>
                                {post.content}
                              </p>
                              <div className="flex items-center justify-between gap-2 mt-2">
                                <div className="flex items-center gap-2">
                                  <span className="text-xs text-gray-700">
                                    Topic: {post.topic}
                                  </span>
                                  {post.confidence_score && (
                                    <span className="text-xs text-gray-700">
                                      • {(post.confidence_score * 100).toFixed(0)}% confidence
                                    </span>
                                  )}
                                </div>
                                <div className="flex items-center gap-1">
                                  <button
                                    onClick={() => handleDeletePost(post.id, post.topic)}
                                    className="flex items-center gap-1 text-xs text-red-600 hover:text-red-800 hover:bg-red-100 px-2 py-1 rounded transition-colors"
                                    title="Delete post"
                                  >
                                    <Trash2 size={12} />
                                  </button>
                                  <button
                                    onClick={() => togglePostExpand(post.id)}
                                    className="flex items-center gap-1 text-xs text-gray-600 hover:text-gray-900 hover:bg-gray-200 px-2 py-1 rounded transition-colors"
                                  >
                                    {isExpanded ? (
                                      <>
                                        <ChevronUp size={12} />
                                        Show less
                                      </>
                                    ) : (
                                      <>
                                        <ChevronDown size={12} />
                                        Show more
                                      </>
                                    )}
                                  </button>
                                </div>
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}

export default PostCalendar;
