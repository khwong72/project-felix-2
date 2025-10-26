import { Copy, CheckCircle, Sparkles, TrendingUp, RotateCcw, DollarSign, Edit2, RefreshCw, Send } from 'lucide-react';
import { useState } from 'react';
import toast from 'react-hot-toast';
import useStore from '../store/useStore';
import apiService from '../services/api';
import { getErrorMessage } from '../utils/errorHandler';
import PlatformSelector from './PlatformSelector';
import { Button } from '@/components/ui/button';

function ContentDisplay() {
  const { generatedContent, selectedExecutive, contentForm, setGeneratedContent } = useStore();
  const [copied, setCopied] = useState(false);
  const [isEditing, setIsEditing] = useState(false);
  const [editedContent, setEditedContent] = useState('');
  const [isRegenerating, setIsRegenerating] = useState(false);
  const [isPublishing, setIsPublishing] = useState(false);
  const [publishPlatform, setPublishPlatform] = useState('linkedin');

  if (!generatedContent) {
    return (
      <div className="p-6 text-center">
        <div className="inline-flex items-center justify-center w-16 h-16 bg-gray-100 rounded-full mb-4">
          <Sparkles className="text-gray-400" size={32} />
        </div>
        <p className="text-gray-500">Generated content will appear here</p>
      </div>
    );
  }

  const handleCopy = () => {
    const contentToCopy = isEditing ? editedContent : generatedContent.content;
    navigator.clipboard.writeText(contentToCopy);
    setCopied(true);
    toast.success('Content copied to clipboard!');
    setTimeout(() => setCopied(false), 2000);
  };

  const handleEdit = () => {
    if (!isEditing) {
      setEditedContent(generatedContent.content);
      setIsEditing(true);
    } else {
      // Save edited content
      setGeneratedContent({
        ...generatedContent,
        content: editedContent,
      });
      setIsEditing(false);
      toast.success('Changes saved!');
    }
  };

  const handleCancelEdit = () => {
    setIsEditing(false);
    setEditedContent('');
  };

  const handleRegenerate = async () => {
    if (!selectedExecutive || !contentForm.topic) {
      toast.error('Please select an executive and enter a topic');
      return;
    }

    setIsRegenerating(true);
    try {
      const response = await apiService.generateContent({
        executive_id: selectedExecutive.id,
        topic: contentForm.topic,
        style_preset: contentForm.style_preset,
      });

      setGeneratedContent({
        content: response.content,
        hook: response.hook,
        confidence: response.confidence_score,
        burstiness: response.burstiness_score,
        iterations: response.iterations,
        cost_usd: response.cost_summary?.total_cost_usd || 0,
        facts: response.facts || [],
        style_issues: response.style_issues || [],
      });

      toast.success('Content regenerated successfully!');
    } catch (error) {
      console.error('Failed to regenerate content:', error);
      const errorMessage = getErrorMessage(error, 'Failed to regenerate content');
      toast.error(errorMessage);
    } finally {
      setIsRegenerating(false);
    }
  };

  const handlePublish = async () => {
    if (!selectedExecutive) {
      toast.error('No executive selected');
      return;
    }

    setIsPublishing(true);
    try {
      const contentToPublish = isEditing ? editedContent : generatedContent.content;

      await apiService.publishPost({
        executive_id: selectedExecutive.id,
        topic: contentForm.topic,
        content: contentToPublish,
        hook: generatedContent.hook,
        platform: publishPlatform,
        status: 'published',
        confidence_score: generatedContent.confidence,
        burstiness_score: generatedContent.burstiness,
      });

      toast.success(`Content published to ${publishPlatform === 'linkedin' ? 'LinkedIn' : 'Twitter'}!`);
      setIsEditing(false);
    } catch (error) {
      console.error('Failed to publish content:', error);
      const errorMessage = getErrorMessage(error, 'Failed to publish content');
      toast.error(errorMessage);
    } finally {
      setIsPublishing(false);
    }
  };

  const generatedPlatform = generatedContent.platform || contentForm.platform || 'linkedin';

  const PlatformBadge = ({ platform }) => {
    const isLinkedIn = platform === 'linkedin';
    return (
      <span className={`inline-flex items-center gap-1 px-3 py-1 rounded-full text-sm font-medium ${
        isLinkedIn
          ? 'bg-blue-100 text-blue-700 border border-blue-300'
          : 'bg-black text-white border border-gray-700'
      }`}>
        {isLinkedIn ? 'LinkedIn' : 'Twitter'}
      </span>
    );
  };

  return (
    <div className="p-4 md:p-6">
      {/* Header Section - Responsive */}
      <div className="flex flex-col lg:flex-row lg:justify-between lg:items-center gap-4 mb-6">
        <div className="flex flex-wrap items-center gap-3">
          <h2 className="text-xl sm:text-2xl font-bold text-gray-900">
            Generated Content
          </h2>
          <PlatformBadge platform={generatedPlatform} />
        </div>
        
        {/* Action Buttons - Responsive Grid */}
        <div className="flex flex-wrap gap-2">
          <Button
            onClick={handleEdit}
            className="flex-shrink-0"
          >
            <Edit2 size={18} />
            <span className="hidden sm:inline">{isEditing ? 'Save' : 'Edit'}</span>
          </Button>
          {isEditing && (
            <Button
              onClick={handleCancelEdit}
              variant="outline"
              className="flex-shrink-0"
            >
              Cancel
            </Button>
          )}
          <Button
            onClick={handleRegenerate}
            disabled={isRegenerating}
            className="flex-shrink-0"
          >
            <RefreshCw size={18} className={isRegenerating ? 'animate-spin' : ''} />
            <span className="hidden sm:inline">{isRegenerating ? 'Regenerating...' : 'Regenerate'}</span>
          </Button>
          <Button
            onClick={handleCopy}
            className="flex-shrink-0"
          >
            {copied ? <CheckCircle size={18} /> : <Copy size={18} />}
            <span className="hidden sm:inline">{copied ? 'Copied!' : 'Copy'}</span>
          </Button>
          <Button
            onClick={handlePublish}
            disabled={isPublishing}
            variant="destructive"
            className="flex-shrink-0"
          >
            <Send size={18} />
            <span className="hidden sm:inline">{isPublishing ? 'Publishing...' : 'Publish'}</span>
          </Button>
        </div>
      </div>

      <div className="space-y-4 md:space-y-6">
        {/* Platform Selector for Publishing - Responsive */}
        <div className="p-4 bg-orange-50 border-2 border-orange-200 rounded-lg">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
            <div className="flex-shrink-0">
              <h3 className="font-semibold text-orange-900 mb-1">Publish To</h3>
              <p className="text-xs text-orange-700">Select the platform where you want to publish this content</p>
            </div>
            <div className="w-full sm:w-auto sm:min-w-[280px] sm:max-w-[320px]">
              <PlatformSelector
                value={publishPlatform}
                onChange={setPublishPlatform}
                disabled={isPublishing}
              />
            </div>
          </div>
        </div>

        {/* Main Content */}
        <div className="p-4 md:p-5 bg-white border-2 border-gray-200 rounded-lg shadow-sm">
          <h3 className="font-semibold mb-3 text-gray-700 flex items-center gap-2">
            <Sparkles size={16} className="text-primary-700" />
            Content
          </h3>
          {isEditing ? (
            <textarea
              value={editedContent}
              onChange={(e) => setEditedContent(e.target.value)}
              className="form-textarea min-h-[300px] text-gray-800 leading-relaxed resize-y w-full"
              placeholder="Edit your content here..."
            />
          ) : (
            <div className="whitespace-pre-wrap text-gray-800 leading-relaxed text-sm md:text-base">
              {generatedContent.content}
            </div>
          )}
        </div>

        {/* Hook */}
        {generatedContent.hook && (
          <div className="p-4 md:p-5 bg-blue-50 border-2 border-blue-200 rounded-lg">
            <h3 className="font-semibold mb-3 text-blue-800 flex items-center gap-2">
              <TrendingUp size={16} />
              Suggested Hook
            </h3>
            <p className="text-blue-900 font-medium text-sm md:text-base">{generatedContent.hook}</p>
          </div>
        )}

        {/* Metrics - Enhanced Responsive Grid */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 md:gap-4">
          <div className="relative overflow-hidden p-3 md:p-4 bg-gray-50 border-2 border-gray-200 rounded-lg">
            <div className="relative z-10">
              <div className="text-xs md:text-sm text-gray-700 font-medium mb-1">Confidence</div>
              <div className="text-2xl md:text-3xl font-bold text-gray-900">
                {(generatedContent.confidence * 100).toFixed(0)}%
              </div>
            </div>
            <div className="absolute -right-2 -bottom-2 w-16 h-16 md:w-20 md:h-20 bg-gray-200 rounded-full opacity-20"></div>
          </div>

          <div className="relative overflow-hidden p-3 md:p-4 bg-green-50 border-2 border-green-200 rounded-lg">
            <div className="relative z-10">
              <div className="text-xs md:text-sm text-green-700 font-medium mb-1">Burstiness</div>
              <div className="text-2xl md:text-3xl font-bold text-green-900">
                {generatedContent.burstiness?.toFixed(1)}
              </div>
            </div>
            <div className="absolute -right-2 -bottom-2 w-16 h-16 md:w-20 md:h-20 bg-green-200 rounded-full opacity-20"></div>
          </div>

          <div className="relative overflow-hidden p-3 md:p-4 bg-orange-50 border-2 border-orange-200 rounded-lg">
            <div className="relative z-10">
              <div className="text-xs md:text-sm text-orange-700 font-medium mb-1 flex items-center gap-1">
                <RotateCcw size={12} className="md:w-3.5 md:h-3.5" />
                <span>Iterations</span>
              </div>
              <div className="text-2xl md:text-3xl font-bold text-orange-900">
                {generatedContent.iterations}
              </div>
            </div>
            <div className="absolute -right-2 -bottom-2 w-16 h-16 md:w-20 md:h-20 bg-orange-200 rounded-full opacity-20"></div>
          </div>

          <div className="relative overflow-hidden p-3 md:p-4 bg-gray-50 border-2 border-gray-200 rounded-lg">
            <div className="relative z-10">
              <div className="text-xs md:text-sm text-gray-700 font-medium mb-1 flex items-center gap-1">
                <DollarSign size={12} className="md:w-3.5 md:h-3.5" />
                <span>Cost</span>
              </div>
              <div className="text-2xl md:text-3xl font-bold text-gray-900">
                ${generatedContent.cost_usd?.toFixed(3)}
              </div>
            </div>
            <div className="absolute -right-2 -bottom-2 w-16 h-16 md:w-20 md:h-20 bg-gray-200 rounded-full opacity-20"></div>
          </div>
        </div>

        {/* Facts */}
        {generatedContent.facts && generatedContent.facts.length > 0 && (
          <div className="p-4 md:p-5 bg-emerald-50 border-2 border-emerald-200 rounded-lg">
            <h3 className="font-semibold mb-3 text-emerald-800 text-sm md:text-base">Fact Checked Claims</h3>
            <ul className="space-y-3">
              {generatedContent.facts.map((fact, index) => (
                <li key={index} className="text-xs md:text-sm text-emerald-900">
                  <div className="flex items-start gap-2">
                    <CheckCircle size={16} className="text-emerald-600 mt-0.5 flex-shrink-0" />
                    <div className="flex-1 min-w-0">
                      <div className="font-medium break-words">{typeof fact === 'string' ? fact : fact.claim}</div>
                      {typeof fact === 'object' && fact.confidence !== undefined && (
                        <div className="text-xs text-emerald-700 mt-1 flex flex-wrap items-center gap-1">
                          <span>Confidence: {(fact.confidence * 100).toFixed(0)}%</span>
                          {fact.type && <span>• {fact.type}</span>}
                        </div>
                      )}
                    </div>
                  </div>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Style Issues */}
        {generatedContent.style_issues && generatedContent.style_issues.length > 0 && (
          <div className="p-4 md:p-5 bg-yellow-50 border-2 border-yellow-200 rounded-lg">
            <h3 className="font-semibold mb-3 text-yellow-800 text-sm md:text-base">⚠️ Style Issues Found</h3>
            <ul className="space-y-2">
              {generatedContent.style_issues.map((issue, index) => (
                <li key={index} className="text-xs md:text-sm text-yellow-900 break-words">
                  • {issue}
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}

export default ContentDisplay;
