# Improvements

## ✅ Completed

### Delete Post Functionality (Oct 2025)
- **Issue**: No way to delete posts from calendar when buffer was full (7/7 posts)
- **Impact**: Users couldn't force new content generation
- **Solution**: Added delete button (🗑️) to each post card with confirmation dialog
- **Implementation**: Fixed UUID → int type mismatch in backend endpoints
- **Docs**: See `Backend.md` for full implementation details

⸻

## Improvements Needed

## Calendar Date Matching - Clarity Issue
- **Current Behavior**: Posts are backdated to match the news publication date (e.g., news from Oct 17 → post dated Oct 17)
- **Problem**: UI doesn't explain this - "Content Calendar" and "Check News & Generate" sound like future scheduling
- **Fix Needed**: Add UI text explaining "Posts are dated to match when the news was published" or rename to "Historical News Posts" to clarify intent
