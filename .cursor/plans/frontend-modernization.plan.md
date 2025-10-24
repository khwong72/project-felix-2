<!-- 3689cc2a-753b-4590-aa03-b00b22914dd0 beb8e0c4-1cd3-4f2a-9fa3-3d5c1c542396 -->
# Frontend Modernization Plan for Flywheel

## Current State Analysis

The frontend currently has:

- **Tech Stack**: React 19 + Vite + JavaScript/JSX + Tailwind CSS
- **State Management**: Zustand (good choice, will keep)
- **UI Issues**: 
  - Heavy purple/pink gradients throughout
  - Inconsistent inline Tailwind classes
  - No component library or design system
  - Large monolithic components (300+ lines)
  - Basic form controls without proper UX

## Phase 0: Safe Setup Without Breaking Existing App

### 0.1 Parallel Development Strategy

- Keep ALL existing `.jsx` components untouched and working
- Create new TypeScript components in parallel folders (e.g., `components-new/`)
- Only replace old components after new ones are fully tested
- Maintain ability to rollback at any point

### 0.2 Backup & Version Control

- Create a `frontend-stable` branch before any changes
- Document all existing component APIs and props
- Take screenshots/recordings of current functionality for reference

## Phase 1: Non-Breaking TypeScript & shadcn Setup

### 1.1 TypeScript Configuration (Non-Invasive)

- Add TypeScript to existing project with `allowJs: true`
- Configure tsconfig.json to work alongside existing JSX
- Install TypeScript dependencies without touching existing code
- Set up path aliases that don't conflict with existing imports
- Keep all existing components working as-is

### 1.2 shadcn/ui Installation (Isolated)

- Install shadcn/ui in a separate `ui/` folder
- Don't modify ANY existing components yet
- Test shadcn components in isolation first
- Create a playground/demo page to test new components

### 1.2 Type Definitions

- Create comprehensive types for:
  - API responses and requests
  - Store state shape
  - Component props
  - Business entities (Project, Executive, Content, etc.)

## Phase 2: Design System & shadcn/ui Integration

### 2.1 shadcn/ui Setup

- Install and configure shadcn/ui with Tailwind
- Set up components.json configuration
- Install essential shadcn components:
  - Button, Card, Dialog, Form, Input, Select
  - Tabs, Toast, Tooltip, Skeleton
  - Command (for search/command palette)
  - DataTable (for better data display)

### 2.2 Color Scheme - shadcn Neutral Defaults

Adopt shadcn's neutral color palette for consistency and professionalism:

- **Base Colors**: Use shadcn's default Neutral/Slate color system
- **Background**: Default white (hsl(0 0% 100%)) and subtle neutral grays
- **Foreground**: Default neutral-950 for text
- **Borders**: Neutral-200 for subtle borders
- **Accent**: Keep shadcn's default accent color for interactive elements
- **No custom gradients**: Remove all purple/pink gradients in favor of solid, clean colors

### 2.3 Design Tokens

- Consistent spacing scale
- Typography system with proper hierarchy
- Border radius standards
- Shadow system for depth

## Phase 3: Component Architecture Refactoring

### 3.1 Component Breakdown

Split large components into smaller, focused units:

- **ContentDisplay.jsx** (330 lines) → Multiple components:
  - ContentViewer, ContentEditor, ContentMetrics, PublishDialog
- **ProjectList.jsx** (258 lines) → ProjectCard, ProjectGrid, CreateProjectDialog
- **ExecutiveList.jsx** (293 lines) → ExecutiveCard, ExecutiveGrid, ScrapingIndicator

### 3.2 Custom Hooks

Extract business logic into custom hooks:

- `useProjects()` - Project CRUD operations
- `useExecutives()` - Executive management
- `useContentGeneration()` - Content generation logic
- `useApiCall()` - Generic API call wrapper with loading/error states

### 3.3 Component Library Structure

```
src/
├── components/
│   ├── ui/           # shadcn components
│   ├── layouts/      # Page layouts
│   ├── features/     # Feature-specific components
│   └── common/       # Shared components
├── hooks/            # Custom React hooks
├── lib/              # Utilities and helpers
└── types/            # TypeScript type definitions
```

## Phase 4: UX/UI Improvements

### 4.1 Layout Enhancements

- Replace current 3-column grid with responsive sidebar layout
- Implement collapsible navigation
- Add breadcrumbs for better navigation context
- Floating action buttons for primary actions

### 4.2 Form Experience

- React Hook Form integration for better form handling
- Zod for schema validation
- Inline validation with helpful error messages
- Auto-save for drafts
- Better loading states with skeleton screens

### 4.3 Data Display

- Virtual scrolling for long lists
- Search and filter capabilities
- Sortable tables with shadcn DataTable
- Empty states with actionable CTAs
- Pagination for large datasets

### 4.4 Micro-interactions

- Smooth transitions using Framer Motion
- Hover effects on interactive elements
- Loading skeletons instead of spinners
- Success animations for completed actions
- Optimistic UI updates

## Phase 5: Performance & Quality

### 5.1 Code Splitting

- Lazy load routes and heavy components
- Implement React.Suspense boundaries
- Dynamic imports for modals and dialogs

### 5.2 State Management Optimization

- Persist user preferences with Zustand persist
- Implement optimistic updates
- Add undo/redo functionality for content editing

### 5.3 Accessibility

- ARIA labels and roles
- Keyboard navigation support
- Focus management
- Screen reader compatibility
- Color contrast compliance

### 5.4 Error Handling

- Error boundaries for graceful failures
- Toast notifications for user feedback
- Retry mechanisms for failed API calls
- Offline mode detection

## Phase 6: Developer Experience

### 6.1 Development Tools

- Storybook for component documentation
- ESLint with strict rules
- Prettier for consistent formatting
- Husky for pre-commit hooks

### 6.2 Testing Setup

- Vitest for unit tests
- React Testing Library for component tests
- Playwright for E2E tests
- MSW for API mocking

## Implementation Priority

1. **High Priority** (Week 1):

   - TypeScript migration
   - shadcn/ui setup
   - Core component refactoring (ContentForm, ContentDisplay)
   - New color scheme implementation

2. **Medium Priority** (Week 2):

   - Form improvements with React Hook Form
   - Component splitting
   - Custom hooks extraction
   - Loading states and skeletons

3. **Lower Priority** (Week 3+):

   - Animations and micro-interactions
   - Advanced features (command palette, keyboard shortcuts)
   - Testing setup
   - Documentation

## Key Files to Modify

- **All `.jsx` files** → Convert to `.tsx` with proper types
- **tailwind.config.js** → Update with new color scheme
- **package.json** → Add TypeScript, shadcn/ui dependencies
- **src/App.jsx** → Restructure with new layout system
- **src/components/*/** → Refactor all components
- **src/services/api.js** → Convert to TypeScript with typed responses

This modernization will transform the application into a professional, maintainable, and user-friendly platform with improved developer experience and significantly better UI/UX.

### To-dos

- [x] ✅ Create frontend-stable branch and document current component APIs, take screenshots of current UI for reference
- [ ] Add TypeScript to project with allowJs:true, configure tsconfig.json to work alongside existing JSX files
- [ ] Create comprehensive type definitions in src/types/ for API responses, store state, and business entities
- [ ] Install shadcn/ui CLI and configure with components.json, ensuring ui/ folder doesn't conflict with existing code
- [ ] Install core shadcn components (button, card, dialog, form, input, select, tabs, sidebar-07, skeleton)
- [x] ✅ Update tailwind.config.js to use shadcn neutral color palette, removing purple/pink gradients
- [ ] Create a /playground route to test new shadcn components without affecting existing pages
- [ ] Create src/components-new/ folder structure with ui/, layouts/, features/, and common/ subdirectories
- [ ] Create new TypeScript version of ProjectList in components-new/ with shadcn Card components, keeping original intact
- [ ] Create new TypeScript version of ExecutiveList in components-new/ using shadcn components
- [ ] Create new TypeScript version of ContentForm with React Hook Form and shadcn form components
- [ ] Install react-hook-form, @hookform/resolvers, and zod for form validation
- [ ] Implement new responsive layout using shadcn sidebar-07 component in components-new/layouts/
- [ ] Extract business logic into custom hooks (useProjects, useExecutives, useContentGeneration) in src/hooks/
- [ ] Create environment variable or feature flag to switch between old and new components for A/B testing
- [ ] Thoroughly test all new components in playground and ensure feature parity with existing ones
- [ ] Gradually replace old components with new ones, one at a time, with ability to rollback
- [ ] Implement loading skeleton screens using shadcn Skeleton component for better UX
- [ ] Add React error boundaries to gracefully handle component failures
- [ ] After all components are migrated and stable, remove old JSX components and components/ folder
- [ ] Configure Storybook for component documentation and isolated testing (optional)