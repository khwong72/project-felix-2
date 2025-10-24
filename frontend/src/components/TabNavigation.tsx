import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { LucideIcon } from 'lucide-react'

interface Tab {
  id: string
  label: string
  icon?: LucideIcon
}

interface TabNavigationProps {
  tabs: Tab[]
  activeTab: string
  onTabChange: (value: string) => void
}

/**
 * TabNavigation component using shadcn/ui Tabs
 * Provides keyboard navigation and better accessibility
 * Maintains the same API as the original JSX component for backward compatibility
 */
export function TabNavigation({ tabs, activeTab, onTabChange }: TabNavigationProps) {
  // Proof that the shadcn version is being used
  console.log('🎯 USING SHADCN TABS COMPONENT - TypeScript Version');
  
  return (
    <Tabs value={activeTab} onValueChange={onTabChange} className="w-full" data-shadcn-tabs="true">
      <TabsList className="grid w-full h-auto p-1 bg-gradient-to-r from-gray-100 to-gray-50 rounded-lg border border-gray-200" style={{ gridTemplateColumns: `repeat(${tabs.length}, minmax(0, 1fr))` }}>
        {tabs.map((tab) => (
          <TabsTrigger 
            key={tab.id} 
            value={tab.id}
            className="flex items-center justify-center gap-2 px-4 py-2.5 text-sm font-medium transition-all data-[state=active]:bg-white data-[state=active]:text-blue-600 data-[state=active]:shadow-md data-[state=active]:border data-[state=active]:border-blue-200 rounded-md"
          >
            {tab.icon && <tab.icon size={18} />}
            <span>{tab.label}</span>
            {activeTab === tab.id && <span className="ml-1 text-xs">✓</span>}
          </TabsTrigger>
        ))}
      </TabsList>
    </Tabs>
  )
}

// Default export for backward compatibility with existing JSX imports
export default TabNavigation
