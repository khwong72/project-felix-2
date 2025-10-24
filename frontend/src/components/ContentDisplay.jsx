import { Copy, CheckCircle, Sparkles, TrendingUp, RotateCcw, DollarSign, Edit2, RefreshCw, Send, Linkedin, Twitter } from 'lucide-react';
import { useState } from 'react';
import toast from 'react-hot-toast';
import useStore from '../store/useStore';
import apiService from '../services/api';
import { getErrorMessage } from '../utils/errorHandler';
import PlatformSelector from './PlatformSelector';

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
        {isLinkedIn ? <Linkedin size={14} /> : <Twitter size={14} />}
        {isLinkedIn ? 'LinkedIn' : 'Twitter'}
      </span>
    );
  };

  return (
    <div className="p-6">
      <div className="flex justify-between items-center mb-6">
        <div className="flex items-center gap-3">
          <h2 className="text-2xl font-bold bg-gradient-to-r from-green-600 to-emerald-600 bg-clip-text text-transparent">
            Generated Content
          </h2>
          <PlatformBadge platform={generatedPlatform} />
        </div>
        <div className="flex gap-2">
          <button
            onClick={handleEdit}
            className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-lg hover:from-blue-700 hover:to-indigo-700 transition-all transform hover:scale-105 shadow-md"
          >
            <Edit2 size={18} />
            {isEditing ? 'Save' : 'Edit'}
          </button>
          {isEditing && (
            <button
              onClick={handleCancelEdit}
              className="flex items-center gap-2 px-4 py-2 bg-gray-500 text-white rounded-lg hover:bg-gray-600 transition-all transform hover:scale-105 shadow-md"
            >
              Cancel
            </button>
          )}
          <button
            onClick={handleRegenerate}
            disabled={isRegenerating}
            className="flex items-center gap-2 px-4 py-2 bg-primary-700 text-white rounded-lg hover:bg-primary-800 transition-all transform hover:scale-105 shadow-md disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <RefreshCw size={18} className={isRegenerating ? 'animate-spin' : ''} />
            {isRegenerating ? 'Regenerating...' : 'Regenerate'}
          </button>
          <button
            onClick={handleCopy}
            className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-green-600 to-emerald-600 text-white rounded-lg hover:from-green-700 hover:to-emerald-700 transition-all transform hover:scale-105 shadow-md"
          >
            {copied ? <CheckCircle size={18} /> : <Copy size={18} />}
            {copied ? 'Copied!' : 'Copy'}
          </button>
          <button
            onClick={handlePublish}
            disabled={isPublishing}
            className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-orange-600 to-red-600 text-white rounded-lg hover:from-orange-700 hover:to-red-700 transition-all transform hover:scale-105 shadow-md disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Send size={18} />
            {isPublishing ? 'Publishing...' : 'Publish'}
          </button>
        </div>
      </div>

      <div className="space-y-6">
        {/* Platform Selector for Publishing */}
        <div className="p-4 bg-gradient-to-r from-orange-50 to-red-50 border-2 border-orange-200 rounded-xl">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-semibold text-orange-900 mb-1">Publish To</h3>
              <p className="text-xs text-orange-700">Select the platform where you want to publish this content</p>
            </div>
            <div className="w-80">
              <PlatformSelector
                value={publishPlatform}
                onChange={setPublishPlatform}
                disabled={isPublishing}
              />
            </div>
          </div>
        </div>

        {/* Main Content */}
        <div className="p-5 bg-gradient-to-br from-white to-gray-50 border-2 border-gray-200 rounded-2xl shadow-sm">
          <h3 className="font-semibold mb-3 text-gray-700 flex items-center gap-2">
            <Sparkles size={16} className="text-primary-700" />
            Content
          </h3>
          {isEditing ? (
            <textarea
              value={editedContent}
              onChange={(e) => setEditedContent(e.target.value)}
              className="w-full min-h-[300px] p-4 text-gray-800 leading-relaxed border-2 border-blue-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 resize-y"
              placeholder="Edit your content here..."
            />
          ) : (
            <div className="whitespace-pre-wrap text-gray-800 leading-relaxed">
              {generatedContent.content}
            </div>
          )}
        </div>

        {/* Hook */}
        {generatedContent.hook && (
          <div className="p-5 bg-gradient-to-r from-blue-50 to-indigo-50 border-2 border-blue-200 rounded-2xl">
            <h3 className="font-semibold mb-3 text-blue-800 flex items-center gap-2">
              <TrendingUp size={16} />
              Suggested Hook
            </h3>
            <p className="text-blue-900 font-medium">{generatedContent.hook}</p>
          </div>
        )}

        {/* Metrics */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="relative overflow-hidden p-4 bg-gray-50 border-2 border-gray-200 rounded-xl">
            <div className="relative z-10">
              <div className="text-sm text-gray-700 font-medium mb-1">Confidence</div>
              <div className="text-3xl font-bold text-gray-900">
                {(generatedContent.confidence * 100).toFixed(0)}%
              </div>
            </div>
            <div className="absolute -right-2 -bottom-2 w-20 h-20 bg-gray-200 rounded-full opacity-20"></div>
          </div>

          <div className="relative overflow-hidden p-4 bg-gradient-to-br from-green-50 to-green-100 border-2 border-green-200 rounded-xl">
            <div className="relative z-10">
              <div className="text-sm text-green-700 font-medium mb-1">Burstiness</div>
              <div className="text-3xl font-bold text-green-900">
                {generatedContent.burstiness?.toFixed(1)}
              </div>
            </div>
            <div className="absolute -right-2 -bottom-2 w-20 h-20 bg-green-200 rounded-full opacity-20"></div>
          </div>

          <div className="relative overflow-hidden p-4 bg-gradient-to-br from-orange-50 to-orange-100 border-2 border-orange-200 rounded-xl">
            <div className="relative z-10">
              <div className="text-sm text-orange-700 font-medium mb-1 flex items-center gap-1">
                <RotateCcw size={14} />
                Iterations
              </div>
              <div className="text-3xl font-bold text-orange-900">
                {generatedContent.iterations}
              </div>
            </div>
            <div className="absolute -right-2 -bottom-2 w-20 h-20 bg-orange-200 rounded-full opacity-20"></div>
          </div>

          <div className="relative overflow-hidden p-4 bg-gradient-to-br from-gray-50 to-gray-100 border-2 border-gray-200 rounded-xl">
            <div className="relative z-10">
              <div className="text-sm text-gray-700 font-medium mb-1 flex items-center gap-1">
                <DollarSign size={14} />
                Cost
              </div>
              <div className="text-3xl font-bold text-gray-900">
                ${generatedContent.cost_usd?.toFixed(3)}
              </div>
            </div>
            <div className="absolute -right-2 -bottom-2 w-20 h-20 bg-gray-200 rounded-full opacity-20"></div>
          </div>
        </div>

        {/* Facts */}
        {generatedContent.facts && generatedContent.facts.length > 0 && (
          <div className="p-5 bg-gradient-to-r from-emerald-50 to-teal-50 border-2 border-emerald-200 rounded-2xl">
            <h3 className="font-semibold mb-3 text-emerald-800">Fact Checked Claims</h3>
            <ul className="space-y-3">
              {generatedContent.facts.map((fact, index) => (
                <li key={index} className="text-sm text-emerald-900">
                  <div className="flex items-start gap-2">
                    <CheckCircle size={16} className="text-emerald-600 mt-0.5 flex-shrink-0" />
                    <div className="flex-1">
                      <div className="font-medium">{typeof fact === 'string' ? fact : fact.claim}</div>
                      {typeof fact === 'object' && fact.confidence !== undefined && (
                        <div className="text-xs text-emerald-700 mt-1">
                          Confidence: {(fact.confidence * 100).toFixed(0)}%
                          {fact.type && <span className="ml-2">• {fact.type}</span>}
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
          <div className="p-5 bg-gradient-to-r from-yellow-50 to-orange-50 border-2 border-yellow-200 rounded-2xl">
            <h3 className="font-semibold mb-3 text-yellow-800">⚠️ Style Issues Found</h3>
            <ul className="space-y-2">
              {generatedContent.style_issues.map((issue, index) => (
                <li key={index} className="text-sm text-yellow-900">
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
