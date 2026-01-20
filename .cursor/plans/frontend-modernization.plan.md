---
name: Frontend Modernization Plan for Flywheel
overview: ""
todos:
  - id: 9853fa16-4ad1-4759-9820-5beaa45e31f1
    content: Create frontend-stable branch and document current component APIs, take screenshots of current UI for reference
    status: pending
  - id: 4b5c9f2e-4a58-47bd-ab40-aa24f7495ea4
    content: Add TypeScript to project with allowJs:true, configure tsconfig.json to work alongside existing JSX files
    status: pending
  - id: 45a88ad4-d87b-461d-8353-4795c3de51c7
    content: Create comprehensive type definitions in src/types/ for API responses, store state, and business entities
    status: pending
  - id: 9d2207c8-a258-4da3-975a-14ff73dba715
    content: Install shadcn/ui CLI and configure with components.json, ensuring ui/ folder doesn't conflict with existing code
    status: pending
  - id: e7b98001-b203-4ca6-ac28-606fcf9c7b07
    content: Install core shadcn components (button, card, dialog, form, input, select, tabs, sidebar-07, skeleton)
    status: pending
  - id: f847afdc-4334-4a57-b8ef-ccd340e0c7ac
    content: Update tailwind.config.js to use shadcn neutral color palette, removing purple/pink gradients
    status: pending
  - id: c501861d-8161-495a-a136-c2015b9a5fbe
    content: Create a /playground route to test new shadcn components without affecting existing pages
    status: pending
  - id: 219f81e7-55b2-4c60-92e0-53af01da325b
    content: Create src/components-new/ folder structure with ui/, layouts/, features/, and common/ subdirectories
    status: pending
  - id: bfd5f1cb-1e79-4162-9957-b55133a10c82
    content: Create new TypeScript version of ProjectList in components-new/ with shadcn Card components, keeping original intact
    status: pending
  - id: 5fafc96e-b282-470f-b438-000287f6b25a
    content: Create new TypeScript version of ExecutiveList in components-new/ using shadcn components
    status: pending
  - id: d554f9cd-f32b-425f-9b7b-70661c7542a6
    content: Create new TypeScript version of ContentForm with React Hook Form and shadcn form components
    status: pending
  - id: 5cf60cfa-38bf-4b4b-a5ce-ed29109455b9
    content: Install react-hook-form, @hookform/resolvers, and zod for form validation
    status: pending
  - id: 190bb7c7-ca39-40a9-9d3d-8dab69a3a896
    content: Implement new responsive layout using shadcn sidebar-07 component in components-new/layouts/
    status: pending
  - id: 67f0dc5f-6faf-490e-991e-4ff7e0bc3bb3
    content: Extract business logic into custom hooks (useProjects, useExecutives, useContentGeneration) in src/hooks/
    status: pending
  - id: 6c0d7e36-91eb-4ddb-b040-ad6d3675d415
    content: Create environment variable or feature flag to switch between old and new components for A/B testing
    status: pending
  - id: 95c1f8c3-f6d8-49f1-b618-baeb8aae7c99
    content: Thoroughly test all new components in playground and ensure feature parity with existing ones
    status: pending
  - id: f1b5a5cf-f27f-4a44-9e91-013a1100a106
    content: Gradually replace old components with new ones, one at a time, with ability to rollback
    status: pending
  - id: 7b4ac9b9-3541-417d-b8de-90b6c68cc585
    content: Implement loading skeleton screens using shadcn Skeleton component for better UX
    status: pending
  - id: a643ac12-d08a-470c-b5dc-abff93ed0ed6
    content: Add React error boundaries to gracefully handle component failures
    status: pending
  - id: 6d996a18-af40-4126-ae07-f5ba79bc7085
    content: After all components are migrated and stable, remove old JSX components and components/ folder
    status: pending
  - id: af132737-6b73-4a1a-acbd-af103626cc09
    content: Configure Storybook for component documentation and isolated testing (optional)
    status: pending
---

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

## Current Progress Report (October 23, 2024)

### ✅ Completed Tasks

- [x] ✅ Create frontend-stable branch and document current component APIs
- [x] ✅ Add TypeScript to project with allowJs:true, configure tsconfig.json
- [x] ✅ Create comprehensive type definitions in src/types/ for all entities
- [x] ✅ Install and configure shadcn/ui with components.json
- [x] ✅ Install ALL shadcn components (30+ components in ui/ folder)
- [x] ✅ Update tailwind.config.js to use shadcn neutral color palette
- [x] ✅ Install react-hook-form, @hookform/resolvers, and zod
- [x] ✅ Create environment variable feature flag system (VITE_USE_NEW_COMPONENTS)
- [x] ✅ Refactor TabNavigation to TypeScript with shadcn Tabs
- [x] ✅ Set up lib/utils.ts with cn() utility function

### 📊 Progress: ~25% Complete

- Foundation (TypeScript, shadcn, types): ✅ 100%
- Component Migration: 🔄 10% (1 of 10+ components)
- Layout Overhaul: ⏳ 0%
- UX Improvements: ⏳ 0%

---

## 🎯 IMMEDIATE NEXT STEPS (Priority Order)

### Step 1: Create Playground Route 🧪

**Why:** Safe testing environment without breaking production

```typescript
// Create: src/pages/Playground.tsx
// Add route to test new components in isolation
// Include component showcase and testing area
```

**Action:** Create `/playground` route with examples of shadcn components

### Step 2: Convert ContentForm Component 📝 

**Why:** Highest UX impact - where users generate AI content

```typescript
// Current: src/components/ContentForm.jsx (complex form logic)
// New: src/components/ContentForm.tsx
// Use: React Hook Form + Zod + shadcn Form components
```

**Features to add:**

- Form validation with Zod schemas
- Better error messages
- Auto-save drafts
- Loading states while generating

### Step 3: Convert ProjectList Component 📁

**Why:** Core navigation - users interact with this constantly

```typescript
// Current: src/components/ProjectList.jsx (258 lines)
// New: src/components/ProjectList.tsx
// Split into: ProjectCard, ProjectGrid, CreateProjectDialog
```

**Use shadcn:**

- Card component for each project
- Dialog for project creation
- Skeleton for loading states

### Step 4: Extract Custom Hooks 🪝

**Why:** Separate business logic from UI

```typescript
// Create: src/hooks/useProjects.ts
// Create: src/hooks/useExecutives.ts  
// Create: src/hooks/useContentGeneration.ts
```

**Benefits:** Reusable logic, easier testing, cleaner components

### Step 5: Convert ExecutiveList Component 👥

**Why:** Shows AI voice profiles and scraping status

```typescript
// Current: src/components/ExecutiveList.jsx (293 lines)
// New: src/components/ExecutiveList.tsx
// Use: Card, Badge, Progress, Skeleton components
```

---

## 📋 Remaining Tasks (After Immediate Steps)

### Component Conversions

- [ ] ContentDisplay → TypeScript (largest, 330 lines)
- [ ] VoiceTraining → TypeScript (complex AI logic)
- [ ] PostCalendar → TypeScript
- [ ] GeneratingIndicator → TypeScript
- [ ] TagsEditor → TypeScript
- [ ] Modal → Replace with shadcn Dialog
- [ ] PlatformSelector → TypeScript with shadcn Select

### Major Features

- [ ] Implement new layout with shadcn Sidebar component
- [ ] Add Command Palette (Cmd+K) for quick navigation
- [ ] Implement loading skeleton screens throughout
- [ ] Add React error boundaries
- [ ] Create consistent empty states
- [ ] Add toast notifications for all actions

### Final Cleanup

- [ ] Remove old JSX components after migration
- [ ] Remove console.log statements
- [ ] Update all imports to use @ aliases
- [ ] Document component APIs
- [ ] Set up Storybook (optional)

---

## 🚀 Quick Start Commands

```bash
# Frontend dev server (already running on port 5173)
cd frontend && npm run dev

# Enable new components
echo "VITE_USE_NEW_COMPONENTS=true" >> frontend/.env.local

# Test TypeScript compilation
cd frontend && npx tsc --noEmit

# Backend (if needed)
cd backend && uvicorn app.main:app --reload
```

---

## 📈 Success Metrics

- [ ] All components converted to TypeScript
- [ ] 100% keyboard navigable
- [ ] ARIA compliant for screen readers
- [ ] < 3s initial load time
- [ ] Zero console errors/warnings
- [ ] Consistent design system throughout