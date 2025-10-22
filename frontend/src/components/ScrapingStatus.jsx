import { useEffect, useState } from 'react';
import { Loader2, CheckCircle, AlertCircle, Clock, Sparkles } from 'lucide-react';
import { apiService } from '../services/api';

function ScrapingStatus({ executiveId, onUpdate }) {
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!executiveId) return;

    let pollInterval;
    let shouldPoll = true;

    const fetchStatus = async () => {
      try {
        const data = await apiService.getScrapingStatus(executiveId);
        console.log('Fetched scraping status:', data);
        setStatus(data);
        setLoading(false);

        // Call onUpdate callback if provided
        if (onUpdate) {
          onUpdate(data);
        }

        // Stop polling if scraping is done
        if (data.scraping_status === 'completed' || data.scraping_status === 'failed') {
          shouldPoll = false;
          if (pollInterval) {
            clearInterval(pollInterval);
            pollInterval = null;
          }
        } else if (data.scraping_status === 'pending' || data.scraping_status === 'in_progress') {
          // Continue polling
          if (!pollInterval && shouldPoll) {
            pollInterval = setInterval(fetchStatus, 3000); // Poll every 3 seconds
          }
        }
      } catch (error) {
        console.error('Failed to fetch scraping status:', error);
        setLoading(false);
      }
    };

    // Initial fetch
    fetchStatus();

    return () => {
      shouldPoll = false;
      if (pollInterval) {
        clearInterval(pollInterval);
      }
    };
  }, [executiveId, onUpdate]);

  if (loading || !status) {
    return null;
  }

  // Don't show anything if there's no scraping status
  if (!status.scraping_status) {
    return null;
  }

  const getStatusBadge = () => {
    switch (status.scraping_status) {
      case 'pending':
        return (
          <div className="flex items-center gap-1.5 px-2.5 py-1 bg-gray-100 text-gray-700 rounded-full text-xs font-medium">
            <Clock size={12} />
            Scraping pending
          </div>
        );

      case 'in_progress':
        return (
          <div className="flex items-center gap-1.5 px-2.5 py-1 bg-blue-100 text-blue-700 rounded-full text-xs font-medium">
            <Loader2 size={12} className="animate-spin" />
            Scraping posts...
          </div>
        );

      case 'completed':
        return (
          <div className="flex items-center gap-1.5 px-2.5 py-1 bg-green-100 text-green-700 rounded-full text-xs font-medium">
            <CheckCircle size={12} />
            {status.posts_scraped_count} posts scraped
          </div>
        );

      case 'failed':
        return (
          <div className="flex items-center gap-1.5 px-2.5 py-1 bg-red-100 text-red-700 rounded-full text-xs font-medium">
            <AlertCircle size={12} />
            Scraping failed
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <div className="flex items-center gap-2">
      {getStatusBadge()}
      {status.scraping_status === 'completed' && status.posts_scraped_count > 0 && (
        <Sparkles size={14} className="text-purple-500" />
      )}
    </div>
  );
}

export default ScrapingStatus;
