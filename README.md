# 🧪 Local Test Case Generator

An AI-powered test case generator that uses Ollama LLM to automatically generate comprehensive test cases from user stories. Built with FastAPI backend and a dark-themed web UI.

## Features

- **AI-Powered Generation**: Uses Ollama LLM (Llama 3.2, Gemma) to generate test cases
- **User Story Input**: Accept natural language user stories and generate structured test cases
- **Priority Classification**: Automatically classifies test cases as high, medium, or low priority
- **Complete Test Structure**: Generates preconditions, test steps, and expected results
- **Dark Theme UI**: Modern, responsive dark-themed interface with smooth animations
- **Local LLM**: Runs entirely locally - no cloud dependencies
- **Copy to Clipboard**: Easy copy functionality for individual test cases

## Architecture

```
anti-gravity-ai-testcase-generator/
├── frontend/
│   └── index.html           # Single file with embedded CSS and JavaScript
├── backend/
│   ├── app.py               # FastAPI application
│   ├── requirements.txt      # Python dependencies
│   ├── routes/              # API route handlers
│   ├── services/            # Business logic
│   ├── models/              # Data models
│   ├── middleware/          # CORS and other middleware
│   ├── utils/               # Utility functions
│   └── templates/           # Email templates
└── tools/
    └── generate_test_cases.py  # Ollama LLM integration
```

## Prerequisites

- **Python 3.9+**
- **Ollama** running locally (http://localhost:11434)
- **Llama 3.2 model** installed in Ollama

## Setup

### 1. Install Ollama

Download and install Ollama from [ollama.ai](https://ollama.ai)

### 2. Pull the Llama 3.2 Model

```bash
ollama pull llama3.2
```

Or use other available models:
```bash
ollama pull gemma:7b
ollama pull gemma3:4b
```

### 3. Install Python Dependencies

```bash
cd anti-gravity-ai-testcase-generator
pip3 install fastapi uvicorn pydantic httpx python-dotenv --break-system-packages
```

Or install all requirements:
```bash
pip3 install -r backend/requirements.txt --break-system-packages
```

## Running the Project

### 1. Start Ollama (in a separate terminal)

```bash
ollama serve
```

Or just run Ollama from the application menu.

### 2. Start the Backend Server

```bash
python3 backend/app.py
```

The server will start on `http://localhost:8000`

### 3. Open the Frontend

Open your browser and navigate to:
```
file:///Users/poonamkaundal/Documents/AI_Project/AI_Project_3/AITestBatch-2026/anti-gravity-ai-testcase-generator/frontend/index.html
```

Or serve it locally:
```bash
cd frontend
python3 -m http.server 8080
# Then open http://localhost:8080
```

## Usage

1. **Enter User Story**: Type or paste your user story in the textarea
   - Example: "As a user, I want to reset my password so that I can regain access"

2. **Select Model**: Choose from available Ollama models
   - Llama 3.2 (Recommended)
   - Gemma 7B
   - Gemma3 4B
   - Gemma3 Latest

3. **Generate Test Cases**: Click "Generate Test Cases" button

4. **View Results**: Test cases appear on the right side showing:
   - Test Case ID
   - Title and Description
   - Priority Level (High/Medium/Low)
   - Preconditions
   - Step-by-step test instructions
   - Expected Results

5. **Copy Test Cases**: Click "Copy Test Case" button to copy to clipboard

## API Endpoints

### Health Check
```
GET /health
Response: {"status": "ok", "service": "Local Test Case Generator"}
```

### Generate Test Cases
```
POST /generate
Body: {
  "user_story": "string",
  "model": "llama3.2:latest"
}
```

### Available Models
```
GET /models
Response: {"models": ["llama3.2:latest", "gemma:7b", ...]}
```

## Frontend Features

- **Dark Theme**: Easy on the eyes with emerald green accents (#10b981)
- **Real-time Character Counter**: Displays character count while typing
- **Loading State**: Spinner animation during generation
- **Error Handling**: Clear error messages and recovery options
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Local Storage**: Remembers last used model selection

## Keyboard Shortcuts

- `Ctrl+Enter` (or `Cmd+Enter` on Mac): Generate test cases (when in textarea)
- Click on test case card to expand/collapse details

## Styling & Colors

### Dark Theme Palette
- Background: `#1a1a1a` (primary), `#2d2d2d` (secondary)
- Accent: `#10b981` (emerald green)
- Text: `#ffffff` (primary), `#b0b0b0` (secondary)
- Errors: `#ef4444` (red)

### Animations
- Fade in/up on page load
- Smooth hover effects on cards
- Bounce effect on buttons
- Slide animations for messages

## Troubleshooting

### "Cannot connect to backend"
- Make sure `python3 backend/app.py` is running
- Check if port 8000 is in use: `lsof -i :8000`

### "Ollama connection failed"
- Make sure Ollama is running: `ollama serve`
- Verify model is installed: `ollama list`
- Install if missing: `ollama pull llama3.2`

### "Failed to fetch" in browser
- Check browser console for detailed error
- Verify CORS is enabled in backend
- Clear browser cache and reload

### Test cases not displaying
- Check network tab in browser DevTools
- Verify response format from backend
- Check browser console for JavaScript errors

## Development

### File Structure Overview

- **index.html**: Single self-contained file with all HTML, CSS, and JavaScript
- **app.py**: FastAPI application with CORS middleware
- **generate_test_cases.py**: Ollama LLM integration and prompt engineering
- **requirements.txt**: Python package dependencies

### Modifying the UI

Edit styles within the `<style>` tag in `index.html`. CSS variables are defined in `:root`.

### Modifying Backend Logic

Edit `backend/app.py` for API endpoints and `tools/generate_test_cases.py` for test case generation logic.

## Performance Tips

- **Larger Models**: Gemma3 and Llama 3.2 give better results but are slower
- **Smaller Models**: Faster generation for quick testing
- **System Requirements**: 
  - Minimum 8GB RAM for smooth operation
  - 16GB+ recommended for faster generation
  - GPU acceleration helps significantly

## License

Open Source - Feel free to modify and distribute

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Verify all prerequisites are installed
3. Check console output for error messages
4. Ensure Ollama and backend are running

---

**Made with ❤️ using FastAPI, Ollama, and Vanilla JavaScript**
