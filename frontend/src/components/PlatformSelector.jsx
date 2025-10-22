import { Linkedin, Twitter } from 'lucide-react';

function PlatformSelector({ value, onChange, className = '', disabled = false }) {
  const platforms = [
    {
      id: 'linkedin',
      name: 'LinkedIn',
      icon: Linkedin,
      color: 'bg-blue-50 border-blue-200 text-blue-700',
      activeColor: 'bg-blue-600 border-blue-600 text-white',
      hoverColor: 'hover:bg-blue-100 hover:border-blue-300',
    },
    {
      id: 'twitter',
      name: 'Twitter/X',
      icon: Twitter,
      color: 'bg-gray-50 border-gray-200 text-gray-700',
      activeColor: 'bg-black border-black text-white',
      hoverColor: 'hover:bg-gray-100 hover:border-gray-300',
    },
  ];

  return (
    <div className={`flex gap-2 ${className}`}>
      {platforms.map((platform) => {
        const Icon = platform.icon;
        const isActive = value === platform.id;

        return (
          <button
            key={platform.id}
            type="button"
            onClick={() => !disabled && onChange(platform.id)}
            disabled={disabled}
            className={`flex-1 flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg border-2 transition-all ${
              isActive
                ? platform.activeColor
                : `${platform.color} ${!disabled && platform.hoverColor}`
            } ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
          >
            <Icon size={18} />
            <span className="font-medium text-sm">{platform.name}</span>
          </button>
        );
      })}
    </div>
  );
}

export default PlatformSelector;
