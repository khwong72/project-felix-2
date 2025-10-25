import { useState } from 'react';
import toast from 'react-hot-toast';
import { Sparkles, Wand2, Loader2 } from 'lucide-react';
import useStore from '../store/useStore';
import { apiService } from '../services/api';
import PlatformSelector from './PlatformSelector';
import { getErrorMessage } from '../utils/errorHandler';
import { Button } from '@/components/ui/button';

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
      const errorMessage = getErrorMessage(error, 'Generation failed');
      toast.error(errorMessage);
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
      <h2 className="text-2xl font-bold mb-6 text-gray-900">
        Generate Content
      </h2>

      <div className="mb-6 p-4 bg-gray-50 border border-gray-200 rounded-lg">
        <p className="text-sm text-gray-900">
          <strong>Generating for:</strong> {selectedExecutive.name}
        </p>
        <p className="text-xs text-gray-600 mt-1">{selectedExecutive.title}</p>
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
            className="form-textarea"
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
            className="form-select"
          >
            <option value="professional">Professional</option>
            <option value="thought_leadership">Thought Leadership</option>
            <option value="storytelling">Storytelling</option>
            <option value="educational">Educational</option>
          </select>
        </div>

        <Button
          type="submit"
          disabled={isGenerating}
          className="w-full"
        >
          <Sparkles size={20} />
          {isGenerating ? (
            <span className="flex items-center gap-2">
              <Loader2 className="animate-spin" size={20} />
              Generating...
            </span>
          ) : (
            'Generate Content'
          )}
        </Button>
      </form>

      <div className="mt-6 p-4 bg-green-50 border border-green-200 rounded-lg text-sm text-green-800">
        <strong>Multi-Agent System Active:</strong> Research → Write → Style Check → Fact Check → Quality Score
      </div>
    </div>
  );
}

export default ContentForm;
