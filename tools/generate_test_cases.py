"""
Layer 3: Tool - Generate Test Cases
Implements: SOP-003 (Ollama Integration) + SOP-004 (JSON Validation)
"""

import os
import json
import re
import urllib.request
import urllib.error
from typing import Dict, Any, List
from datetime import datetime

# Configuration from environment
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "localhost")
OLLAMA_PORT = int(os.getenv("OLLAMA_PORT", "11434"))
OLLAMA_URL = f"http://{OLLAMA_HOST}:{OLLAMA_PORT}"
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "30"))


def get_prompt_template(user_story: str, model: str) -> str:
    """
    Create a prompt template for test case generation.
    Implements SOP-002: Prompt Template Engine
    """
    prompt = f"""You are an expert test case generator. Your task is to create comprehensive test cases based on the following user story.

User Story:
{user_story}

Requirements:
1. Generate AT LEAST 3 test cases
2. Each test case MUST be a valid JSON object with these exact fields:
   - "id": unique identifier (test_001, test_002, etc.)
   - "title": test case title
   - "description": what the test verifies
   - "steps": array of steps to execute
   - "expected_result": expected outcome
   - "priority": "high", "medium", or "low"

3. Return ONLY a valid JSON array, no markdown, no explanations
4. Make test cases comprehensive covering happy path, edge cases, and error scenarios

Example format:
[
  {{
    "id": "test_001",
    "title": "User can reset password with valid email",
    "description": "Verify user receives password reset email when requesting reset with valid email address",
    "steps": ["Navigate to login page", "Click 'Forgot Password'", "Enter valid email", "Click 'Submit'"],
    "expected_result": "Password reset email sent successfully",
    "priority": "high"
  }}
]

Now generate test cases for the above user story:"""
    
    return prompt


def call_ollama(prompt: str, model: str = "llama3.2:latest") -> Dict[str, Any]:
    """
    Call Ollama API to generate response.
    Implements SOP-003: Ollama Integration
    """
    try:
        url = f"{OLLAMA_URL}/api/generate"
        
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "temperature": 0.7,
            "top_k": 40,
            "top_p": 0.9
        }
        
        # Make request with urllib
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        
        response = urllib.request.urlopen(req, timeout=OLLAMA_TIMEOUT)
        data = json.loads(response.read().decode())
        
        if "response" in data:
            return {
                "success": True,
                "response": data["response"],
                "model": data.get("model", model),
                "duration_ms": data.get("total_duration", 0) // 1_000_000
            }
        else:
            return {
                "success": False,
                "error": "No response field in Ollama output"
            }
                
    except urllib.error.URLError as e:
        return {
            "success": False,
            "error": f"Cannot connect to Ollama at {OLLAMA_URL}: {str(e)}"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Ollama error: {str(e)}"
        }


def extract_json_from_response(text: str) -> List[Dict[str, Any]]:
    """
    Extract JSON array from Ollama response text.
    Handles various formats: pure JSON, markdown code blocks, etc.
    """
    # Pattern 1: Look for JSON array in markdown code block
    markdown_match = re.search(r'```(?:json)?\s*(\[[\s\S]*?\])\s*```', text)
    if markdown_match:
        json_text = markdown_match.group(1)
    else:
        # Pattern 2: Look for JSON array directly
        array_match = re.search(r'\[[\s\S]*\]', text)
        if array_match:
            json_text = array_match.group(0)
        else:
            raise ValueError("No JSON array found in response")
    
    return json.loads(json_text)


def validate_test_case(test_case: Dict[str, Any]) -> bool:
    """
    Validate test case against schema.
    Implements SOP-004: JSON Validation & Parsing
    """
    required_fields = ["id", "title", "description", "steps", "expected_result", "priority"]
    
    # Check required fields
    for field in required_fields:
        if field not in test_case:
            return False
    
    # Validate types
    if not isinstance(test_case.get("id"), str):
        return False
    if not isinstance(test_case.get("title"), str):
        return False
    if not isinstance(test_case.get("description"), str):
        return False
    if not isinstance(test_case.get("steps"), list):
        return False
    if not isinstance(test_case.get("expected_result"), str):
        return False
    
    # Validate priority enum
    if test_case.get("priority") not in ["high", "medium", "low"]:
        return False
    
    # Validate content constraints
    if len(test_case.get("title", "")) < 1 or len(test_case.get("title", "")) > 200:
        return False
    if len(test_case.get("description", "")) < 1 or len(test_case.get("description", "")) > 1000:
        return False
    if len(test_case.get("steps", [])) < 1:
        return False
    
    return True


def generate_test_cases(user_story: str, model: str = "llama3.2:latest") -> Dict[str, Any]:
    """
    Main function: Generate test cases for a user story.
    Orchestrates SOP-002, SOP-003, and SOP-004.
    
    Args:
        user_story: Description of what to test
        model: Ollama model to use (default: llama3.2:latest)
    
    Returns:
        Dict with test cases or error details
    """
    
    # Step 1: Validate input (SOP-001: API validation)
    if not user_story or len(user_story) < 10:
        return {
            "error": "User story too short (minimum 10 characters)",
            "status": "error"
        }
    
    if len(user_story) > 5000:
        return {
            "error": "User story too long (maximum 5000 characters)",
            "status": "error"
        }
    
    # Step 2: Generate prompt (SOP-002: Template Engine)
    prompt = get_prompt_template(user_story, model)
    
    # Step 3: Call Ollama (SOP-003: Ollama Integration)
    ollama_result = call_ollama(prompt, model)
    
    if not ollama_result.get("success"):
        return {
            "error": ollama_result.get("error", "Unknown Ollama error"),
            "status": "error"
        }
    
    # Step 4: Parse and validate JSON (SOP-004: JSON Validation)
    try:
        test_cases = extract_json_from_response(ollama_result["response"])
    except (json.JSONDecodeError, ValueError) as e:
        return {
            "error": f"Failed to parse test cases: {str(e)}",
            "status": "error",
            "raw_response": ollama_result["response"][:200]
        }
    
    # Step 5: Validate each test case
    validated_cases = []
    invalid_count = 0
    
    for test_case in test_cases:
        if validate_test_case(test_case):
            validated_cases.append(test_case)
        else:
            invalid_count += 1
    
    if not validated_cases:
        return {
            "error": f"No valid test cases generated. {invalid_count} cases failed validation",
            "status": "error"
        }
    
    # Step 6: Return success response
    return {
        "status": "success",
        "test_cases": validated_cases,
        "count": len(validated_cases),
        "invalid_count": invalid_count,
        "model": model,
        "generated_at": datetime.now().isoformat(),
        "processing_time_ms": ollama_result.get("duration_ms", 0)
    }


if __name__ == "__main__":
    # Test the tool
    test_story = "As a user, I want to reset my password so that I can regain access to my account if I forget my password"
    result = generate_test_cases(test_story, "llama3.2:latest")
    print(json.dumps(result, indent=2))
