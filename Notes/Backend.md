# Backend Implementation Notes

This document tracks backend features, bug fixes, and implementation details.

⸻

## Delete Generated Post Feature

**Date:** October 2025  
**Issue:** Users couldn't delete posts from the calendar to make room for new content generation  
**Solution:** Added delete functionality with proper type handling

### Problem Discovery

When clicking "Check News & Generate" with a full 7-day buffer (7/7 posts), the system skips generation entirely to save API costs. Users needed a way to delete old posts to force new generation.

Initial implementation failed with type mismatch error:
```
Input should be a valid UUID, invalid length: expected length 32 for simple format, found 2
Input: '49'
```

**Root Cause:** Post IDs in database are `integers`, but backend endpoints were expecting `UUID` type.

### Backend Fix

**File:** `backend/app/api/posts.py`

Changed 3 endpoints from `UUID` to `int` parameter type:

#### 1. Delete Post Endpoint

```python
@router.delete(
    "/{post_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def delete_post(
    post_id: int  # Changed from UUID
) -> None:
    """
    Delete a generated post.

    Args:
        post_id: Integer ID of the post
    """
    try:
        supabase = get_supabase()

        # Verify post exists
        check_result = supabase.table("generated_posts")\
            .select("id")\
            .eq("id", post_id)  # Removed str() conversion
            .execute()

        if not check_result.data or len(check_result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )

        # Delete post
        result = supabase.table("generated_posts")\
            .delete()\
            .eq("id", post_id)  # Removed str() conversion
            .execute()

        if not result.data or len(result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )

        logger.info(
            f"Deleted post",
            extra={"post_id": post_id}  # Removed str() conversion
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting post: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete post"
        )
```

#### 2. Get Post Endpoint

```python
async def get_post(
    post_id: int  # Changed from UUID
) -> GeneratedPostResponse:
    # ... removed str(post_id) conversions
    .eq("id", post_id)
```

#### 3. Update Post Endpoint

```python
async def update_post(
    post_id: int,  # Changed from UUID
    post_update: GeneratedPostUpdate
) -> GeneratedPostResponse:
    # ... removed str(post_id) conversions
    .eq("id", post_id)
```

### Frontend Implementation

#### 1. API Service

**File:** `frontend/src/services/api.js`

Added delete method:

```javascript
// Delete a generated post
deleteGeneratedPost: async (postId) => {
  await api.delete(`/api/posts/${postId}`);
  // 204 NO CONTENT means success with no body
},
```

#### 2. Component Handler

**File:** `frontend/src/components/PostCalendar.jsx`

Added delete handler with confirmation:

```javascript
const handleDeletePost = async (postId, postTopic) => {
  // Confirm deletion
  if (!window.confirm(`Delete this post?\n\nTopic: ${postTopic}`)) {
    return;
  }

  try {
    await apiService.deleteGeneratedPost(postId);
    toast.success('Post deleted successfully');
    
    // Reload calendar to show updated posts
    await loadCalendar();
  } catch (error) {
    toast.error('Failed to delete post');
    console.error('Failed to delete post:', error);
  }
};
```

#### 3. UI Elements

**File:** `frontend/src/components/PostCalendar.jsx`

Added Trash2 icon import:
```javascript
import { Calendar, Loader2, ChevronLeft, ChevronRight, RefreshCw, ChevronDown, ChevronUp, Trash2 } from 'lucide-react';
```

Added delete button to post cards (both LinkedIn and Twitter):

```javascript
<div className="flex items-center gap-1">
  <button
    onClick={() => handleDeletePost(post.id, post.topic)}
    className="flex items-center gap-1 text-xs text-red-600 hover:text-red-800 hover:bg-red-100 px-2 py-1 rounded transition-colors"
    title="Delete post"
  >
    <Trash2 size={12} />
  </button>
  <button
    onClick={() => togglePostExpand(post.id)}
    className="flex items-center gap-1 text-xs text-blue-600 hover:text-blue-800 hover:bg-blue-100 px-2 py-1 rounded transition-colors"
  >
    {/* Show more/less toggle */}
  </button>
</div>
```

### User Flow

1. User clicks red trash icon (🗑️) on any post
2. Browser confirmation dialog shows: "Delete this post?\n\nTopic: {post.topic}"
3. On confirmation:
   - DELETE request sent to `/api/posts/{post_id}`
   - Backend deletes post from database
   - Returns 204 NO CONTENT on success
4. Frontend shows success toast notification
5. Calendar automatically reloads to show updated state

### Testing

**Scenario 1: Delete from full buffer**
```
Initial state: 7/7 posts (buffer full)
Action: Delete 3 posts
Result: 4/7 posts remaining
Action: Click "Check News & Generate"
Result: System generates 3 new posts to fill gap
```

**Scenario 2: Delete specific outdated content**
```
Action: Delete post with old/irrelevant topic
Result: Post removed from calendar
Benefit: Opens slot for fresh, current content
```

### Key Learnings

1. **Type Consistency:** Always verify parameter types match between API contract and database schema
2. **Confirmation UX:** Browser confirm() provides simple but effective safeguard against accidental deletions
3. **Optimistic Updates:** Reload calendar after delete to ensure UI reflects database state
4. **Error Handling:** Graceful fallback with toast notifications for failed operations

### Related Files

- `backend/app/api/posts.py` - API endpoints
- `backend/app/models/schemas.py` - Data models (Post ID is `int`)
- `frontend/src/services/api.js` - API service
- `frontend/src/components/PostCalendar.jsx` - Calendar UI

### Future Improvements

1. **Batch Delete:** Allow selecting multiple posts for deletion
2. **Undo Function:** Add undo capability within X seconds
3. **Archive Instead:** Soft delete by archiving rather than hard delete
4. **Confirmation Modal:** Replace browser confirm() with custom modal UI
5. **Delete Analytics:** Track which posts get deleted most often to improve generation quality

⸻




