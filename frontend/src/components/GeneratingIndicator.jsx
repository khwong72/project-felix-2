import { useState, useEffect } from 'react';
import { Brain, Search, PenTool, Sparkles } from 'lucide-react';

const loadingStages = [
  {
    icon: Brain,
    message: "Analyzing voice patterns...",
    color: "text-purple-600",
    bgColor: "bg-purple-100",
  },
  {
    icon: Search,
    message: "Researching latest insights...",
    color: "text-blue-600",
    bgColor: "bg-blue-100",
  },
  {
    icon: PenTool,
    message: "Crafting your post...",
    color: "text-green-600",
    bgColor: "bg-green-100",
  },
  {
    icon: Sparkles,
    message: "Adding final touches...",
    color: "text-pink-600",
    bgColor: "bg-pink-100",
  },
];

function GeneratingIndicator() {
  const [currentStage, setCurrentStage] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => {
      setCurrentStage((prev) => (prev + 1) % loadingStages.length);
    }, 3000); // Rotate every 3 seconds

    return () => clearInterval(interval);
  }, []);

  const stage = loadingStages[currentStage];
  const Icon = stage.icon;

  return (
    <div className="p-8 text-center">
      {/* Animated Icon */}
      <div className="flex justify-center mb-6">
        <div className={`relative ${stage.bgColor} rounded-full p-6 animate-pulse`}>
          <Icon className={`${stage.color} w-12 h-12`} />

          {/* Ripple Effect */}
          <div className="absolute inset-0 rounded-full animate-ping opacity-20 bg-current"></div>
        </div>
      </div>

      {/* Message */}
      <p className="text-xl font-semibold text-gray-900 mb-2">
        {stage.message}
      </p>
      <p className="text-sm text-gray-500">
        This usually takes 10-30 seconds
      </p>

      {/* Progress Dots */}
      <div className="flex justify-center gap-2 mt-6">
        {loadingStages.map((_, index) => (
          <div
            key={index}
            className={`w-2 h-2 rounded-full transition-all duration-300 ${
              index === currentStage
                ? 'bg-purple-600 w-8'
                : 'bg-gray-300'
            }`}
          />
        ))}
      </div>
    </div>
  );
}

export default GeneratingIndicator;
