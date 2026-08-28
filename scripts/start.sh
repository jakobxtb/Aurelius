#!/usr/bin/env bash
#
# Aurelius - Development Startup Script
#
# This script starts both the backend API server and frontend dev server.
# The frontend will be available at http://localhost:3000
# The API will be available at http://localhost:8000
# API docs will be available at http://localhost:8000/docs
#
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[0;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}"
echo "  ╔═══════════════════════════════════════════╗"
echo "  ║           Aurelius Development            ║"
echo "  ║   Portfolio Intelligence & Analytics      ║"
echo "  ╚═══════════════════════════════════════════╝"
echo -e "${NC}"

# Check Python version
PYTHON_CMD=""
for candidate in python3.13 python3.12 python3.11 python3; do
    if command -v "$candidate" &>/dev/null; then
        version=$($candidate --version 2>&1 | awk '{print $2}')
        major=$(echo "$version" | cut -d. -f1)
        minor=$(echo "$version" | cut -d. -f2)
        if [ "$major" -ge 3 ] && [ "$minor" -ge 11 ]; then
            PYTHON_CMD="$candidate"
            break
        fi
    fi
done
if [ -z "$PYTHON_CMD" ]; then
    echo -e "${RED}Error: Python 3.11+ not found${NC}"
    echo "Please install Python 3.11 or later"
    exit 1
fi

PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | awk '{print $2}')
echo -e "${GREEN}✓ Python ${PYTHON_VERSION}${NC}"

# Check Node
if ! command -v node &>/dev/null; then
    echo -e "${RED}Error: Node.js not found${NC}"
    echo "Please install Node.js 18+"
    exit 1
fi

NODE_VERSION=$(node --version)
echo -e "${GREEN}✓ Node.js ${NODE_VERSION}${NC}"

# Setup backend virtual environment
VENV_DIR="${PROJECT_ROOT}/.venv"
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${YELLOW}Creating Python virtual environment...${NC}"
    $PYTHON_CMD -m venv "$VENV_DIR"
fi

source "$VENV_DIR/bin/activate"

# Install backend dependencies
echo -e "${YELLOW}Installing backend dependencies...${NC}"
pip install -e ".[dev]" --quiet 2>/dev/null

# Install frontend dependencies
echo -e "${YELLOW}Installing frontend dependencies...${NC}"
cd "${PROJECT_ROOT}/frontend"
npm install --silent 2>/dev/null

echo ""
echo -e "${GREEN}All dependencies installed.${NC}"
echo ""

# Start backend in background
echo -e "${BLUE}Starting backend API server on port 8000...${NC}"
cd "$PROJECT_ROOT"
uvicorn aurelius.api.app:create_app --factory --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

# Wait for backend to start
sleep 2

# Start frontend
echo -e "${BLUE}Starting frontend dev server on port 3000...${NC}"
cd "${PROJECT_ROOT}/frontend"
npm run dev &
FRONTEND_PID=$!

echo ""
echo -e "${GREEN}╔═══════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║         Aurelius is running!               ║${NC}"
echo -e "${GREEN}╠═══════════════════════════════════════════╣${NC}"
echo -e "${GREEN}║  Frontend:  http://localhost:3000          ║${NC}"
echo -e "${GREEN}║  API:       http://localhost:8000          ║${NC}"
echo -e "${GREEN}║  API Docs:  http://localhost:8000/docs     ║${NC}"
echo -e "${GREEN}║                                           ║${NC}"
echo -e "${GREEN}║  Press Ctrl+C to stop all services         ║${NC}"
echo -e "${GREEN}╚═══════════════════════════════════════════╝${NC}"
echo ""

# Cleanup on exit
cleanup() {
    echo -e "\n${YELLOW}Shutting down...${NC}"
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    wait $BACKEND_PID 2>/dev/null
    wait $FRONTEND_PID 2>/dev/null
    echo -e "${GREEN}All services stopped.${NC}"
}

trap cleanup EXIT INT TERM

# Wait for either process to exit
wait
