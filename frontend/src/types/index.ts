// Business Entity Types
export interface Project {
  id: string
  name: string
  company_name?: string
  industry?: string
  target_audience?: string
  value_proposition?: string
  tone?: string
  pain_points?: string[]
  solutions?: string[]
  tags?: string[]
  created_at: string
  updated_at: string
}

export interface Executive {
  id: string
  project_id: string
  name: string
  title?: string
  company?: string
  linkedin_url?: string
  biography?: string
  topics?: string[]
  writing_style?: string
  tone?: string
  vocabulary_complexity?: string
  sentence_structure?: string
  paragraph_organization?: string
  voice_file_url?: string | null
  scraped_data?: Record<string, any>
  scraping_status?: 'pending' | 'in_progress' | 'completed' | 'failed'
  scraping_error?: string | null
  scraping_started_at?: string | null
  scraping_completed_at?: string | null
  created_at: string
  updated_at: string
}

export interface Content {
  id: string
  project_id: string
  executive_id: string
  topic: string
  hook: string
  body: string
  cta: string
  platform: Platform
  content_type: ContentType
  status: ContentStatus
  metrics?: ContentMetrics
  scheduled_for?: string | null
  published_at?: string | null
  created_at: string
  updated_at: string
}

export interface SamplePost {
  id: string
  executive_id: string
  content: string
  platform?: Platform
  tags?: string[]
  metadata?: Record<string, any>
  created_at: string
  updated_at: string
}

export interface VoiceAnalysis {
  executive_id: string
  analysis: {
    topics: string[]
    writing_style: string
    tone: string
    vocabulary_complexity: string
    sentence_structure: string
    paragraph_organization: string
  }
  sample_posts: SamplePost[]
}

// Enums
export type Platform = 'linkedin' | 'twitter' | 'blog' | 'medium' | 'instagram'
export type ContentType = 'post' | 'article' | 'thread' | 'story'
export type ContentStatus = 'draft' | 'scheduled' | 'published' | 'archived'

// API Types
export interface ContentMetrics {
  views?: number
  likes?: number
  comments?: number
  shares?: number
  engagement_rate?: number
}

export interface GenerationRequest {
  project_id: string
  executive_id: string
  topic: string
  platform: Platform
  content_type?: ContentType
  tone?: string
  length?: 'short' | 'medium' | 'long'
  include_hashtags?: boolean
  include_emojis?: boolean
}

export interface GenerationResponse {
  content: Content
  generation_time: number
  tokens_used?: number
}

export interface ApiError {
  message: string
  code?: string
  details?: Record<string, any>
}

export interface ApiResponse<T = any> {
  data?: T
  error?: ApiError
  status: number
}

// Store Types
export interface AppStore {
  // State
  projects: Project[]
  selectedProject: Project | null
  selectedExecutive: Executive | null
  executives: Executive[]
  contents: Content[]
  generatingContent: boolean
  
  // Actions
  setProjects: (projects: Project[]) => void
  addProject: (project: Project) => void
  updateProject: (project: Project) => void
  deleteProject: (id: string) => void
  selectProject: (project: Project | null) => void
  
  setExecutives: (executives: Executive[]) => void
  addExecutive: (executive: Executive) => void
  updateExecutive: (executive: Executive) => void
  deleteExecutive: (id: string) => void
  selectExecutive: (executive: Executive | null) => void
  
  setContents: (contents: Content[]) => void
  addContent: (content: Content) => void
  updateContent: (content: Content) => void
  deleteContent: (id: string) => void
  
  setGeneratingContent: (generating: boolean) => void
}

// Form Types
export interface ProjectFormData {
  name: string
  company_name?: string
  industry?: string
  target_audience?: string
  value_proposition?: string
  tone?: string
  pain_points?: string[]
  solutions?: string[]
  tags?: string[]
}

export interface ExecutiveFormData {
  name: string
  title?: string
  company?: string
  linkedin_url?: string
  biography?: string
  topics?: string[]
}

export interface ContentFormData {
  topic: string
  platform: Platform
  content_type?: ContentType
  tone?: string
  length?: 'short' | 'medium' | 'long'
  include_hashtags?: boolean
  include_emojis?: boolean
  schedule_date?: string
  schedule_time?: string
}

// Utility Types
export type LoadingState = 'idle' | 'loading' | 'success' | 'error'

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  per_page: number
  has_more: boolean
}

export interface FilterOptions {
  search?: string
  status?: ContentStatus | ContentStatus[]
  platform?: Platform | Platform[]
  date_from?: string
  date_to?: string
  executive_id?: string
  project_id?: string
}
