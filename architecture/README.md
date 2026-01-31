# Architecture Layer 1: Technical SOPs

**Phase 3: Architect - The 3-Layer Build**

This directory contains the Standard Operating Procedures (SOPs) that define the system's deterministic behavior. Each SOP documents the logic, constraints, and edge cases before any code is written.

## Core Principle: The Golden Rule
**If logic changes, update the SOP before updating the code.**

---

## SOP Registry

### 1. [SOP-001: API Endpoint Handler](./SOP-001-API-Endpoint-Handler.md)
- **Goal**: Handle HTTP requests to /api/generate endpoint
- **Inputs**: User testcase request (language, framework, complexity)
- **Outputs**: Generated testcases (JSON format)
- **Edge Cases**: Invalid input, Ollama timeout, rate limiting

### 2. [SOP-002: Prompt Template Engine](./SOP-002-Prompt-Template-Engine.md)
- **Goal**: Select and render appropriate prompt template
- **Inputs**: Language type, framework, user request
- **Outputs**: Formatted prompt string for Ollama
- **Edge Cases**: Missing template, invalid language, malformed input

### 3. [SOP-003: Ollama Integration](./SOP-003-Ollama-Integration.md)
- **Goal**: Communicate with Ollama service
- **Inputs**: Prompt string, model selection
- **Outputs**: LLM response (raw text)
- **Edge Cases**: Service unavailable, timeout, invalid model, network error

### 4. [SOP-004: JSON Validation & Parsing](./SOP-004-JSON-Validation.md)
- **Goal**: Parse and validate Ollama output as valid JSON
- **Inputs**: Raw Ollama response text
- **Outputs**: Validated JSON testcase object
- **Edge Cases**: Malformed JSON, missing fields, invalid schema

### 5. [SOP-005: Error Handling & Recovery](./SOP-005-Error-Handling.md)
- **Goal**: Handle errors gracefully and provide meaningful feedback
- **Inputs**: Exception object, context information
- **Outputs**: Standardized error response
- **Edge Cases**: Unknown error type, cascading failures, partial results

### 6. [SOP-006: Frontend State Management](./SOP-006-Frontend-State.md)
- **Goal**: Manage UI state and user interaction flow
- **Inputs**: User actions, API responses
- **Outputs**: Updated DOM, localStorage persistence
- **Edge Cases**: Offline mode, browser storage full, concurrent requests

---

## Layer Architecture

```
┌─────────────────────────────────────────────────────┐
│ Layer 1: Architecture (You are here)                 │
│ - SOPs define logic deterministically                │
│ - Each SOP covers one concern                        │
│ - Edge cases documented                             │
└─────────────────────────────────────────────────────┘
         ↓ (defined by)
┌─────────────────────────────────────────────────────┐
│ Layer 2: Navigation (Decision Making)                │
│ - Routes requests to correct SOPs                    │
│ - Coordinates multi-SOP workflows                    │
│ - Implements retry logic                            │
└─────────────────────────────────────────────────────┘
         ↓ (executes via)
┌─────────────────────────────────────────────────────┐
│ Layer 3: Tools (Deterministic Scripts)              │
│ - Python scripts implementing SOPs                   │
│ - Atomic, testable, stateless                       │
│ - Config via .env                                    │
└─────────────────────────────────────────────────────┘
```

---

## SOP Development Workflow

1. **Define SOP** (this layer)
   - Document goal, inputs, outputs
   - List all edge cases
   - Specify error responses

2. **Create Navigation Logic** (Layer 2)
   - Map user actions to SOP calls
   - Implement routing/orchestration
   - Add retry/fallback logic

3. **Implement Tools** (Layer 3)
   - Write Python scripts
   - Add environment config
   - Unit test each tool

4. **Verify** 
   - E2E test the full flow
   - Document results
   - Update SOP if behavior changes

---

## Status: Phase 3 - Architecture Layer

✅ **Layer 1 (This)**: SOPs being created  
⏳ **Layer 2**: Navigation logic pending  
⏳ **Layer 3**: Tool implementation pending  

---

**Created**: 31 January 2026  
**Status**: In Progress  
**Next**: Create individual SOP files
