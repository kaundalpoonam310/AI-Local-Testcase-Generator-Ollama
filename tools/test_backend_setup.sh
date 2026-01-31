#!/bin/bash
# Phase 2: Link - Backend Setup Verification
# Tests that backend dependencies and configuration are ready

echo ""
echo "============================================================"
echo "PHASE 2: LINK - BACKEND SETUP VERIFICATION"
echo "============================================================"
echo ""

# Check if Python is available
echo "Testing: Python Installation..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✅ $PYTHON_VERSION available"
else
    echo "❌ Python3 not found"
    exit 1
fi

# Check if requirements.txt exists
echo ""
echo "Testing: Requirements File..."
if [ -f "backend/requirements.txt" ]; then
    echo "✅ backend/requirements.txt found"
    echo "   Dependencies listed:"
    grep -E "^[a-zA-Z]" backend/requirements.txt | sed 's/^/   - /' | head -10
else
    echo "❌ backend/requirements.txt not found"
    exit 1
fi

# Check if .env file exists
echo ""
echo "Testing: Environment Configuration..."
if [ -f "backend/.env" ]; then
    echo "✅ backend/.env configuration file found"
    echo "   Configuration:"
    grep -E "^OLLAMA_|^API_" backend/.env | sed 's/^/   - /' | head -5
else
    echo "❌ backend/.env not found"
    exit 1
fi

# Check directory structure
echo ""
echo "Testing: Directory Structure..."
REQUIRED_DIRS=(
    "backend/routes"
    "backend/services"
    "backend/models"
    "backend/templates"
    "backend/middleware"
    "backend/utils"
    "frontend/js"
    "frontend/css"
    "tools"
)

ALL_DIRS_OK=true
for dir in "${REQUIRED_DIRS[@]}"; do
    if [ -d "$dir" ]; then
        echo "✅ $dir exists"
    else
        echo "❌ $dir missing"
        ALL_DIRS_OK=false
    fi
done

echo ""
echo "------------------------------------------------------------"

if [ "$ALL_DIRS_OK" = true ]; then
    echo "🟢 PHASE 2 LINK VERIFICATION: SUCCESS"
    echo "✅ All backend setup requirements met"
    echo ""
    exit 0
else
    echo "🔴 PHASE 2 LINK VERIFICATION: FAILED"
    echo "❌ Some directories are missing"
    echo ""
    exit 1
fi
