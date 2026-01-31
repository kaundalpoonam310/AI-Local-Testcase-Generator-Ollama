# SOP-004: JSON Validation & Parsing

**Layer**: 1 (Architecture)  
**Status**: In Progress  
**Phase**: 3 - Architect

---

## Goal
Parse and validate Ollama output to ensure it conforms to the expected testcase JSON schema.

---

## Input

**Raw text from Ollama** (may contain JSON + extra text)

```
{"id":"test_001",...}

or

```json
{"id":"test_001",...}
```

or

Invalid JSON or markdown

---

## Output

**Validated Testcase Array**

```json
[
  {
    "id": "test_001",
    "name": "test_function_name",
    "description": "What this test verifies",
    "code": "def test_function():\n    assert True",
    "assertions": ["assertion_1", "assertion_2"],
    "complexity": "basic"
  }
]
```

---

## Validation Schema

```json
{
  "type": "array",
  "items": {
    "type": "object",
    "required": ["id", "name", "description", "code", "assertions"],
    "properties": {
      "id": {
        "type": "string",
        "pattern": "^test_[0-9]+$",
        "description": "Unique test identifier"
      },
      "name": {
        "type": "string",
        "minLength": 1,
        "maxLength": 200,
        "description": "Function name"
      },
      "description": {
        "type": "string",
        "minLength": 1,
        "maxLength": 1000,
        "description": "What test verifies"
      },
      "code": {
        "type": "string",
        "minLength": 10,
        "maxLength": 10000,
        "description": "Test source code"
      },
      "assertions": {
        "type": "array",
        "items": { "type": "string" },
        "minItems": 1,
        "description": "List of assertions checked"
      },
      "complexity": {
        "type": "string",
        "enum": ["basic", "intermediate", "advanced"],
        "description": "Test complexity level"
      }
    }
  }
}
```

---

## Parsing Process

```
┌─ Receive raw Ollama response
│
├─ Step 1: Detect JSON in response
│  ├─ Look for first '{' character
│  ├─ Try to extract JSON block
│  ├─ If found → Step 2
│  └─ If not found → Error: No JSON detected
│
├─ Step 2: Parse JSON
│  ├─ Try JSON.parse() / json.loads()
│  ├─ If valid JSON → Step 3
│  └─ If invalid → Error: JSON syntax error
│
├─ Step 3: Validate schema
│  ├─ Check if is array
│  ├─ For each item:
│  │  ├─ Check required fields exist
│  │  ├─ Check field types match
│  │  ├─ Check length/format constraints
│  │  └─ If invalid → Error: Schema violation
│  └─ If valid → Step 4
│
├─ Step 4: Return validated array
│  └─ Array ready for response
│
└─ Error cases (any step)
   └─ SOP-005 (Error Handling)
```

---

## Extraction Strategy

### Pattern 1: Pure JSON
```
{"id":"test_001",...}
```
→ Extract everything as-is

### Pattern 2: JSON in markdown code block
```
```json
{"id":"test_001",...}
```
```
→ Extract content between triple backticks

### Pattern 3: JSON array wrapped
```
[
  {"id":"test_001",...},
  {"id":"test_002",...}
]
```
→ Extract entire array

### Pattern 4: JSON with prefix/suffix
```
Here are your testcases:

[{"id":"test_001",...}]

Hope this helps!
```
→ Find first '[', parse until matching ']'

---

## Validation Rules

### Required Fields
- ✅ `id`: Must exist, format `test_NNN`
- ✅ `name`: Must exist, not empty
- ✅ `description`: Must exist, not empty
- ✅ `code`: Must exist, must have content
- ✅ `assertions`: Must exist, must be non-empty array

### Field Constraints

| Field | Type | Min | Max | Pattern | Required |
|-------|------|-----|-----|---------|----------|
| id | string | - | - | ^test_[0-9]+$ | ✅ |
| name | string | 1 | 200 | alphanumeric_underscore | ✅ |
| description | string | 1 | 1000 | - | ✅ |
| code | string | 10 | 10000 | - | ✅ |
| assertions | array | 1 | 10 | - | ✅ |
| complexity | string | - | - | basic\|intermediate\|advanced | ❌ |

### Code Validation
- Minimum 10 characters (avoid trivial code)
- Maximum 10,000 characters (prevent spam)
- Should contain syntax appropriate to language
- No injection payloads (limited check)

### Assertion Validation
- At least 1 assertion required
- Each must be string
- Maximum 10 per testcase
- Should contain `assert` or `expect` keywords

---

## Error Cases

| Error | Cause | Response | Recovery |
|-------|-------|----------|----------|
| No JSON found | Ollama returned plain text | 500 "No JSON in response" | Retry with different prompt |
| JSON syntax error | Malformed JSON | 500 "Invalid JSON syntax" | Retry or use cached response |
| Missing required field | Field `id` not present | 500 "Missing field: id" | Return incomplete testcases + warning |
| Type mismatch | `assertions` is string not array | 500 "Type error: assertions" | Reject and retry |
| Invalid enum | complexity not in [basic, intermediate, advanced] | 400 "Invalid complexity" | Use "intermediate" as default |
| Code too long | code > 10,000 chars | 400 "Code exceeds max length" | Truncate or reject |
| Empty array | Response [] with no items | 200 (valid but empty) | Return empty, inform user |

---

## Correction Strategies

### Strategy 1: Coerce values
If complexity is missing → use "intermediate"
If assertions empty → infer from code keywords

### Strategy 2: Partial accept
If 4/5 required fields present → accept with warning
If 5/5 present but complexity invalid → accept, fix complexity

### Strategy 3: Reject completely
If critical fields missing or unrecoverable → 500 error + request retry

---

## Example Processing

### Input (from Ollama)
```
Here are your test cases:

```json
[
  {
    "id": "test_001",
    "name": "test_api_returns_200",
    "description": "Verify API health endpoint returns 200",
    "code": "def test_api_health():\n    response = client.get('/health')\n    assert response.status_code == 200",
    "assertions": ["response.status_code == 200"],
    "complexity": "basic"
  },
  {
    "id": "test_002",
    "name": "test_api_returns_json",
    "description": "Verify API returns valid JSON",
    "code": "def test_json_response():\n    response = client.get('/api/users')\n    assert response.json() is not None",
    "assertions": ["response.json() is not None"],
    "complexity": "intermediate"
  }
]
```
```

### Processing
1. ✅ Detect JSON block (lines 4-25)
2. ✅ Parse JSON → array with 2 objects
3. ✅ Validate each object → all fields present
4. ✅ Check constraints → all pass
5. ✅ Return validated array

### Output (to SOP-001)
```json
[
  {...test_001...},
  {...test_002...}
]
```

---

## SOP Dependencies

- **SOP-001**: API Endpoint Handler (receives final result)
- **SOP-003**: Ollama Integration (provides raw response)
- **SOP-005**: Error Handling (error responses)

---

## Implementation Location

- **File**: `backend/services/json_formatter.py`
- **Function**: `def validate_and_parse(raw_response: str) -> list`
- **Library**: Python's `json` module + regex for extraction

---

## Testing Checklist

- [ ] Valid JSON array parsed correctly
- [ ] JSON in markdown code block extracted
- [ ] JSON with prefix/suffix extracted
- [ ] Missing required field detected
- [ ] Type mismatch detected
- [ ] Invalid enum value handled
- [ ] Code length constraints enforced
- [ ] Empty array handled gracefully
- [ ] Malformed JSON returns error
- [ ] Error messages helpful for debugging

---

**Version**: 1.0  
**Last Updated**: 31 January 2026  
**Next**: Implement in backend/services/json_formatter.py
