# 🏗️ BLUEPRINT: Ollama Testcase Generator

**Status**: 🟡 Awaiting Approval  
**Created**: 31 January 2026  
**Version**: 1.0

---

## Executive Summary

We are building an **Ollama-powered Testcase Generator** - a local-first, privacy-respecting system that generates test cases from user input via a chat interface. The system uses **llama 3.2** as the LLM engine and follows the **B.L.A.S.T. Protocol** and **A.N.T. 3-Layer Architecture** for reliability and maintainability.

---

## 1. North Star (Singular Desired Outcome)

**Generate test cases deterministically using Ollama (llama 3.2) based on user input, delivered through a chat UI.**

Key attributes:
- Local-only execution (privacy-first)
- Deterministic and repeatable output
- Template-based generation for consistency
- Real-time user interaction via chat
- No external API dependencies

---

## 2. System Architecture (A.N.T. 3-Layer Model)

### Layer 1: Presentation (UI)
**Responsibility**: User interaction and display

```
┌─────────────────────────────────────┐
│   Vanilla HTML/JS/CSS Chat UI       │
├─────────────────────────────────────┤
│ • Input Field (user enters prompt)  │
│ • Chat History (display messages)   │
│ • Testcase Display (render JSON)    │
│ • Copy to Clipboard                 │
│ • Loading Indicator                 │
└─────────────────────────────────────┘
```

**Stack**: HTML, Vanilla JavaScript, CSS (no frameworks)

### Layer 2: Business Logic (Backend)
**Responsibility**: Processing and orchestration

```
┌─────────────────────────────────────┐
│     Python FastAPI Backend          │
├─────────────────────────────────────┤
│ • Input Validation                  │
│ • Prompt Engineering                │
│ • Response Parsing                  │
│ • JSON Enforcement                  │
│ • Error Handling                    │
│ • Session Management (stateless)    │
└─────────────────────────────────────┘
```

**Stack**: Python with FastAPI framework

### Layer 3: Infrastructure (Integration)
**Responsibility**: External service integration

```
┌─────────────────────────────────────┐
│     Ollama Integration              │
├─────────────────────────────────────┤
│ • HTTP Client to Ollama API         │
│ • llama 3.2 Model Interaction       │
│ • Response Streaming                │
│ • Error Handling                    │
└─────────────────────────────────────┘
```

**Stack**: HTTP requests to `localhost:11434`

---

## 3. Data Flow Diagram

```
User Input (Text)
    ↓
┌─────────────────────────────────────┐
│   UI Layer: Chat Interface          │
│   • Validate input (non-empty)      │
│   • Show loading indicator          │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│   Business Logic Layer              │
│   • Select template                 │
│   • Build prompt                    │
│   • Validate prompt                 │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│   Infrastructure Layer              │
│   • Call Ollama API                 │
│   • Stream response                 │
│   • Parse testcases                 │
└─────────────────────────────────────┘
    ↓
Generated Testcases
    ↓
┌─────────────────────────────────────┐
│   Business Logic Layer              │
│   • Format response                 │
│   • Create metadata                 │
│   • Log results                     │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│   UI Layer: Display Results         │
│   • Show testcases                  │
│   • Enable copy/export              │
│   • Add to chat history             │
└─────────────────────────────────────┘
    ↓
Output to User (Chat/File)
```

---

## 4. API Endpoints (Backend)

### Endpoint 1: Generate Testcases
```
POST /api/generate

Request:
{
  "userInput": string,
  "templateId": string (optional),
  "language": string (optional),
  "sessionId": string (optional)
}

Response:
{
  "success": boolean,
  "testcases": [
    {
      "id": string,
      "name": string,
      "code": string,
      "description": string,
      "language": string,
      "style": string
    }
  ],
  "metadata": {
    "generatedAt": datetime,
    "model": "llama-3.2",
    "tokens": number,
    "processingTime": number
  },
  "error": { "code": string, "message": string } (if failed)
}
```

### Endpoint 2: Get Templates
```
GET /api/templates

Response:
{
  "templates": [
    {
      "id": string,
      "name": string,
      "description": string,
      "language": string,
      "style": string
    }
  ]
}
```

### Endpoint 3: Get Chat History
```
GET /api/session/:sessionId

Response:
{
  "messages": [
    {
      "id": string,
      "role": "user|assistant",
      "content": string,
      "timestamp": datetime,
      "metadata": {
        "testcasesGenerated": number
      }
    }
  ]
}
```

---

## 5. Technology Stack (APPROVED ✅)

| Layer | Technology |
|-------|------------|
| **Frontend (UI)** | Vanilla HTML / JavaScript / CSS |
| **Backend** | Python (FastAPI) |
| **LLM Service** | Ollama (local) |
| **Model** | llama 3.2 |
| **Database** | None (Stateless/Local) |
| **Data Output** | Rigid JSON enforcement for test cases |
| **Communication** | REST API (JSON) |

---

## 6. Folder Structure

```
anti-gravity-ai-testcase-generator/
├── BLAST.md
├── gemini.md (Project Constitution)
├── task_plan.md
├── findings.md
├── progress.md
├── blueprint.md (THIS FILE)
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatInterface.jsx
│   │   │   ├── TestcaseDisplay.jsx
│   │   │   └── LoadingSpinner.jsx
│   │   ├── pages/
│   │   │   └── App.jsx
│   │   ├── services/
│   │   │   └── apiClient.js
│   │   └── styles/
│   ├── package.json
│   └── README.md
│
├── backend/
│   ├── src/
│   │   ├── api/
│   │   │   ├── routes.js
│   │   │   └── controllers/
│   │   │       └── generateController.js
│   │   ├── services/
│   │   │   ├── ollamaService.js
│   │   │   ├── promptService.js
│   │   │   ├── templateService.js
│   │   │   └── sessionService.js
│   │   ├── middleware/
│   │   │   ├── validation.js
│   │   │   ├── errorHandler.js
│   │   │   └── logging.js
│   │   ├── config/
│   │   │   └── config.js
│   │   ├── templates/
│   │   │   ├── python.json
│   │   │   ├── javascript.json
│   │   │   └── generic.json
│   │   └── app.js
│   ├── package.json
│   └── README.md
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── API.md
│   └── SETUP.md
│
├── scripts/
│   ├── setup.sh
│   └── start.sh
│
├── docker-compose.yml (optional)
└── README.md
```

---

## 7. Integration with Ollama

### Prerequisites
- Ollama installed locally
- llama 3.2 model downloaded: `ollama pull llama2` (or llama2 equivalent)
- Ollama running on `localhost:11434`

### Ollama API Integration
```javascript
// Example: Backend calls Ollama
const response = await fetch('http://localhost:11434/api/generate', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    model: 'llama2',
    prompt: engineeredPrompt,
    stream: false
  })
});
```

---

## 8. Behavioral Rules Summary

| Rule | Details |
|------|---------|
| **Determinism** | Same input + template = Same output (idempotent) |
| **Validation** | All inputs validated before Ollama call |
| **Error Handling** | Graceful error messages to user |
| **Timeout** | 30-second response timeout per request |
| **Rate Limiting** | Max 10 concurrent requests |
| **Logging** | All requests/responses logged |
| **Privacy** | No user data stored without consent |
| **Quality** | Generated testcases must be syntactically correct |

---

## 9. Success Criteria

✅ **Functional**
- [ ] User can input text via chat UI
- [ ] System generates testcases using Ollama
- [ ] Testcases display in chat interface
- [ ] Copy-to-clipboard works
- [ ] Error messages display clearly

✅ **Technical**
- [ ] All API endpoints working
- [ ] Ollama integration functional
- [ ] Logging working
- [ ] Response time < 30 seconds
- [ ] No external API calls

✅ **Quality**
- [ ] Code is human-readable
- [ ] All functions documented
- [ ] Unit tests passing (>80% coverage)
- [ ] Integration tests passing
- [ ] Error scenarios handled

---

## 10. Next Phases

### Phase 2: Link & Architecture
- Create detailed system diagrams
- Design database schema (if needed)
- Plan folder structure and modules
- Document integration patterns

### Phase 3: Code Architecture
- Set up project scaffolding
- Create API routes
- Implement Ollama client
- Build chat UI components

### Phase 4: Implementation
- Code frontend components
- Code backend services
- Integrate Ollama
- Add error handling

### Phase 5: Testing
- Unit tests
- Integration tests
- End-to-end tests
- Performance testing

### Phase 6: Deployment
- Documentation
- Setup guides
- Deployment instructions
- User guide

---

## 11. Approval Checklist

- [ ] North Star approved
- [ ] Architecture approved
- [ ] Data schemas approved
- [ ] Behavioral rules approved
- [ ] Tech stack approved
- [ ] Folder structure approved
- [ ] **READY FOR PHASE 2: LINK & ARCHITECTURE**

---

**Blueprint Status**: 🟡 Awaiting User Approval

Please review and confirm approval to proceed to Phase 2: Link & Architecture.
