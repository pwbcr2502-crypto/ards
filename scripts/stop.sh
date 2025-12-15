#!/bin/bash
set -euo pipefail

# ARDS Stop Script
echo "=========================================="
echo "  ARDS - Stopping Services"
echo "=========================================="

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Navigate to project root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

# Stop with Docker Compose
echo -e "${YELLOW}Stopping ARDS services...${NC}"

if [ "${1:-}" == "--clean" ]; then
    docker compose down -v
else
    docker compose down
fi

if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}=========================================="
    echo "  ARDS Stopped Successfully!"
    echo "==========================================${NC}"
else
    echo ""
    echo -e "${RED}=========================================="
    echo "  Failed to stop ARDS services"
    echo "==========================================${NC}"
    exit 1
fi

# Optional: Remove volumes
if [ "${1:-}" != "--clean" ]; then
    echo ""
    echo "To remove all data: ./stop.sh --clean"
    echo ""
fi
