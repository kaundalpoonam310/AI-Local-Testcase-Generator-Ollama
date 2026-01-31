# SOP-001: API Endpoint Handler

**Layer**: 1 (Architecture)  
**Status**: In Progress  
**Phase**: 3 - Architect

---

## Goal
Handle incoming HTTP POST requests to the `/api/generate` endpoint and route them through the testcase generation pipeline.

---

## Inputs

```json
{
  "language": "python|javascript|java",
  "framework": "django|flask|fastapi|react|spring",
  "description": "Brief description of what to test",
  "complexity": "basic|intermediate|advanced",
  "count": 1
}
```

### Validation Rules
- `language`: Required, must be in enum list
- `framework`: Required, must match language
- `description`: Required, non-empty, < 5000 chars
- `complexity`: Optional, defaults to "intermediate"
- `count`: Optional, defaults to 1, max 5

---

## Process Flow

```
┌─ HTTP POST /api/generate
│
├─ Step 1: Parse & Validate Input
│  └─ Call SOP-004 (Validation)
│  └─ If invalid → Return 400 with error details
│
├─ Step 2: Select Template
│  └─ Call SOP-002 (Prompt Template Engine)
│  └─ Match language + framework to template
│
├─ Step 3: Build Prompt
│  └─ Render template with user inputs
│  └─ Add complexity-specific instructions
│
├─ Step 4: Call Ollama
│  └─ Call SOP-003 (Ollama Integration)
│  └─ Send prompt to Ollama model
│
├─ Step 5: Parse Response
│  └─ Call SOP-004 (JSON Validation)
│  └─ Extract testcases from LLM output
│
├─ Step 6: Return Success
│  └─ HTTP 200 with testcase JSON
│
└─ Error Handling (any step)
   └─ Call SOP-005 (Error Handling)
   └─ Return appropriate error response
```

---

## Outputs

### Success Response (HTTP 200)

```json
{
  "status": "success",
  "language": "python",
  "framework": "fastapi",
  "testcases": [
    {
      "id": "test_001",
      "name": "test_api_health_check",
      "description": "Verify health endpoint returns 200",
      "code": "def test_api_health_check():\n    response = client.get('/health')\n    assert response.status_code == 200",
      "assertions": ["response.status_code == 200"],
      "complexity": "basic"
    }
  ],
  "metadata": {
    "model": "gemma:7b",
    "generated_at": "2026-01-31T12:34:56Z",
    "processing_time_ms": 2345
  }
}
```

### Error Response (HTTP 400/500)

```json
{
  "status": "error",
  "error_code": "INVALID_INPUT|OLLAMA_TIMEOUT|JSON_PARSE_ERROR|etc",
  "message": "Human-readable error description",
  "details": {
    "field": "description",
    "reason": "Input too long (5234 > 5000)"
  }
}
```

---

## Edge Cases & Handling

| Scenario | Trigger | Handling | Response |
|----------|---------|----------|----------|
| Invalid JSON | Malformed request body | Parse error caught in FastAPI | 400 with details |
| Missing field | `language` not provided | Validation fails | 400 "language required" |
| Unknown language | language = "rust" | No template match | 400 "language not supported" |
| Input too long | description > 5000 chars | Rejected before Ollama | 400 "input too long" |
| Ollama timeout | No response after 30s | Request aborted | 504 "Ollama timeout" |
| Ollama error | Service returns error | Propagate error | 502 "Ollama error" |
| Invalid JSON from LLM | LLM returns non-JSON | Parse fails, retry hint | 500 "JSON parse error" |
| Rate limit exceeded | 10+ concurrent requests | Queue or reject | 429 "Rate limit exceeded" |
| No testcases generated | Empty response from LLM | Return empty array (valid) | 200 with empty testcases |

---

## SOP Dependencies

- **SOP-002**: Prompt Template Engine (template selection)
- **SOP-003**: Ollama Integration (LLM call)
- **SOP-004**: JSON Validation & Parsing (input/output validation)
- **SOP-005**: Error Handling & Recovery (error responses)

---

## Rate Limiting

- **Max concurrent requests**: 10
- **Timeout per request**: 30 seconds
- **Max input length**: 5000 characters
- **Max testcase count**: 5 per request

---

## Logging

All requests logged with:
- Request ID (UUID)
- Input language/framework/description
- Processing time
- Response status
- Error details (if applicable)

---

## Testing Checklist

- [ ] Valid input → 200 with testcases
- [ ] Missing language → 400
- [ ] Unknown language → 400
- [ ] Input > 5000 chars → 400
- [ ] Ollama timeout → 504
- [ ] Ollama returns garbage → 500
- [ ] Concurrent requests handled → No crashes
- [ ] Rate limit enforced → 429 on excess

---

## Code Implementation Location

- **FastAPI Route**: `backend/routes/generate.py`
- **Main Handler**: `generate()` function
- **Validation Service**: `backend/services/validation_service.py`

---

**Version**: 1.0  
**Last Updated**: 31 January 2026  
**Next**: Implement in backend/routes/generate.py
