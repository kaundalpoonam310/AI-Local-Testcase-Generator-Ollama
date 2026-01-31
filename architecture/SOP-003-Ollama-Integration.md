# SOP-003: Ollama Integration

**Layer**: 1 (Architecture)  
**Status**: In Progress  
**Phase**: 3 - Architect

---

## Goal
Communicate with the Ollama service to send prompts and receive LLM-generated responses.

---

## Inputs

```json
{
  "prompt": "Rendered prompt string from SOP-002",
  "model": "gemma:7b",
  "temperature": 0.7,
  "timeout": 30
}
```

---

## Connection Details

**Service**: Ollama Local API  
**Host**: localhost (from .env: OLLAMA_HOST)  
**Port**: 11434 (from .env: OLLAMA_PORT)  
**Endpoint**: `POST /api/generate`  
**Protocol**: HTTP/JSON  

---

## Request Flow

```
┌─ Receive rendered prompt from SOP-002
│
├─ Step 1: Validate Ollama service is online
│  └─ Ping http://localhost:11434/api/tags
│  └─ If unavailable → SOP-005 (Error: Ollama unreachable)
│
├─ Step 2: Prepare request payload
│  └─ model: "gemma:7b" (from .env OLLAMA_MODEL)
│  └─ prompt: user's rendered prompt
│  └─ stream: false (we want single response)
│  └─ temperature: 0.7 (balanced creativity)
│
├─ Step 3: Send request to Ollama
│  └─ POST /api/generate with timeout
│  └─ Connection: up to 30 seconds (from .env OLLAMA_TIMEOUT)
│
├─ Step 4: Receive response
│  └─ Parse JSON response
│  └─ Extract .response field (LLM-generated text)
│
├─ Step 5: Return to caller
│  └─ Pass response text to SOP-004 (JSON Parsing)
│
└─ Error Handling (any step)
   └─ SOP-005 (Error Handling & Recovery)
```

---

## Request Payload

```json
{
  "model": "gemma:7b",
  "prompt": "You are a testcase generator...\n\nGenerate test cases for...",
  "stream": false,
  "temperature": 0.7,
  "top_k": 40,
  "top_p": 0.9
}
```

### Configuration Parameters

| Parameter | Value | Source | Purpose |
|-----------|-------|--------|---------|
| model | gemma:7b | .env OLLAMA_MODEL | LLM to use |
| stream | false | Fixed | Single response (not streaming) |
| temperature | 0.7 | Fixed | Balanced creativity vs determinism |
| top_k | 40 | Fixed | Keep top 40 tokens |
| top_p | 0.9 | Fixed | Nucleus sampling parameter |
| timeout | 30s | .env OLLAMA_TIMEOUT | Request deadline |

---

## Response Payload

```json
{
  "model": "gemma:7b",
  "created_at": "2026-01-31T12:34:56.789Z",
  "response": "[JSON testcases from LLM]",
  "done": true,
  "total_duration": 2345000000,
  "load_duration": 123456789,
  "prompt_eval_count": 287,
  "eval_count": 145,
  "eval_duration": 1234567890
}
```

### Response Fields

| Field | Type | Purpose |
|-------|------|---------|
| model | string | Confirms which model generated response |
| response | string | **IMPORTANT**: LLM output - may be JSON or plain text |
| done | boolean | Whether generation completed |
| total_duration | int64 | Total time in nanoseconds |
| eval_duration | int64 | LLM inference time |
| prompt_eval_count | int | Tokens in prompt |
| eval_count | int | Tokens generated |

---

## Connection State Management

```
┌─ Initialize connection pool (once at startup)
│
├─ Connection state: READY
│  └─ Can send requests
│
├─ Connection state: TIMEOUT
│  └─ Wait 5 seconds, retry
│  └─ If 3 retries fail → UNAVAILABLE
│
├─ Connection state: UNAVAILABLE
│  └─ Skip Ollama calls, return cached response
│  └─ Retry every 30 seconds
│
└─ Connection state: ERROR
   └─ Log detailed error
   └─ Return to caller for handling (SOP-005)
```

---

## Error Cases & Handling

| Scenario | HTTP Status | Timeout | Recovery | Response |
|----------|-------------|---------|----------|----------|
| Ollama not running | Connection refused | - | Immediate retry | 502 "Service unavailable" |
| Request timeout | N/A | > 30s | Give up | 504 "Ollama timeout" |
| Invalid model | 404 | - | Log error | 400 "Model not found" |
| Ollama server error | 500 | - | Retry once | 502 "Ollama error" |
| Network error | N/A | - | Retry once | 503 "Network error" |
| Malformed response | N/A | - | Log raw response | 502 "Invalid response" |
| Empty response | N/A | - | Retry | 502 "Empty response" |

---

## Retry Logic

```
Max Retries: 2
Retry Delay: 2 seconds

Flow:
1. Try request
2. If fails → wait 2s, try again
3. If fails again → wait 2s, try once more
4. If still fails → give up, return error
```

---

## Performance Considerations

**Response Time Expectations**:
- Cold start (model load): 5-15 seconds
- Warm start (model cached): 2-8 seconds
- For basic testcases: ~3-5 testcases in 2-8 seconds

**Optimization**:
- Keep model warm (don't unload between requests)
- Use connection pooling
- Cache responses for identical prompts (optional)

---

## SOP Dependencies

- **SOP-002**: Prompt Template Engine (provides prompt text)
- **SOP-004**: JSON Validation & Parsing (validates response)
- **SOP-005**: Error Handling & Recovery (error responses)

---

## Configuration

All connection details from `.env`:

```env
OLLAMA_HOST=localhost
OLLAMA_PORT=11434
OLLAMA_MODEL=gemma:7b
OLLAMA_TIMEOUT=30
```

---

## Implementation Location

- **File**: `backend/services/ollama_service.py`
- **Function**: `async def generate(prompt: str) -> str`
- **Method**: Uses `httpx` async HTTP client

---

## Testing Checklist

- [ ] Ollama service connectivity verified
- [ ] Request payload correctly formatted
- [ ] Response parsing works
- [ ] Timeout enforced (no hanging requests)
- [ ] Retry logic works (fails then succeeds)
- [ ] Error responses properly formatted
- [ ] Performance acceptable (< 10s typical)

---

## Monitoring & Logging

Log all requests with:
- Timestamp
- Prompt length
- Model used
- Response time
- Status (success/timeout/error)
- Error details (if applicable)

Example log:
```
[2026-01-31 12:34:56] Ollama Request | model=gemma:7b | prompt_len=287 | timeout=30s | duration=2.345s | status=SUCCESS
```

---

**Version**: 1.0  
**Last Updated**: 31 January 2026  
**Next**: Implement in backend/services/ollama_service.py
