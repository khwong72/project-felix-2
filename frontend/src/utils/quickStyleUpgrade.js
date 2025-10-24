// Quick style upgrades for existing components
// Apply these class changes to get immediate visual improvements

export const styleUpgrades = {
  // ProjectList.jsx improvements
  projectCard: {
    old: 'bg-gray-50 rounded-xl p-4 hover:shadow-md transition-all cursor-pointer',
    new: 'bg-white rounded-lg border border-gray-200 p-4 shadow-sm hover:shadow-md transition-all cursor-pointer hover:border-gray-300'
  },
  
  // Buttons
  primaryButton: {
    old: 'bg-purple-600 hover:bg-purple-700 text-white px-4 py-2 rounded-lg',
    new: 'bg-gray-900 hover:bg-gray-800 text-white px-4 py-2 rounded-md shadow-sm transition-colors font-medium text-sm'
  },
  
  secondaryButton: {
    old: 'border border-gray-300 hover:bg-gray-50 px-4 py-2 rounded-lg',
    new: 'border border-gray-200 bg-white hover:bg-gray-50 px-4 py-2 rounded-md shadow-sm transition-colors font-medium text-sm'
  },
  
  // Inputs
  textInput: {
    old: 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2',
    new: 'w-full px-3 py-2 border border-gray-200 rounded-md focus:outline-none focus:ring-2 focus:ring-gray-950 focus:ring-offset-2 text-sm'
  },
  
  // Cards
  contentCard: {
    old: 'bg-white/80 backdrop-blur-sm rounded-2xl shadow-lg border border-gray-200',
    new: 'bg-white rounded-lg border border-gray-200 shadow-sm'
  },
  
  // Sections
  sectionContainer: {
    old: 'bg-white/80 backdrop-blur-sm rounded-2xl shadow-lg border border-gray-200 p-6',
    new: 'bg-white rounded-lg border border-gray-200 shadow-sm p-6'
  }
};

// How to apply:
// 1. Find className="old classes"
// 2. Replace with className="new classes"
// 3. Test that functionality still works
