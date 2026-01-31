# SOP-006: Frontend State Management

**Layer**: 1 (Architecture)  
**Status**: In Progress  
**Phase**: 3 - Architect

---

## Goal
Manage UI state, user interactions, and data persistence across the frontend application.

---

## State Model

```
┌──────────────────────────────────┐
│      Frontend Application State   │
├──────────────────────────────────┤
│ UI State                          │
│  ├─ loading: boolean             │
│  ├─ error: Error | null          │
│  ├─ notification: string | null  │
│  └─ selectedTab: string          │
├──────────────────────────────────┤
│ Form State                        │
│  ├─ language: string             │
│  ├─ framework: string            │
│  ├─ description: string          │
│  ├─ complexity: string           │
│  └─ count: number                │
├──────────────────────────────────┤
│ Data State                        │
│  ├─ testcases: Testcase[]        │
│  ├─ templates: Template[]        │
│  └─ models: string[]             │
├──────────────────────────────────┤
│ History State (localStorage)     │
│  ├─ chatHistory: Message[]       │
│  ├─ savedRequests: Request[]     │
│  └─ viewedTestcases: TestcaseID[]│
└──────────────────────────────────┘
```

---

## State Transitions

### Loading a Page

```
Initial
  ↓
Fetch Templates (SOP-001: /api/templates)
  ↓ success
Load Templates
  ↓
Load from localStorage
  ↓
Display UI (Ready)
```

### Submitting a Request

```
Ready
  ↓
User Clicks "Generate"
  ↓
Validate Form (client-side)
  → Invalid: Show error, stay Ready
  → Valid: Continue
  ↓
Set loading=true, show spinner
  ↓
POST /api/generate (SOP-001)
  ↓ success (200)
Parse response
  ↓
Set testcases = response.testcases
  ↓
Save to localStorage
  ↓
Set loading=false
  ↓
Display testcases (Ready)
  ↓ failure (any error)
Set error = response.error
  ↓
If retryable: Show "Retry" button
  ↓
Set loading=false (Ready)
```

### Handling Errors

```
Request Failed
  ↓
Read error response from API
  ↓
Parse error code & message
  ↓
If 400/422 (user error)
  → Show error in red
  → No retry button
  → Highlight problematic field
  ↓
If 429/503/504 (server error)
  → Show error + retry message
  → Add "Retry" button
  → Suggest wait time
  ↓
If 500 (unknown error)
  → Show generic message
  → Add "Retry" button
  → Log request_id
```

---

## LocalStorage Schema

```javascript
{
  // Chat history (persistent)
  "testcase_chat_history": [
    {
      id: "msg-uuid",
      timestamp: "2026-01-31T12:34:56Z",
      type: "request",
      language: "python",
      framework: "fastapi",
      description: "Test user authentication",
      complexity: "intermediate"
    },
    {
      id: "msg-uuid",
      timestamp: "2026-01-31T12:35:00Z",
      type: "response",
      testcases: [...],
      request_id: "req-uuid"
    }
  ],
  
  // User preferences
  "testcase_preferences": {
    defaultLanguage: "python",
    defaultFramework: "fastapi",
    defaultComplexity: "intermediate",
    theme: "light"
  },
  
  // Saved requests for quick access
  "testcase_saved_requests": [
    {
      id: "saved-uuid",
      name: "FastAPI User Auth Tests",
      language: "python",
      framework: "fastapi",
      description: "...",
      complexity: "intermediate",
      created_at: "2026-01-31T12:00:00Z"
    }
  ]
}
```

---

## Component State

### Chat Interface State
```javascript
{
  messages: [],              // Chat history
  currentInput: "",          // What user is typing
  formState: {
    language: "python",
    framework: "fastapi",
    description: "",
    complexity: "intermediate",
    count: 1
  },
  loading: false,           // Waiting for API
  error: null,              // Last error message
  suggestion: null          // Retry suggestion
}
```

### Testcase Display State
```javascript
{
  testcases: [],           // Current testcases
  selectedTest: null,      // Which one viewing
  copiedId: null,          // Show "copied" toast
  expandedTests: Set([])   // Which code blocks open
}
```

---

## User Interactions

### Form Submission

```
┌─ User fills form
│  ├─ language: selected
│  ├─ framework: selected
│  ├─ description: typed
│  └─ complexity: selected
│
├─ User clicks "Generate"
│
├─ Validate on client
│  ├─ Required fields filled? → No → Show error
│  ├─ Description < 5000 chars? → No → Show error
│  └─ Valid? → Continue
│
├─ Build request
│  └─ POST /api/generate
│
└─ Handle response
   ├─ Success → Display testcases
   └─ Error → Show error + retry option
```

### Copy to Clipboard

```
┌─ User sees testcase code
│
├─ Clicks "Copy" button
│
├─ Copy code to clipboard
│  └─ navigator.clipboard.writeText(code)
│
├─ Show "Copied!" toast for 2 seconds
│
└─ User can paste elsewhere
```

### Save Request

```
┌─ User generates testcases
│
├─ Clicks "Save This Request"
│
├─ Prompt for name
│  └─ "FastAPI User Auth Tests"
│
├─ Save to localStorage
│  └─ testcase_saved_requests.push({...})
│
├─ Show "Saved!" notification
│
└─ Add to "Quick Access" menu
```

---

## Error State Management

```javascript
const errors = {
  // Validation errors (400)
  INVALID_INPUT: {
    status: 400,
    message: "Please check your input",
    retry: false
  },
  
  // Service errors (500)
  SERVICE_ERROR: {
    status: 500,
    message: "Something went wrong, please try again",
    retry: true,
    retryDelay: 5
  },
  
  // Availability errors (503, 504)
  SERVICE_UNAVAILABLE: {
    status: 503,
    message: "Service temporarily unavailable",
    retry: true,
    retryDelay: 10
  }
}
```

---

## Performance Considerations

### Debouncing
- Input field (typing) → 500ms debounce
- Auto-save → 2s debounce
- Resize listeners → 250ms debounce

### Memoization
- Testcase list → memo if props unchanged
- Code formatter → memo expensive operations

### Lazy Loading
- Load chat history → on first tab click
- Load templates → on first form interaction

---

## Offline Support (Future)

```javascript
// Store last successful response
localStorage.setItem('lastResponse', JSON.stringify(response));

// If API fails:
if (apiError && localStorage.getItem('lastResponse')) {
  showNotification("Using cached results");
  return cachedResponse;
}
```

---

## Accessibility

### Keyboard Navigation
- Tab through form fields
- Enter to submit form
- Escape to close modals
- Arrow keys to navigate testcases

### Screen Reader Support
- ARIA labels on form inputs
- ARIA live regions for errors
- Proper heading hierarchy

### Color Contrast
- Error messages in red + icon
- Success messages in green + icon
- Never rely on color alone

---

## Testing Checklist

- [ ] Form submission works
- [ ] Validation prevents invalid input
- [ ] Loading spinner shows while waiting
- [ ] Error messages display correctly
- [ ] Success response displays testcases
- [ ] Copy to clipboard works
- [ ] localStorage persists data
- [ ] Chat history loads on page load
- [ ] Saved requests accessible
- [ ] Dark mode toggle works (if implemented)
- [ ] Mobile responsive
- [ ] Keyboard navigation works

---

## Implementation Location

- **UI Manager**: `frontend/js/ui-manager.js`
- **Chat Manager**: `frontend/js/chat-manager.js`
- **State Management**: `frontend/js/app.js` (simple centralized state)
- **Styling**: `frontend/css/styles.css`

---

**Version**: 1.0  
**Last Updated**: 31 January 2026  
**Next**: Implement frontend modules
