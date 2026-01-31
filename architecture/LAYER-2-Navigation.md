# Layer 2: Navigation (Decision Making)

**Phase**: 3 - Architect  
**Status**: In Progress

---

## Purpose

Layer 2 is the **reasoning and orchestration layer**. It doesn't execute tasks itself; instead, it:

1. Routes user requests to the correct SOPs
2. Sequences multi-SOP workflows
3. Implements retry logic
4. Handles error recovery

---

## Navigation Workflows

### Workflow 1: API Request Handler
**Triggered**: POST /api/generate

```
┌─ Receive request in FastAPI route
│
├─ Layer 2 Decision: Is input valid?
│  └─ Call SOP-001.validate_input()
│  └─ If invalid → Return 400 error
│
├─ Layer 2 Decision: Which template to use?
│  └─ Call SOP-002.select_template(language, framework)
│  └─ If not found → Return 400 error
│
├─ Layer 2 Decision: Build the prompt
│  └─ Call SOP-002.render_template(...)
│  └─ If fails → Return 500 error
│
├─ Layer 2 Decision: Can we reach Ollama?
│  └─ Call SOP-003.check_health()
│  └─ If unavailable → Return 503 error
│
├─ Layer 2 Decision: Get response from Ollama
│  └─ Call SOP-003.generate(prompt)
│  └─ If timeout → Return 504 error
│  └─ If error → Retry 1x, then return 502 error
│
├─ Layer 2 Decision: Is the response valid JSON?
│  └─ Call SOP-004.parse_and_validate(response)
│  └─ If invalid → Return 500 error
│
└─ Layer 2 Decision: Return success
   └─ HTTP 200 with testcases
```

### Workflow 2: Retry Logic

```
Request fails with 504/503

┌─ Is error retryable?
│  └─ 504, 503, 502, 429 → Yes
│  └─ 400, 422, 500 → No
│
├─ If Yes:
│  ├─ Wait suggested delay (from response)
│  ├─ Retry same request
│  ├─ If success → Return 200
│  └─ If fail again → Return error
│
└─ If No:
   └─ Return error immediately
```

### Workflow 3: Frontend Initialization

```
Page loads

┌─ Check localStorage
│  └─ Load chat history
│  └─ Load preferences
│
├─ Fetch API templates
│  └─ GET /api/templates
│  └─ Store in memory
│
├─ Display UI
│  └─ Populate framework dropdown based on language
│  └─ Set defaults from preferences
│
└─ Ready for user input
```

---

## Request Routing

```
Incoming HTTP Request
│
├─ POST /api/generate
│  └─ → Handle testcase generation (Workflow 1)
│
├─ GET /api/templates
│  └─ → Return available templates
│
├─ GET /api/health
│  └─ → Return backend status
│
├─ GET /api/models
│  └─ → Return available Ollama models
│
└─ (other)
   └─ → 404 Not Found
```

---

## Error Decision Tree

```
Request completes with error

┌─ Is it a network error?
│  ├─ Yes → 503 "Service unavailable" + Retry
│  └─ No → Continue
│
├─ Is it a timeout?
│  ├─ Yes → 504 "Gateway timeout" + Retry
│  └─ No → Continue
│
├─ Is it a Ollama error (5xx)?
│  ├─ Yes → 502 "Bad gateway" + Retry
│  └─ No → Continue
│
├─ Is it a validation error (4xx)?
│  ├─ Yes → Return 400 + No retry
│  └─ No → Continue
│
├─ Is it a JSON parse error?
│  ├─ Yes → 500 "Internal error" + Retry
│  └─ No → Continue
│
└─ Unknown error
   └─ 500 "Internal error" + Retry
```

---

## Concurrency Management

```
Max 10 concurrent /api/generate requests

┌─ Request arrives
│
├─ Count active requests
│  ├─ Count < 10? → Continue
│  └─ Count >= 10? → Return 429 "Too many requests"
│
├─ Start tracking request
│  └─ Increment counter
│
├─ Process request...
│
└─ Request completes
   └─ Decrement counter
```

---

## SOP Orchestration

### Conditions for calling each SOP

**SOP-001**: Always (every request)
```
if request.method == "POST" and request.path == "/api/generate":
    call SOP-001()
```

**SOP-002**: If input is valid
```
if sop001_validation_passed:
    call SOP-002(language, framework)
```

**SOP-003**: If template exists
```
if template_found:
    call SOP-003(rendered_prompt)
```

**SOP-004**: Always (if SOP-003 succeeded)
```
if ollama_response_received:
    call SOP-004(response_text)
```

**SOP-005**: On any error
```
if any_error_occurs:
    call SOP-005(error_object)
```

**SOP-006**: On frontend (implicit)
```
// Browser automatically manages state
// No explicit call needed
```

---

## State Transitions

```
Request Idle
  │
  ├─ User submits form
  │  └─ State: Validating Input
  │
  ├─ Input valid?
  │  ├─ No → State: Error (show message)
  │  └─ Yes → State: Generating
  │
  ├─ Calling Ollama...
  │  └─ State: Processing
  │
  ├─ Ollama responded?
  │  ├─ No (timeout) → State: Timeout Error (offer retry)
  │  ├─ Error → State: Service Error (offer retry)
  │  └─ Success → Continue
  │
  ├─ Parse JSON
  │  ├─ Invalid → State: Error (invalid response)
  │  └─ Valid → Continue
  │
  └─ State: Success
     └─ Display testcases
```

---

## Configuration & Constants

```python
# Layer 2 behavior parameters
MAX_CONCURRENT_REQUESTS = 10
DEFAULT_TIMEOUT = 30  # seconds
RETRY_ATTEMPTS = 2
RETRY_DELAY = 2  # seconds
RATE_LIMIT_WINDOW = 60  # seconds
RATE_LIMIT_REQUESTS = 50

# SOP execution order (Workflow 1)
EXECUTION_ORDER = [
    "SOP-001: Validate",
    "SOP-002: Template",
    "SOP-003: Ollama",
    "SOP-004: Parse",
    "SOP-005: Error handling"
]
```

---

## Logging & Monitoring

Layer 2 logs:
- Request received (with ID)
- Each SOP called
- Decisions made (template selected, retry triggered)
- Final response status
- Total processing time

**Example log**:
```
[12:34:56] REQUEST_ID=abc-123 | 
  SOP-001.validate() → PASS | 
  SOP-002.select_template(python, fastapi) → FOUND | 
  SOP-003.generate() → TIMEOUT | 
  RETRY → SOP-003.generate() → SUCCESS | 
  SOP-004.parse() → PASS | 
  RESPONSE=200 | DURATION=5.234s
```

---

## Testing Checklist

- [ ] Request routes to correct SOP
- [ ] Validation error prevents downstream SOPs
- [ ] Ollama timeout triggers retry
- [ ] Retry succeeds on 2nd attempt
- [ ] Rate limit enforced (11th request rejected)
- [ ] Concurrent requests tracked correctly
- [ ] Error handling called on any failure
- [ ] Response status correct for each scenario
- [ ] Logging comprehensive
- [ ] Performance acceptable (< 10s typical)

---

## Implementation Location

- **Framework**: FastAPI (async)
- **Main Handler**: `backend/routes/generate.py`
- **Middleware**: `backend/middleware/error_handler.py`
- **Logic**: Orchestrated in route handler functions

---

**Version**: 1.0  
**Last Updated**: 31 January 2026  
**Next**: Layer 3 (Tool) implementation
