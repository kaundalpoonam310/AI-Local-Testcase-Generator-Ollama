# Project Constitution: Ollama Testcase Generator

## System Identity
**Name**: Anti-Gravity AI Testcase Generator  
**Purpose**: Generate high-quality, deterministic test cases using local Ollama LLM  
**Architecture**: B.L.A.S.T. Protocol + A.N.T. 3-Layer Architecture  
**Philosophy**: Reliability > Speed | Never Guess at Business Logic

---

## Core Principles
1. **Determinism**: Same input → Same output (idempotent)
2. **Self-Healing**: Automatic recovery from failures
3. **Transparency**: All decisions logged and traceable
4. **Locality**: No external API calls (privacy-first)
5. **Validation**: Every output verified before delivery

---

## Data Schemas

### Input Schema
```json
{
  "type": "object",
  "properties": {
    "userInput": {
      "type": "string",
      "description": "User's input for testcase generation (code snippet, requirements, function description, etc.)"
    },
    "templateId": {
      "type": "string",
      "description": "Optional: Template ID to use for generation (default: 'generic')",
      "default": "generic"
    },
    "language": {
      "type": "string",
      "description": "Programming language (python, javascript, java, go, etc.)",
      "enum": ["python", "javascript", "java", "go", "cpp", "rust"]
    },
    "style": {
      "type": "string",
      "description": "Test style preference (pytest, unittest, jest, junit, etc.)",
      "default": "auto"
    },
    "sessionId": {
      "type": "string",
      "description": "Unique session identifier for tracking"
    }
  },
  "required": ["userInput"]
}
```

### Output Schema (Testcase Generation Result)
```json
{
  "type": "object",
  "properties": {
    "success": {
      "type": "boolean",
      "description": "Whether generation succeeded"
    },
    "testcases": {
      "type": "array",
      "description": "Generated test cases",
      "items": {
        "type": "object",
        "properties": {
          "id": {"type": "string"},
          "name": {"type": "string"},
          "code": {"type": "string"},
          "description": {"type": "string"},
          "language": {"type": "string"},
          "style": {"type": "string"}
        }
      }
    },
    "metadata": {
      "type": "object",
      "properties": {
        "generatedAt": {"type": "string", "format": "date-time"},
        "model": {"type": "string", "default": "llama-3.2"},
        "tokens": {"type": "integer"},
        "processingTime": {"type": "number"}
      }
    },
    "error": {
      "type": "object",
      "properties": {
        "code": {"type": "string"},
        "message": {"type": "string"}
      }
    }
  }
}
```

### Chat Message Schema
```json
{
  "type": "object",
  "properties": {
    "id": {"type": "string", "description": "Message ID"},
    "role": {"type": "string", "enum": ["user", "assistant"], "description": "Message sender"},
    "content": {"type": "string", "description": "Message content"},
    "timestamp": {"type": "string", "format": "date-time"},
    "metadata": {
      "type": "object",
      "properties": {
        "sessionId": {"type": "string"},
        "testcasesGenerated": {"type": "integer"}
      }
    }
  }
}
```

### Template Schema
```json
{
  "type": "object",
  "properties": {
    "id": {"type": "string"},
    "name": {"type": "string"},
    "description": {"type": "string"},
    "prompt": {"type": "string", "description": "Base prompt for Ollama"},
    "language": {"type": "string"},
    "style": {"type": "string"},
    "instructions": {"type": "string"}
  }
}
```

---

## Behavioral Rules

### Core Rules
1. **Determinism**: Same user input + same template = Same testcases (idempotent)
2. **Single Responsibility**: Each input generates one cohesive set of testcases
3. **Error Handling**: All Ollama errors must be caught and returned gracefully
4. **Validation**: Input must be non-empty and valid before sending to Ollama
5. **Logging**: All requests, responses, and errors logged for debugging

### Processing Rules
- User enters input in chat → System validates → Send to Ollama → Return results
- No external API calls (local Ollama only)
- No storing of user data unless explicitly requested
- Response timeout: 30 seconds per request
- Rate limiting: No more than 10 concurrent requests

### Quality Rules
- Generated testcases must be syntactically correct
- Comments must be clear and professional
- Cover basic, edge case, and error scenarios
- Output testcases ready to run (no modifications needed)

### UI Behavior Rules
- User input cleared after successful generation
- Spinner/loading indicator during processing
- Error messages displayed clearly to user
- Generated testcases shown in chat with copy-to-clipboard option
- Chat history preserved during session

---

## Architectural Invariants
### Current Known Invariants
1. All state changes must be logged
2. No side effects without documentation
3. Tests must pass before deployment
4. Code must be human-readable and maintainable
5. Configuration must be external (not hardcoded)

### Current System Architecture (FINALIZED ✅)
The system consists of **3 layers** (A.N.T. Architecture):

#### 1. **Presentation Layer (UI) - Vanilla HTML/JS/CSS**
   - Chat interface (no frameworks)
   - Input field for user queries
   - Display area for generated testcases
   - Chat history persistence (localStorage)
   - Modules: app.js, api-client.js, ui-manager.js, formatter.js

#### 2. **Business Logic Layer (Backend) - Python FastAPI**
   - Input validation
   - Prompt engineering using templates
   - Response formatting and JSON enforcement
   - Error handling
   - Session management (stateless)
   - Modules: PromptService, ValidationService, JSONFormatter

#### 3. **Integration Layer (Infrastructure) - Ollama API**
   - Ollama HTTP client
   - llama 3.2 model interaction
   - Response streaming and parsing
   - Health checks and error handling

### Integration Points
- **UI ↔ Backend**: REST API endpoints (POST /api/generate, GET /api/templates, GET /api/health)
- **Backend ↔ Ollama**: HTTP REST calls to `http://localhost:11434/api/generate`
- **Session Management**: Stateless (no database required)
- **Logging & Monitoring**: Structured logging at each layer

### Tech Stack (APPROVED ✅)
- **Frontend**: Vanilla HTML, JavaScript (ES6+), CSS3
- **Backend**: Python 3.9+, FastAPI
- **LLM Service**: Ollama (local)
- **Model**: llama 3.2
- **Database**: None (Stateless/Local only)
- **Data Format**: Strict JSON enforcement for testcases

---

## Integration Points
- **Ollama API**: Local LLM service (localhost:11434)
- **Frontend ↔ Backend**: REST API
- **File System**: Templates, optional exports
- **Logging System**: Audit trail and debugging

---

## Status
✅ **Phase 1: Blueprint - Discovery Complete** 
- North Star defined ✓
- Integrations identified ✓
- Data Schemas defined ✓
- Behavioral Rules established ✓
- Architecture outlined ✓
- Ready for Phase 2: Link & Architecture
