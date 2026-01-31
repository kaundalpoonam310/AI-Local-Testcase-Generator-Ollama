#!/bin/bash
# Phase 2: Link - Complete Handshake Test Suite
# Verifies all connectivity and setup before proceeding to Phase 3

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║       PHASE 2: LINK - COMPLETE HANDSHAKE TEST SUITE        ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT" || exit 1

# Test 1: Backend Setup
echo "Test 1: Backend Setup Verification"
echo "-----------------------------------"
bash tools/test_backend_setup.sh
TEST1_RESULT=$?

echo ""
echo "Test 2: Ollama Connectivity Handshake"
echo "-------------------------------------"
python3 tools/test_ollama_handshake.py
TEST2_RESULT=$?

# Summary
echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                      TEST SUMMARY                          ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

if [ $TEST1_RESULT -eq 0 ] && [ $TEST2_RESULT -eq 0 ]; then
    echo "🟢 PHASE 2: LINK VERIFICATION - COMPLETE"
    echo ""
    echo "✅ All tests passed:"
    echo "   ✓ Backend setup verified"
    echo "   ✓ Ollama connectivity confirmed"
    echo "   ✓ Configuration files in place"
    echo "   ✓ Directory structure ready"
    echo ""
    echo "🚀 Ready to proceed to Phase 3: STYLIZE & IMPLEMENTATION"
    echo ""
    exit 0
else
    echo "🔴 PHASE 2: LINK VERIFICATION - FAILED"
    echo ""
    echo "❌ Some tests failed:"
    [ $TEST1_RESULT -ne 0 ] && echo "   ✗ Backend setup issues"
    [ $TEST2_RESULT -ne 0 ] && echo "   ✗ Ollama connectivity issues"
    echo ""
    echo "⚠️  Fix issues before proceeding to Phase 3"
    echo ""
    exit 1
fi
