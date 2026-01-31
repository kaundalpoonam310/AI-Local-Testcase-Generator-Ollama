# Findings & Research

## Discovery Questions - ANSWERED ✅

### ✅ Question 1: North Star
**Singular Desired Outcome**: Local LLM Testcase Generator
- Generate test cases based on user input
- Use Ollama API with open-source model (llama 3.2)
- Store templates in code for reusability
- Deterministic, reliable output

### ✅ Question 2: Integrations
**External Services**: 
- **Ollama API** (primary LLM service)
- **Model**: llama 3.2 (open-source)
- Status: Ready for integration

### ✅ Question 3: Source of Truth
**Input Data Location**: 
- User provides input directly via UI chat interface
- No external database or file source
- Real-time, interactive input

### ✅ Question 4: Delivery Payload
**Output & Destination**:
- **Interface**: UI Chat interface
- **Interaction**: User enters input → LLM generates testcases → Display in chat
- **Format**: Generated testcases returned to UI
- **Destination**: Display in chat window, optionally save to file

### ✅ Question 5: Behavioral Rules
**System Behavior**:
- User enters input in chat
- System processes input through Ollama (llama 3.2)
- Generate testcases based on input
- Return output to user in chat interface
- Simple, deterministic flow: Input → Process → Output

## Constraints & Dependencies
- **Dependency**: Ollama must be installed and running locally
- **Dependency**: llama 3.2 model must be available in Ollama
- **Dependency**: UI Framework (React/Vue/HTML+JS) for chat interface
- **Constraint**: Deterministic output required
- **Constraint**: No external API calls (privacy-first, local-only)
- **Constraint**: Real-time response from Ollama
- **Assumption**: User provides well-formed input for testcase generation

## Tech Stack (Identified)
- **LLM Service**: Ollama (local)
- **Model**: llama 3.2
- **Frontend**: TBD (Chat UI - React/Vue/vanilla JS)
- **Backend**: TBD (API server to interface with Ollama)
- **Integration**: Ollama REST API

## Initial Findings
- Using B.L.A.S.T. protocol for systematic development
- A.N.T. 3-layer architecture for scalability
- Focus on reliability over speed
- Never guess at business logic

## Research Topics
- Ollama model capabilities and performance
- VS Code extension API requirements
- Testcase generation best practices
- LLM prompt engineering for quality output

## Awaiting Input
⏳ **Testcase generation prompt** - User to provide
