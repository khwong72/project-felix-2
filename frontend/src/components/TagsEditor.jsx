import { useState, useEffect } from 'react';
import { X, Plus, Tag, Save, Edit2 } from 'lucide-react';
import toast from 'react-hot-toast';
import { apiService } from '../services/api';
import { Button } from '@/components/ui/button';

function TagsEditor({ project, onUpdate }) {
  const [isEditing, setIsEditing] = useState(false);
  const [tags, setTags] = useState(project.tags || []);
  const [newTag, setNewTag] = useState('');
  const [saving, setSaving] = useState(false);

  // Sync tags with project when project changes
  useEffect(() => {
    setTags(project.tags || []);
    setIsEditing(false); // Close edit mode when switching projects
    setNewTag(''); // Clear input field
  }, [project.id]);

  const handleAddTag = () => {
    const trimmedTag = newTag.trim();
    if (!trimmedTag) return;

    if (tags.includes(trimmedTag)) {
      toast.error('Tag already exists');
      return;
    }

    setTags([...tags, trimmedTag]);
    setNewTag('');
  };

  const handleRemoveTag = (tagToRemove) => {
    setTags(tags.filter(tag => tag !== tagToRemove));
  };

  const handleSave = async () => {
    if (tags.length === 0) {
      toast.error('Please add at least one tag');
      return;
    }

    setSaving(true);
    try {
      const updatedProject = await apiService.updateProjectTags(project.id, tags);
      toast.success('Tags updated successfully!');
      setIsEditing(false);

      // Notify parent component
      if (onUpdate) {
        onUpdate(updatedProject);
      }
    } catch (error) {
      toast.error('Failed to update tags');
      console.error('Failed to update tags:', error);
    } finally {
      setSaving(false);
    }
  };

  const handleCancel = () => {
    setTags(project.tags || []);
    setNewTag('');
    setIsEditing(false);
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleAddTag();
    }
  };

  return (
    <div className="bg-white border-2 border-gray-200 rounded-xl p-5 space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Tag className="text-gray-600" size={20} />
          <h3 className="font-semibold text-gray-900">Company Tags</h3>
          <span className="text-xs text-gray-500 bg-gray-100 px-2 py-0.5 rounded-full">
            {tags.length} {tags.length === 1 ? 'tag' : 'tags'}
          </span>
        </div>
        {!isEditing && (
          <Button
            onClick={() => setIsEditing(true)}
            variant="ghost"
            size="sm"
          >
            <Edit2 size={14} />
            Edit
          </Button>
        )}
      </div>

      <p className="text-sm text-gray-600">
        Tags help the AI understand your company's focus areas for generating relevant content.
      </p>

      {/* Display Tags */}
      <div className="flex flex-wrap gap-2">
        {tags.length === 0 ? (
          <div className="text-sm text-gray-400 italic">
            No tags yet. Click "Edit" to add some.
          </div>
        ) : (
          tags.map((tag, index) => (
            <div
              key={index}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium ${
                isEditing
                  ? 'bg-blue-100 text-blue-700 border-2 border-blue-300'
                  : 'bg-gray-100 text-gray-700 border-2 border-gray-300'
              }`}
            >
              <span>{tag}</span>
              {isEditing && (
                <button
                  onClick={() => handleRemoveTag(tag)}
                  className="hover:bg-blue-200 rounded-full p-0.5 transition-colors"
                >
                  <X size={14} />
                </button>
              )}
            </div>
          ))
        )}
      </div>

      {/* Add New Tag Input (only when editing) */}
      {isEditing && (
        <div className="space-y-3 pt-2 border-t border-gray-200">
          <div className="flex gap-2">
            <input
              type="text"
              value={newTag}
              onChange={(e) => setNewTag(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Add a tag (e.g., AI, Healthcare, Marketing)"
              className="flex-1 form-input text-sm"
            />
            <Button
              onClick={handleAddTag}
              disabled={!newTag.trim()}
              size="sm"
            >
              <Plus size={16} />
              Add
            </Button>
          </div>

          {/* Action Buttons */}
          <div className="flex gap-2">
            <Button
              onClick={handleSave}
              disabled={saving || tags.length === 0}
              className="flex-1"
              size="sm"
            >
              <Save size={16} />
              {saving ? 'Saving...' : 'Save Tags'}
            </Button>
            <Button
              onClick={handleCancel}
              disabled={saving}
              variant="outline"
              size="sm"
            >
              Cancel
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}

export default TagsEditor;
