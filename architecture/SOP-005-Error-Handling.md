# SOP-005: Error Handling & Recovery

**Layer**: 1 (Architecture)  
**Status**: In Progress  
**Phase**: 3 - Architect

---

## Goal
Handle errors gracefully across all layers and provide meaningful feedback to users.

---

## Error Classification

### Tier 1: User Input Errors (400 Bad Request)
User's request is invalid or malformed.

```json
{
  "status": "error",
  "error_code": "INVALID_INPUT",
  "message": "User-friendly description",
  "details": {...}
}
```

**Examples**:
- Missing required field
- Invalid enum value
- Input too long
- Malformed JSON in request body

**User Action**: Fix request and retry

### Tier 2: Service Errors (500 Internal Server Error)
System failed to process valid request.

```json
{
  "status": "error",
  "error_code": "SERVICE_ERROR",
  "message": "System temporarily unavailable, please retry",
  "details": {...}
}
```

**Examples**:
- Ollama timeout
- JSON parsing failure
- Unexpected exception

**User Action**: Retry request, contact support if persistent

### Tier 3: Availability Errors (503 Service Unavailable)
External dependency is down.

```json
{
  "status": "error",
  "error_code": "SERVICE_UNAVAILABLE",
  "message": "Ollama service is not responding",
  "details": {...}
}
```

**Examples**:
- Ollama not running
- Network connection failure
- Rate limit exceeded

**User Action**: Wait and retry, or check system status

---

## Error Response Format

```json
{
  "status": "error",
  "error_code": "SPECIFIC_ERROR_CODE",
  "message": "Human-readable message for end users",
  "details": {
    "field": "description",
    "reason": "Detailed technical reason",
    "timestamp": "2026-01-31T12:34:56Z",
    "request_id": "uuid-string"
  },
  "retry": {
    "suggested": true,
    "after_seconds": 5
  }
}
```

---

## Error Codes & Handling

| Code | HTTP | Layer | Cause | Recovery | Retry |
|------|------|-------|-------|----------|-------|
| INVALID_INPUT | 400 | SOP-001 | Bad request data | Fix and resubmit | No |
| INVALID_LANGUAGE | 400 | SOP-002 | Unknown language | Use supported language | No |
| INVALID_FRAMEWORK | 400 | SOP-002 | Framework not supported | Use supported framework | No |
| TEMPLATE_NOT_FOUND | 500 | SOP-002 | Template file missing | Restart server | Yes |
| OLLAMA_TIMEOUT | 504 | SOP-003 | Request took > 30s | Retry after 5s | Yes |
| OLLAMA_UNAVAILABLE | 503 | SOP-003 | Service not responding | Retry after 10s | Yes |
| OLLAMA_ERROR | 502 | SOP-003 | Service returned error | Retry once then fail | Yes |
| JSON_SYNTAX_ERROR | 500 | SOP-004 | Invalid JSON from LLM | Retry with different temp | Yes |
| JSON_VALIDATION_ERROR | 500 | SOP-004 | Schema violation | Log for debugging | No |
| RATE_LIMIT | 429 | SOP-001 | Too many concurrent requests | Retry after header Retry-After | Yes |
| INTERNAL_ERROR | 500 | Any | Unexpected exception | Log stack trace, retry | Yes |

---

## Per-Layer Error Handling

### Layer 1 (SOP-001: API Endpoint)

```
Input Validation Error
  → Return 400 with field details
  → No retry
  → Log warning

Rate Limit Exceeded
  → Return 429 with Retry-After header
  → Suggest retry after N seconds
  → Log info

Downstream Error (from SOP-002/003/004)
  → Wrap in generic response
  → Pass through error details
  → Add request_id for tracking
```

### Layer 2 (SOP-002: Template Selection)

```
Template Not Found
  → Raise TemplateNotFound exception
  → SOP-005 catches and returns 500
  → Upstream: Retry

Invalid Language/Framework
  → Raise InvalidLanguage exception
  → SOP-005 catches and returns 400
  → Upstream: No retry, fix input
```

### Layer 3 (SOP-003: Ollama Integration)

```
Connection Refused
  → Retry immediately (up to 2 times)
  → If still fails → Raise OllamaUnavailable
  → Upstream: Return 503, suggest retry

Timeout
  → No retry at this layer
  → Raise OllamaTimeout
  → Upstream: Return 504

Invalid Response
  → Log raw response
  → Raise OllamaError
  → Upstream: Return 502
```

### Layer 4 (SOP-004: JSON Validation)

```
No JSON Found
  → Log raw response for debugging
  → Raise JSONParseError
  → Upstream: Return 500

Syntax Error
  → Log error location
  → Raise JSONParseError
  → Upstream: Return 500

Schema Violation
  → Try correction strategies
  → If fixable → return partial result + warning
  → If unfixable → return error
```

---

## Retry Strategy

**Automatic Retries** (at service layer):
- ✅ Ollama timeout → Retry 2x with 2s delay
- ✅ Ollama connection refused → Retry 2x with 5s delay
- ✅ Network errors → Retry 1x with 1s delay
- ❌ Input validation errors → No retry
- ❌ JSON schema errors → No retry

**User-Initiated Retries** (HTTP response):
```
HTTP 504 Gateway Timeout
Retry-After: 5
```

The frontend should:
1. Parse Retry-After header
2. Wait specified seconds
3. Retry same request
4. If 3rd retry fails → show error to user

---

## Logging Strategy

Every error logged with:
- Timestamp
- Request ID (UUID)
- Error code
- HTTP status
- User input (sanitized)
- Stack trace (if exception)
- Retry information

**Example log**:
```
[2026-01-31 12:34:56] REQUEST_ID=abc-123 | STATUS=500 | CODE=JSON_SYNTAX_ERROR | 
MESSAGE="Invalid JSON from Ollama" | DETAILS={"line":1, "char":45, "expected":"}"} | 
USER_INPUT_HASH=xyz789 | RETRY=YES | RETRY_AFTER=5s
```

---

## Frontend Error Handling

### User-Facing Messages

```
Status 400: "Please check your input and try again"
Status 429: "Too many requests. Please wait {seconds}s and try again"
Status 500: "Something went wrong. Please try again"
Status 503: "Service is temporarily unavailable. Please try again later"
Status 504: "Request took too long. Please try again"
```

### Retry Logic
```javascript
async function retryWithBackoff(fn, maxRetries = 3) {
  for (let i = 0; i < maxRetries; i++) {
    try {
      return await fn();
    } catch (error) {
      if (!isRetryable(error)) throw error;
      if (i === maxRetries - 1) throw error;
      
      const delay = error.retryAfter || (1000 * Math.pow(2, i));
      await sleep(delay);
    }
  }
}
```

---

## Monitoring & Alerting

### Metrics to Track
- Request success rate
- Average response time
- Error rate by code
- Retry success rate
- Ollama availability

### Alert Triggers
- ⚠️ Error rate > 5% in 1 minute
- 🔴 Ollama unavailable for > 2 minutes
- 🔴 Response time > 30 seconds
- 🟡 Rate limit triggered 10+ times/minute

---

## SOP Dependencies

- **All SOPs**: Can raise errors caught here
- **SOP-001**: Returns formatted error responses

---

## Implementation Location

- **File**: `backend/middleware/error_handler.py`
- **Decorator**: `@error_handler` applied to routes
- **Exception Classes**: `backend/models/exceptions.py`

---

## Testing Checklist

- [ ] Input validation → 400 with details
- [ ] Unknown language → 400, no retry
- [ ] Ollama timeout → 504, suggest retry
- [ ] Ollama unavailable → 503, suggest retry
- [ ] JSON parse error → 500, log raw response
- [ ] Rate limit → 429 with Retry-After header
- [ ] Unexpected error → 500 with request ID
- [ ] Stack traces logged but not sent to client
- [ ] All error responses include request_id
- [ ] Retry suggestions provided appropriately

---

**Version**: 1.0  
**Last Updated**: 31 January 2026  
**Next**: Implement in backend/middleware/error_handler.py
