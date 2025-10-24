function TabNavigation({ tabs, activeTab, onTabChange }) {
  console.log('❌ USING OLD JSX TABS - Not the shadcn version');
  return (
    <div className="flex gap-1 p-1 bg-gray-100 rounded-lg mb-6">
      {tabs.map((tab) => (
        <button
          key={tab.id}
          onClick={() => onTabChange(tab.id)}
          className={`flex-1 flex items-center justify-center gap-2 px-4 py-2.5 rounded-md font-medium text-sm transition-all ${
            activeTab === tab.id
              ? 'bg-white text-primary-700 shadow-sm'
              : 'text-gray-600 hover:text-gray-900'
          }`}
        >
          {tab.icon && <tab.icon size={18} />}
          {tab.label}
        </button>
      ))}
    </div>
  );
}

export default TabNavigation;
