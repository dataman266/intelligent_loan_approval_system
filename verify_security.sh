#!/bin/bash

# Security Verification Script
# Run this before pushing to GitHub

echo "🔒 Security Verification Script"
echo "================================"
echo ""

FAILED=0

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check 1: API Keys
echo "1️⃣  Checking for API keys (sk-*)..."
if grep -r "sk-[a-zA-Z0-9]\{20,\}" . \
  --include="*.py" --include="*.js" --include="*.ts" --include="*.env" \
  --exclude-dir=node_modules --exclude-dir=venv --exclude-dir=.pytest_cache 2>/dev/null; then
    echo -e "${RED}❌ FAILED: API keys found in code${NC}"
    FAILED=$((FAILED+1))
else
    echo -e "${GREEN}✅ PASSED: No API keys found${NC}"
fi
echo ""

# Check 2: .env file content
echo "2️⃣  Checking .env file for placeholder values..."
if grep -q "your_api_key_here" .env 2>/dev/null; then
    echo -e "${GREEN}✅ PASSED: .env contains only placeholders${NC}"
else
    echo -e "${RED}❌ FAILED: .env may contain real credentials${NC}"
    FAILED=$((FAILED+1))
fi
echo ""

# Check 3: .gitignore exists
echo "3️⃣  Checking if .gitignore exists..."
if [ -f ".gitignore" ]; then
    echo -e "${GREEN}✅ PASSED: .gitignore exists${NC}"
else
    echo -e "${RED}❌ FAILED: .gitignore not found${NC}"
    FAILED=$((FAILED+1))
fi
echo ""

# Check 4: .env in .gitignore
echo "4️⃣  Checking if .env is in .gitignore..."
if grep -q "^\.env$" .gitignore 2>/dev/null; then
    echo -e "${GREEN}✅ PASSED: .env is in .gitignore${NC}"
else
    echo -e "${RED}❌ FAILED: .env not in .gitignore${NC}"
    FAILED=$((FAILED+1))
fi
echo ""

# Check 5: Database passwords
echo "5️⃣  Checking for hardcoded database passwords..."
if grep -r "password.*=.*['\"][^'\"]*['\"]" . \
  --include="*.py" --include="*.js" --include="*.ts" \
  --exclude-dir=node_modules --exclude-dir=venv 2>/dev/null | \
  grep -v "os.getenv\|getenv\|//\|#" | grep -v "password_here\|password_example"; then
    echo -e "${RED}❌ FAILED: Hardcoded passwords found${NC}"
    FAILED=$((FAILED+1))
else
    echo -e "${GREEN}✅ PASSED: No hardcoded passwords${NC}"
fi
echo ""

# Check 6: Environment variables usage
echo "6️⃣  Checking that credentials use os.getenv()..."
COUNT=$(grep -r "os.getenv.*API_KEY\|os.getenv.*PASSWORD" . \
  --include="*.py" --exclude-dir=node_modules --exclude-dir=venv 2>/dev/null | wc -l)
if [ $COUNT -gt 0 ]; then
    echo -e "${GREEN}✅ PASSED: Found $COUNT environment variable uses${NC}"
else
    echo -e "${YELLOW}⚠️  WARNING: No environment variable usage found (may be expected)${NC}"
fi
echo ""

# Check 7: Git status
echo "7️⃣  Checking git status..."
if git status > /dev/null 2>&1; then
    if ! git status --short | grep -q "\.env"; then
        echo -e "${GREEN}✅ PASSED: .env files are not staged${NC}"
    else
        echo -e "${RED}❌ FAILED: .env files are staged for commit${NC}"
        FAILED=$((FAILED+1))
    fi
else
    echo -e "${YELLOW}⚠️  WARNING: Not a git repository${NC}"
fi
echo ""

# Check 8: .env.example exists
echo "8️⃣  Checking if .env.example exists..."
if [ -f ".env.example" ]; then
    echo -e "${GREEN}✅ PASSED: .env.example exists${NC}"
else
    echo -e "${YELLOW}⚠️  WARNING: .env.example not found${NC}"
fi
echo ""

# Summary
echo "================================"
if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✅ ALL CHECKS PASSED${NC}"
    echo -e "${GREEN}Safe to push to GitHub!${NC}"
    exit 0
else
    echo -e "${RED}❌ $FAILED CHECK(S) FAILED${NC}"
    echo -e "${RED}Do NOT push to GitHub until all checks pass!${NC}"
    exit 1
fi
