/**
 * Utility function to extract user-friendly error messages from API error responses
 * Handles both simple string errors and Pydantic validation error arrays
 */
export function getErrorMessage(error, defaultMessage = 'An error occurred') {
  // Check if there's an error response with detail
  if (error.response?.data?.detail) {
    const detail = error.response.data.detail;
    
    // Handle array of validation errors (Pydantic format)
    if (Array.isArray(detail)) {
      // Extract messages from validation error objects
      const messages = detail.map(err => {
        // Each validation error has: {type, loc, msg, input, ctx}
        if (err.msg) return err.msg;
        if (err.message) return err.message;
        // If loc exists, create a more descriptive message
        if (err.loc && Array.isArray(err.loc)) {
          return `Error in ${err.loc.join(' -> ')}: ${err.type || 'validation error'}`;
        }
        return 'Validation error';
      });
      
      // Join multiple messages with commas
      return messages.length > 0 ? messages.join(', ') : defaultMessage;
    }
    
    // Handle simple string detail
    if (typeof detail === 'string') {
      return detail;
    }
    
    // Handle object with message property
    if (typeof detail === 'object' && detail.message) {
      return detail.message;
    }
  }
  
  // Check for other common error message properties
  if (error.response?.data?.message) {
    return error.response.data.message;
  }
  
  if (error.response?.data?.error) {
    return error.response.data.error;
  }
  
  // Fallback to error.message if available
  if (error.message) {
    return error.message;
  }
  
  return defaultMessage;
}
