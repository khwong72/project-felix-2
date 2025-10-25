import { useState, useEffect } from 'react';
import { Toaster } from 'react-hot-toast';
import toast from 'react-hot-toast';
import { Sparkles, Wand2, Calendar, Building2, Tag, Users, Plus, ChevronDown, ChevronRight, Settings } from 'lucide-react';
import { Button } from '@/components/ui/button';
import useStore from './store/useStore';
import { apiService } from './services/api';
import ProjectList from './components/ProjectList';
import ExecutiveList from './components/ExecutiveList';
import VoiceTraining from './components/VoiceTraining';
import ContentForm from './components/ContentForm';
import ContentDisplay from './components/ContentDisplay';
import PostCalendar from './components/PostCalendar';
import Modal from './components/Modal';
import QuickOnboard from './components/QuickOnboard';
import {
  Sidebar,
  SidebarContent,
  SidebarGroup,
  SidebarGroupLabel,
  SidebarHeader,
  SidebarInset,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  SidebarMenuSub,
  SidebarMenuSubButton,
  SidebarMenuSubItem,
  SidebarProvider,
  SidebarTrigger
} from '@/components/ui/sidebar';
import { Separator } from '@/components/ui/separator';
// Feature flag to test new TypeScript components
const USE_NEW_COMPONENTS = import.meta.env.VITE_USE_NEW_COMPONENTS === 'true';

// Import both old and new versions
import TabNavigationJSX from './components/TabNavigation';
import TabNavigationTSX from './components/TabNavigation.tsx';
import TagsEditor from './components/TagsEditor';

// Use the appropriate version based on feature flag
const TabNavigation = USE_NEW_COMPONENTS ? TabNavigationTSX : TabNavigationJSX;

function App() {
  const { 
    projects, 
    executives, 
    selectedProject, 
    selectedExecutive, 
    setProjects, 
    setExecutives, 
    selectProject, 
    selectExecutive, 
    updateProject 
  } = useStore();
  
  const [activeTab, setActiveTab] = useState('generate');
  const [expandedProject, setExpandedProject] = useState(null);
  const [expandedSections, setExpandedSections] = useState({
    tags: false,
    executives: false
  });
  const [showProjectModal, setShowProjectModal] = useState(false);
  const [showQuickOnboard, setShowQuickOnboard] = useState(false);
  const [showExecutiveModal, setShowExecutiveModal] = useState(false);
  const [showTagsModal, setShowTagsModal] = useState(false);
  const [creating, setCreating] = useState(false);
  const [newProject, setNewProject] = useState({ name: '', industry: '', content_goals: '' });

  const handleProjectUpdate = (updatedProject) => {
    updateProject(updatedProject);
  };

  const toggleProjectExpansion = (project) => {
    if (expandedProject?.id === project.id) {
      setExpandedProject(null);
      setExpandedSections({ tags: false, executives: false });
    } else {
      setExpandedProject(project);
      selectProject(project);
      setExpandedSections({ tags: true, executives: true });
    }
  };

  const toggleSection = (section) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section]
    }));
  };

  useEffect(() => {
    loadProjects();
  }, []);

  useEffect(() => {
    if (selectedProject) {
      loadExecutives();
    }
  }, [selectedProject]);

  const loadProjects = async () => {
    try {
      const data = await apiService.getProjects();
      setProjects(data);
    } catch (error) {
      console.error('Failed to load projects:', error);
    }
  };

  const loadExecutives = async () => {
    try {
      const data = await apiService.getExecutivesByProject(selectedProject.id);
      setExecutives(data);
    } catch (error) {
      console.error('Failed to load executives:', error);
      setExecutives([]);
    }
  };

  const handleCreateProject = async (e) => {
    e.preventDefault();
    setCreating(true);
    try {
      const created = await apiService.createProject(newProject);
      setProjects([...projects, created]);
      selectProject(created);
      setExpandedProject(created);
      setExpandedSections({ tags: true, executives: true });
      setNewProject({ name: '', industry: '', content_goals: '' });
      setShowProjectModal(false);
      toast.success('Project created successfully!');
    } catch (error) {
      toast.error('Failed to create project');
      console.error('Failed to create project:', error);
    } finally {
      setCreating(false);
    }
  };

  return (
    <SidebarProvider>
      <Toaster position="top-right" />
      
      {/* Sidebar */}
      <Sidebar className="bg-gray-50">
        <SidebarHeader>
          <div className="flex items-center gap-3 px-4 py-4">
            <div className="p-2 bg-gray-900 rounded-md">
              <Sparkles className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-gray-900">
                Flywheel
              </h1>
              <p className="text-xs text-gray-500">AI Content Generation</p>
            </div>
          </div>
        </SidebarHeader>
        
        <SidebarContent className="bg-gray-50">
          <SidebarGroup>
            <SidebarGroupLabel>Projects</SidebarGroupLabel>
            <SidebarMenu>
              {projects.map((project) => (
                <SidebarMenuItem key={project.id}>
                  <SidebarMenuButton
                    onClick={() => toggleProjectExpansion(project)}
                    data-active={selectedProject?.id === project.id}
                  >
                    <Building2 />
                    <span>{project.name}</span>
                    {expandedProject?.id === project.id ? (
                      <ChevronDown className="ml-auto" size={16} />
                    ) : (
                      <ChevronRight className="ml-auto" size={16} />
                    )}
                  </SidebarMenuButton>

                  {expandedProject?.id === project.id && (
                    <SidebarMenuSub>
                      {/* Tags Section */}
                      <SidebarMenuSubItem className="relative">
                        <SidebarMenuSubButton
                          onClick={() => toggleSection('tags')}
                          className="pr-8"
                        >
                          <Tag size={14} />
                          <span>Tags</span>
                          {expandedSections.tags ? (
                            <ChevronDown size={12} className="ml-auto" />
                          ) : (
                            <ChevronRight size={12} className="ml-auto" />
                          )}
                        </SidebarMenuSubButton>
                        <div className="absolute right-6 top-1/2 -translate-y-1/2 bg-gray-100 text-gray-700 rounded px-1.5 py-0.5 text-xs font-medium">
                          {project.tags?.length || 0}
                        </div>
                      </SidebarMenuSubItem>

                      {/* Individual Tags */}
                      {expandedSections.tags && project.tags && (
                        <>
                          {project.tags.slice(0, 5).map((tag, index) => (
                            <SidebarMenuSubItem key={index} className="ml-6">
                              <SidebarMenuSubButton className="text-xs text-gray-600 py-2 px-2">
                                <div className="w-1.5 h-1.5 rounded-full bg-gray-400 shrink-0" />
                                <span className="truncate ml-2">{tag}</span>
                              </SidebarMenuSubButton>
                            </SidebarMenuSubItem>
                          ))}
                          {project.tags.length > 5 && (
                            <SidebarMenuSubItem className="ml-6">
                              <SidebarMenuSubButton className="text-xs text-gray-500 py-2 px-2">
                                <div className="w-1.5 h-1.5 rounded-full bg-gray-300 shrink-0" />
                                <span className="ml-2">+{project.tags.length - 5} more</span>
                              </SidebarMenuSubButton>
                            </SidebarMenuSubItem>
                          )}
                          <SidebarMenuSubItem className="ml-6">
                            <SidebarMenuSubButton 
                              className="text-xs text-blue-600 hover:text-blue-700 py-2 px-2"
                              onClick={() => setShowTagsModal(true)}
                            >
                              <Settings size={12} className="shrink-0" />
                              <span className="ml-2">Edit Tags</span>
                            </SidebarMenuSubButton>
                          </SidebarMenuSubItem>
                        </>
                      )}

                      {/* Executives Section */}
                      <SidebarMenuSubItem className="relative">
                        <SidebarMenuSubButton
                          onClick={() => toggleSection('executives')}
                          className="pr-8"
                        >
                          <Users size={14} />
                          <span>Executives</span>
                          {expandedSections.executives ? (
                            <ChevronDown size={12} className="ml-auto" />
                          ) : (
                            <ChevronRight size={12} className="ml-auto" />
                          )}
                        </SidebarMenuSubButton>
                        <div className="absolute right-6 top-1/2 -translate-y-1/2 bg-gray-100 text-gray-700 rounded px-1.5 py-0.5 text-xs font-medium">
                          {executives.filter(e => e.project_id === project.id).length}
                        </div>
                      </SidebarMenuSubItem>

                      {/* Executives Content */}
                      {expandedSections.executives && (
                        <>
                          {executives
                            .filter(e => e.project_id === project.id)
                            .map((executive) => (
                              <SidebarMenuSubItem key={executive.id} className="ml-6">
                                <SidebarMenuSubButton
                                  onClick={() => selectExecutive(executive)}
                                  data-active={selectedExecutive?.id === executive.id}
                                  className="flex items-start gap-3 py-3 px-2 h-auto"
                                >
                                  <div className="w-2 h-2 rounded-full bg-green-500 shrink-0 mt-1.5" />
                                  <div className="flex-1 min-w-0 text-left space-y-1">
                                    <div className="text-sm font-medium text-gray-900 leading-tight">
                                      {executive.name}
                                    </div>
                                    <div className="text-xs text-gray-600 leading-relaxed pb-0.5">
                                      {executive.title}
                                    </div>
                                  </div>
                                </SidebarMenuSubButton>
                              </SidebarMenuSubItem>
                            ))}
                          
                          {/* Add New Executive */}
                          <SidebarMenuSubItem className="ml-6">
                            <SidebarMenuSubButton 
                              className="text-gray-500 hover:text-gray-700 py-2 px-2"
                              onClick={() => setShowExecutiveModal(true)}
                            >
                              <Plus size={14} className="shrink-0" />
                              <span className="ml-2">Add Executive</span>
                            </SidebarMenuSubButton>
                          </SidebarMenuSubItem>
                        </>
                      )}
                    </SidebarMenuSub>
                  )}
                </SidebarMenuItem>
              ))}

              {/* Quick Onboard - Primary Option */}
              <SidebarMenuItem>
                <SidebarMenuButton 
                  className="bg-gray-900 text-white hover:bg-gray-800 font-semibold"
                  onClick={() => setShowQuickOnboard(true)}
                >
                  <Sparkles />
                  <span>Quick Onboard</span>
                </SidebarMenuButton>
              </SidebarMenuItem>

              {/* Create Manually - Secondary Option */}
              <SidebarMenuItem>
                <SidebarMenuButton 
                  className="text-gray-500 hover:text-gray-700"
                  onClick={() => setShowProjectModal(true)}
                >
                  <Plus />
                  <span>Create Manually</span>
                </SidebarMenuButton>
              </SidebarMenuItem>
            </SidebarMenu>
          </SidebarGroup>
        </SidebarContent>
      </Sidebar>

      {/* Main Content */}
      <SidebarInset>
        <header className="flex h-16 shrink-0 items-center gap-2 border-b px-4 bg-white">
          <SidebarTrigger className="-ml-1" />
          <Separator orientation="vertical" className="mr-2 h-4" />
          <div className="flex items-center gap-3">
            <h2 className="text-lg font-semibold text-gray-900">
              {selectedExecutive ? `Generate Content for ${selectedExecutive.name}` : 'Select an Executive'}
            </h2>
          </div>
        </header>

        <div className="flex flex-1 flex-col gap-4 p-4 bg-gray-50 min-h-screen">
          {selectedExecutive && (
            <div className="grid grid-cols-1 xl:grid-cols-4 gap-6">
              {/* Voice Training - Left Column */}
              <div className="xl:col-span-1">
                <div className="bg-white rounded-lg shadow-sm border border-gray-200">
                  <VoiceTraining />
                </div>
              </div>

              {/* Main Content - Right 3 Columns */}
              <div className="xl:col-span-3">
                <TabNavigation
                  tabs={[
                    { id: 'generate', label: 'Generate Content', icon: Wand2 },
                    { id: 'calendar', label: 'Calendar', icon: Calendar },
                  ]}
                  activeTab={activeTab}
                  onTabChange={setActiveTab}
                />

                <div className="mt-6">
                  {activeTab === 'generate' && (
                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
                        <ContentForm />
                      </div>
                      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
                        <ContentDisplay />
                      </div>
                    </div>
                  )}

                  {activeTab === 'calendar' && (
                    <div className="bg-white rounded-lg shadow-sm border border-gray-200">
                      <PostCalendar />
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}

          {!selectedExecutive && (
            <div className="text-center py-12">
              <div className="inline-flex items-center justify-center w-16 h-16 bg-gray-100 rounded-full mb-4">
                <Wand2 className="text-gray-400" size={32} />
              </div>
              <p className="text-gray-500">Select a project and executive</p>
              <p className="text-sm text-gray-400 mt-1">to start generating content</p>
            </div>
          )}
        </div>
      </SidebarInset>

      {/* Modals */}
      <QuickOnboard
        isOpen={showQuickOnboard}
        onClose={() => setShowQuickOnboard(false)}
        onSuccess={(result) => {
          // Add the new project to the list and select it (like original)
          setProjects([...projects, result.project]);
          selectProject(result.project);
          setShowQuickOnboard(false);
          // Auto-expand the newly created project
          setExpandedProject(result.project);
          setExpandedSections({ tags: true, executives: true });
          loadProjects(); // Refresh to ensure consistency
        }}
      />

      {showExecutiveModal && selectedProject && (
        <Modal isOpen={showExecutiveModal} onClose={() => setShowExecutiveModal(false)} title="Add Executive">
          <ExecutiveList />
        </Modal>
      )}

      {showTagsModal && selectedProject && (
        <Modal isOpen={showTagsModal} onClose={() => setShowTagsModal(false)} title="Edit Tags">
          <TagsEditor project={selectedProject} onUpdate={handleProjectUpdate} />
        </Modal>
      )}

      {showProjectModal && (
        <Modal isOpen={showProjectModal} onClose={() => setShowProjectModal(false)} title="Create Project Manually">
          <form onSubmit={handleCreateProject} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Project Name *
              </label>
              <input
                type="text"
                placeholder="e.g., My Company"
                value={newProject.name}
                onChange={(e) => setNewProject({ ...newProject, name: e.target.value })}
                className="form-input"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Industry
              </label>
              <input
                type="text"
                placeholder="e.g., Technology, Healthcare"
                value={newProject.industry}
                onChange={(e) => setNewProject({ ...newProject, industry: e.target.value })}
                className="form-input"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Content Goals
              </label>
              <textarea
                placeholder="What type of content do you want to create?"
                value={newProject.content_goals}
                onChange={(e) => setNewProject({ ...newProject, content_goals: e.target.value })}
                className="form-textarea"
                rows="3"
              />
            </div>

            <div className="flex gap-3 pt-4">
              <Button
                type="submit"
                disabled={creating}
                className="flex-1"
              >
                {creating ? 'Creating...' : 'Create Project'}
              </Button>
              <Button
                type="button"
                onClick={() => setShowProjectModal(false)}
                variant="outline"
              >
                Cancel
              </Button>
            </div>
          </form>
        </Modal>
      )}
    </SidebarProvider>
  );
}

export default App;
