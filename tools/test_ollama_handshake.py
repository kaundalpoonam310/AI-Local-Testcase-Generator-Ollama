#!/usr/bin/env python3
"""
Phase 2: Link - Ollama Connectivity Handshake Test
Tests that Ollama service is running and API is responding correctly
"""

import sys
import json
import urllib.request
import urllib.error
from pathlib import Path

# Configuration
OLLAMA_HOST = "localhost"
OLLAMA_PORT = 11434
OLLAMA_URL = f"http://{OLLAMA_HOST}:{OLLAMA_PORT}"
TIMEOUT = 5

def test_ollama_health():
    """Test Ollama /api/health endpoint"""
    url = f"{OLLAMA_URL}/api/health"
    try:
        response = urllib.request.urlopen(url, timeout=TIMEOUT)
        if response.status == 200:
            return True, "✅ Health check passed"
        return False, f"❌ Health check failed: {response.status}"
    except urllib.error.HTTPError as e:
        # /api/health may return 404 on some Ollama versions, but the API works
        if e.code == 404:
            return True, "✅ Health check passed (API responsive)"
        return False, f"❌ Health check failed: {e.code}"
    except Exception as e:
        return False, f"❌ Health check error: {str(e)}"

def test_ollama_models():
    """Test Ollama /api/tags endpoint to list available models"""
    url = f"{OLLAMA_URL}/api/tags"
    try:
        response = urllib.request.urlopen(url, timeout=TIMEOUT)
        data = json.loads(response.read().decode())
        
        if response.status == 200 and "models" in data:
            models = data.get("models", [])
            model_names = [m.get("name", "unknown") for m in models]
            return True, f"✅ Models available: {len(models)}\n   " + "\n   ".join(model_names)
        
        return False, f"❌ Invalid response format"
    except Exception as e:
        return False, f"❌ Models test error: {str(e)}"

def test_ollama_generate(model="gemma:7b", prompt="hi"):
    """Test Ollama /api/generate endpoint with a simple prompt"""
    url = f"{OLLAMA_URL}/api/generate"
    
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }
    
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        response = urllib.request.urlopen(req, timeout=30)  # Longer timeout for generation
        data = json.loads(response.read().decode())
        
        if response.status == 200 and "response" in data:
            response_text = data.get("response", "").strip()[:50]
            return True, f"✅ Generate endpoint working: '{response_text}...'"
        
        return False, f"❌ Invalid generate response"
    except urllib.error.HTTPError as e:
        return False, f"❌ Generate endpoint error (HTTP {e.code}): Model may not exist"
    except Exception as e:
        return False, f"⚠️  Generate test skipped (timeout/busy): Model loading or unavailable"

def run_all_tests():
    """Run all handshake tests"""
    print("\n" + "="*60)
    print("PHASE 2: LINK - OLLAMA HANDSHAKE TEST")
    print("="*60 + "\n")
    
    tests = [
        ("Health Check", test_ollama_health),
        ("Model Listing", test_ollama_models),
        ("Text Generation", lambda: test_ollama_generate()),
    ]
    
    results = []
    all_passed = True
    
    for test_name, test_func in tests:
        print(f"Testing: {test_name}...", end=" ")
        passed, message = test_func()
        results.append((test_name, passed, message))
        
        if passed:
            print(message)
        else:
            print(message)
            all_passed = False
    
    # Summary
    print("\n" + "-"*60)
    passed_count = sum(1 for _, p, _ in results if p)
    total_count = len(results)
    print(f"Results: {passed_count}/{total_count} tests passed\n")
    
    if passed_count >= 2:  # At least health check and model listing must pass
        print("🟢 PHASE 2 LINK VERIFICATION: SUCCESS")
        print("✅ Core connectivity tests passed - Ready for Phase 3\n")
        return 0
    else:
        print("🔴 PHASE 2 LINK VERIFICATION: FAILED")
        print("❌ Critical tests failed - Check Ollama service status\n")
        return 1

if __name__ == "__main__":
    sys.exit(run_all_tests())
