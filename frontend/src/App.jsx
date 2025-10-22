import { useState } from 'react';
import { Toaster } from 'react-hot-toast';
import { Sparkles, Wand2, Calendar } from 'lucide-react';
import useStore from './store/useStore';
import ProjectList from './components/ProjectList';
import ExecutiveList from './components/ExecutiveList';
import VoiceTraining from './components/VoiceTraining';
import ContentForm from './components/ContentForm';
import ContentDisplay from './components/ContentDisplay';
import PostCalendar from './components/PostCalendar';
import TabNavigation from './components/TabNavigation';
import TagsEditor from './components/TagsEditor';

function App() {
  const { selectedProject, selectedExecutive, updateProject } = useStore();
  const [activeTab, setActiveTab] = useState('generate');

  const handleProjectUpdate = (updatedProject) => {
    updateProject(updatedProject);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 via-purple-50/30 to-indigo-50/30">
      <Toaster position="top-right" />

      {/* Header */}
      <header className="bg-white/80 backdrop-blur-lg border-b border-gray-200 sticky top-0 z-40 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-gradient-to-br from-purple-600 to-indigo-600 rounded-xl shadow-lg">
              <Sparkles className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold bg-gradient-to-r from-purple-600 to-indigo-600 bg-clip-text text-transparent">
                Flywheel
              </h1>
              <p className="text-xs text-gray-500">AI Content Generation</p>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Left Column - Projects & Executives */}
          <div className="lg:col-span-3 space-y-6">
            <div className="bg-white/80 backdrop-blur-sm rounded-2xl shadow-lg border border-gray-200">
              <ProjectList />
            </div>

            {selectedProject && (
              <>
                <div className="bg-white/80 backdrop-blur-sm rounded-2xl shadow-lg border border-gray-200 p-4">
                  <TagsEditor project={selectedProject} onUpdate={handleProjectUpdate} />
                </div>

                <div className="bg-white/80 backdrop-blur-sm rounded-2xl shadow-lg border border-gray-200">
                  <ExecutiveList />
                </div>
              </>
            )}
          </div>

          {/* Middle Left - Voice Training */}
          <div className="lg:col-span-3">
            {selectedExecutive && (
              <div className="bg-white/80 backdrop-blur-sm rounded-2xl shadow-lg border border-gray-200">
                <VoiceTraining />
              </div>
            )}
          </div>

          {/* Right Section - Tabbed Content (Generate or Calendar) */}
          <div className="lg:col-span-6">
            {selectedExecutive && (
              <div className="bg-white/80 backdrop-blur-sm rounded-2xl shadow-lg border border-gray-200 p-6">
                <TabNavigation
                  tabs={[
                    { id: 'generate', label: 'Generate Content', icon: Wand2 },
                    { id: 'calendar', label: 'Calendar', icon: Calendar },
                  ]}
                  activeTab={activeTab}
                  onTabChange={setActiveTab}
                />

                {activeTab === 'generate' && (
                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                    <div className="bg-white rounded-xl">
                      <ContentForm />
                    </div>
                    <div className="bg-white rounded-xl">
                      <ContentDisplay />
                    </div>
                  </div>
                )}

                {activeTab === 'calendar' && (
                  <div className="bg-white rounded-xl">
                    <PostCalendar />
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
