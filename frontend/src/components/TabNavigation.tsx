import React from 'react'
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
  return (
    <Tabs value={activeTab} onValueChange={onTabChange} className="w-full">
      <TabsList className="grid w-full h-auto p-1 bg-gray-100" style={{ gridTemplateColumns: `repeat(${tabs.length}, minmax(0, 1fr))` }}>
        {tabs.map((tab) => (
          <TabsTrigger 
            key={tab.id} 
            value={tab.id}
            className="flex items-center justify-center gap-2 px-4 py-2.5 text-sm font-medium data-[state=active]:bg-white data-[state=active]:text-primary-700 data-[state=active]:shadow-sm"
          >
            {tab.icon && <tab.icon size={18} />}
            {tab.label}
          </TabsTrigger>
        ))}
      </TabsList>
    </Tabs>
  )
}

// Default export for backward compatibility with existing JSX imports
export default TabNavigation
