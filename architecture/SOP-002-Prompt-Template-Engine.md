# SOP-002: Prompt Template Engine

**Layer**: 1 (Architecture)  
**Status**: In Progress  
**Phase**: 3 - Architect

---

## Goal
Select and render the appropriate prompt template based on language and framework, injecting user-provided parameters.

---

## Inputs

```json
{
  "language": "python|javascript|java",
  "framework": "django|flask|fastapi|react|spring|vanilla",
  "description": "What the user wants to test",
  "complexity": "basic|intermediate|advanced"
}
```

---

## Template Selection Logic

```
┌─ Receive (language, framework)
│
├─ If language == "python"
│  └─ If framework == "fastapi" → Use PYTHON_FASTAPI_TEMPLATE
│  └─ If framework == "django" → Use PYTHON_DJANGO_TEMPLATE
│  └─ If framework == "flask" → Use PYTHON_FLASK_TEMPLATE
│
├─ If language == "javascript"
│  └─ If framework == "react" → Use JS_REACT_TEMPLATE
│  └─ If framework == "vanilla" → Use JS_VANILLA_TEMPLATE
│
├─ If language == "java"
│  └─ If framework == "spring" → Use JAVA_SPRING_TEMPLATE
│  └─ Default → Use JAVA_GENERIC_TEMPLATE
│
└─ Error: Template not found → SOP-005 (Error Handling)
```

---

## Template Structure

Each template contains:

1. **Header** (system context)
2. **Base Instructions** (how to generate testcases)
3. **Language-Specific Rules** (syntax, imports, assertions)
4. **Framework-Specific Rules** (setup, fixtures, mocking)
5. **Complexity Guidelines** (basic/intermediate/advanced)
6. **Output Schema** (required fields in testcase)
7. **Examples** (sample valid outputs)

---

## Template Output Format

After rendering, prompt looks like:

```
You are a testcase generator expert for [FRAMEWORK].

[USER DESCRIPTION]: {description}

Generate {count} test cases with [COMPLEXITY] complexity.

Each testcase MUST be valid [LANGUAGE] code and return JSON:
{
  "id": "test_001",
  "name": "test_function_name",
  "description": "What this test verifies",
  "code": "actual test code here",
  "assertions": ["assertion1", "assertion2"],
  "complexity": "basic|intermediate|advanced"
}

IMPORTANT: Return ONLY valid JSON, no markdown, no explanation.

---
[LANGUAGE]-Specific Rules
[FRAMEWORK]-Specific Rules
[COMPLEXITY] Requirements
---

Examples:
[Example 1]
[Example 2]
```

---

## Supported Templates

### Python Templates

#### PYTHON_FASTAPI_TEMPLATE
- **Language**: Python 3.9+
- **Framework**: FastAPI
- **Key Rules**:
  - Use `from fastapi.testclient import TestClient`
  - Import test fixtures with `def test_function(client)`
  - Use `client.get()`, `client.post()`, etc.
  - Assert HTTP status and response body
- **File Location**: `backend/templates/python.py`

#### PYTHON_DJANGO_TEMPLATE
- **Language**: Python 3.9+
- **Framework**: Django
- **Key Rules**:
  - Use `from django.test import TestCase, Client`
  - Inherit from `TestCase` class
  - Setup fixtures with `def setUp(self)`
  - Use `self.client.get()`, `self.client.post()`
- **File Location**: `backend/templates/python.py`

#### PYTHON_FLASK_TEMPLATE
- **Language**: Python 3.9+
- **Framework**: Flask
- **Key Rules**:
  - Use `@app.test_client()`
  - Setup app context
  - Assert status code and response data
- **File Location**: `backend/templates/python.py`

### JavaScript Templates

#### JS_REACT_TEMPLATE
- **Language**: JavaScript/TypeScript
- **Framework**: React + Jest
- **Key Rules**:
  - Use `import { render, screen } from '@testing-library/react'`
  - Use `describe()`, `it()` for test blocks
  - Assert DOM elements with `screen.getByText()`
  - Mock components and API calls
- **File Location**: `backend/templates/javascript.py`

#### JS_VANILLA_TEMPLATE
- **Language**: JavaScript
- **Framework**: None (Vanilla JS + Jest)
- **Key Rules**:
  - Use plain Jest without React
  - Test functions and modules
  - Assert return values and side effects
- **File Location**: `backend/templates/javascript.py`

### Java Templates

#### JAVA_SPRING_TEMPLATE
- **Language**: Java 11+
- **Framework**: Spring Boot + JUnit 5
- **Key Rules**:
  - Use `@SpringBootTest`, `@WebMvcTest`
  - Use `MockMvc` for endpoints
  - Use `@Autowired` for injection
  - Assert HTTP status and response body
- **File Location**: `backend/templates/java.py` (not yet implemented)

---

## Complexity Levels

### Basic
- Test single happy path
- No mocking required
- Simple assertions
- Example count: 1-2 testcases

### Intermediate
- Test multiple scenarios (success + error cases)
- Mock external dependencies
- Multiple assertions
- Example count: 3-5 testcases

### Advanced
- Test edge cases and boundary conditions
- Complex mocking setup
- Performance considerations
- Error recovery scenarios
- Example count: 5+ testcases

---

## Rendering Logic

```python
def render_template(
    language: str,
    framework: str,
    description: str,
    complexity: str,
    count: int
) -> str:
    
    # Step 1: Get template by language + framework
    template = TEMPLATES.get(f"{language}_{framework}")
    if not template:
        raise TemplateNotFound(f"{language}_{framework}")
    
    # Step 2: Get complexity-specific instructions
    complexity_rules = COMPLEXITY_RULES[complexity]
    
    # Step 3: Format prompt
    prompt = template.format(
        user_description=description,
        complexity_rules=complexity_rules,
        count=count,
        examples=template.examples[complexity]
    )
    
    return prompt
```

---

## Error Cases

| Scenario | Cause | Action | Response |
|----------|-------|--------|----------|
| Template not found | Unknown language/framework combo | Log error | Raise TemplateNotFound |
| Invalid complexity | complexity not in enum | Use default "intermediate" | Continue with warning |
| Empty description | User didn't provide text | Reject in SOP-001 validation | N/A |
| Description too long | > 5000 chars | Reject in SOP-001 validation | N/A |

---

## SOP Dependencies

- **SOP-001**: API Endpoint Handler (receives inputs)
- **SOP-003**: Ollama Integration (receives rendered prompt)

---

## Template File Structure

```
backend/templates/
├── __init__.py
├── generic.py         # Default/fallback templates
├── python.py          # Python-specific templates
├── javascript.py      # JavaScript-specific templates
└── java.py           # Java-specific templates (future)
```

Each file exports:
- `PYTHON_FASTAPI_TEMPLATE` string constant
- `COMPLEXITY_RULES` dict with basic/intermediate/advanced
- `get_template(language, framework)` function

---

## Testing Checklist

- [ ] FastAPI template selected for python+fastapi
- [ ] Template renders with user description
- [ ] Complexity rules injected correctly
- [ ] Examples included for given complexity
- [ ] Unknown language/framework raises error
- [ ] Rendered prompt is valid for Ollama

---

**Version**: 1.0  
**Last Updated**: 31 January 2026  
**Next**: Implement templates in backend/templates/*.py
