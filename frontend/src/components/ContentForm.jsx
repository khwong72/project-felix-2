import { useState } from 'react';
import toast from 'react-hot-toast';
import { Sparkles, Wand2 } from 'lucide-react';
import useStore from '../store/useStore';
import { apiService } from '../services/api';
import PlatformSelector from './PlatformSelector';

function ContentForm() {
  const { selectedExecutive, isGenerating, setIsGenerating, setGeneratedContent, contentForm, setContentForm } = useStore();
  const [topic, setTopic] = useState('');
  const [platform, setPlatform] = useState('linkedin');
  const [stylePreset, setStylePreset] = useState('thought_leadership');

  const handleGenerate = async (e) => {
    e.preventDefault();
    setIsGenerating(true);

    // Store form data in global state for use in ContentDisplay
    setContentForm({
      topic,
      platform,
      style_preset: stylePreset,
    });

    try {
      // Call real API
      const result = await apiService.generateContent({
        executive_id: selectedExecutive.id,
        topic: topic,
        platform: platform,
        style_preset: stylePreset,
      });

      // Transform to match store format
      const generatedContent = {
        content: result.content,
        hook: result.hook,
        platform: platform,
        confidence: result.confidence_score,
        burstiness: result.burstiness_score,
        iterations: result.iterations,
        facts: result.facts,
        cost_usd: result.cost_usd,
        quality_metrics: result.quality_metrics,
        style_issues: result.style_issues,
        research_data: result.research_data,
      };

      setGeneratedContent(generatedContent);
      toast.success(`Content generated! (${result.iterations} iterations, confidence: ${(result.confidence_score * 100).toFixed(0)}%)`);
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Generation failed');
      console.error('Generation failed:', error);
    } finally {
      setIsGenerating(false);
    }
  };

  if (!selectedExecutive) {
    return (
      <div className="p-6 text-center">
        <div className="inline-flex items-center justify-center w-16 h-16 bg-gray-100 rounded-full mb-4">
          <Wand2 className="text-gray-400" size={32} />
        </div>
        <p className="text-gray-500">Select an executive first</p>
        <p className="text-sm text-gray-400 mt-1">to generate content</p>
      </div>
    );
  }

  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold mb-6 bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
        Generate Content
      </h2>

      <div className="mb-6 p-4 bg-gradient-to-r from-purple-50 to-pink-50 border border-purple-200 rounded-xl">
        <p className="text-sm text-purple-900">
          <strong>Generating for:</strong> {selectedExecutive.name}
        </p>
        <p className="text-xs text-purple-700 mt-1">{selectedExecutive.title}</p>
      </div>

      <form onSubmit={handleGenerate} className="space-y-6">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Topic / Angle
          </label>
          <textarea
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="What should this post be about? (e.g., 'AI in healthcare', 'team culture', 'recent product launch')"
            className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-all"
            rows="4"
            required
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Platform
          </label>
          <PlatformSelector
            value={platform}
            onChange={setPlatform}
            disabled={isGenerating}
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Style Preset
          </label>
          <select
            value={stylePreset}
            onChange={(e) => setStylePreset(e.target.value)}
            className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-all"
          >
            <option value="professional">Professional</option>
            <option value="thought_leadership">Thought Leadership</option>
            <option value="storytelling">Storytelling</option>
            <option value="educational">Educational</option>
          </select>
        </div>

        <button
          type="submit"
          disabled={isGenerating}
          className="w-full flex items-center justify-center gap-2 px-6 py-4 bg-gradient-to-r from-purple-600 to-pink-600 text-white rounded-xl hover:from-purple-700 hover:to-pink-700 disabled:opacity-50 disabled:cursor-not-allowed font-medium shadow-lg transform hover:scale-[1.02] active:scale-[0.98] transition-all"
        >
          <Sparkles size={20} />
          {isGenerating ? (
            <span className="flex items-center gap-2">
              <svg className="animate-spin h-5 w-5" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              Generating...
            </span>
          ) : (
            'Generate Content'
          )}
        </button>
      </form>

      <div className="mt-6 p-4 bg-green-50 border border-green-200 rounded-xl text-sm text-green-800">
        <strong>Multi-Agent System Active:</strong> Research → Write → Style Check → Fact Check → Quality Score
      </div>
    </div>
  );
}

export default ContentForm;
