#!/bin/bash
set -euo pipefail

# ARDS Service Start Script
# Interactive menu for selectively starting services

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' # No Color
BUILD_CACHE_MODE="cache"
BUILD_MODE_SELECTED=false
BUILD_FLAG=""
SHOW_HELP=false

# Usage info
usage() {
    cat <<EOF
Usage: $(basename "$0") [options]

Options:
  -b, --build        Rebuild images before starting services
  -n, --no-cache     Rebuild without Docker cache (full rebuild)
  -h, --help         Show this help message
EOF
}

# Build mode selection (cache vs no-cache)
select_build_cache_mode() {
    if [ "$BUILD_MODE_SELECTED" == "true" ]; then
        return
    fi

    echo ""
    echo -e "${YELLOW}Choose build cache mode:${NC}"
    echo "  1) Use cache  - Faster; good for small bug fixes or UI tweaks."
    echo "  2) No cache   - Slower; use after Dockerfile/requirements/base image changes or cache issues."
    read -p "Select build mode [1-2, default 1]: " cache_choice

    if [ "$cache_choice" == "2" ]; then
        BUILD_CACHE_MODE="no-cache"
    else
        BUILD_CACHE_MODE="cache"
    fi

    BUILD_MODE_SELECTED=true
}

# Parse CLI arguments
parse_args() {
    while (($#)); do
        case "$1" in
            -b|--build)
                BUILD_FLAG="--build"
                echo -e "${YELLOW}Note: --build flag detected, images will be rebuilt.${NC}"
                ;;
            -n|--no-cache)
                BUILD_FLAG="--build"
                BUILD_CACHE_MODE="no-cache"
                BUILD_MODE_SELECTED=true
                echo -e "${YELLOW}Note: --no-cache flag detected, builds will ignore Docker cache.${NC}"
                ;;
            -h|--help)
                SHOW_HELP=true
                ;;
            *)
                echo -e "${RED}Unknown option: $1${NC}"
                usage
                exit 1
                ;;
        esac
        shift
    done
}

# Timing variables
SCRIPT_START_TIME=""
SCRIPT_END_TIME=""

# Navigate to project root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

# Check Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}Docker not found. Please install Docker first.${NC}"
    exit 1
fi

# Determine compose command
if command -v docker compose &> /dev/null; then
    COMPOSE_CMD="docker compose"
elif command -v docker-compose &> /dev/null; then
    COMPOSE_CMD="docker-compose"
elif docker compose version &> /dev/null 2>&1; then
    COMPOSE_CMD="docker compose"
elif docker-compose version &> /dev/null 2>&1; then
    COMPOSE_CMD="docker-compose"
else
    echo -e "${RED}Error: Neither docker compose nor docker-compose found.${NC}"
    exit 1
fi

# Parse CLI args
parse_args "$@"

if [ "$SHOW_HELP" == "true" ]; then
    usage
    exit 0
fi

# Function to get current timestamp
get_timestamp() {
    date "+%Y-%m-%d %H:%M:%S"
}

# Function to get seconds since epoch
get_seconds() {
    date "+%s"
}

# Function to calculate duration
calc_duration() {
    local start=$1
    local end=$2
    local diff=$((end - start))
    local minutes=$((diff / 60))
    local seconds=$((diff % 60))

    if [ $minutes -gt 0 ]; then
        echo "${minutes}m ${seconds}s"
    else
        echo "${seconds}s"
    fi
}

# Function to show header
show_header() {
    echo -e "${CYAN}=========================================="
    echo "  ARDS - Service Start Menu"
    echo -e "==========================================${NC}"
    echo ""
    echo "Working directory: $PROJECT_ROOT"
    echo ""
}

# Function to show menu
show_menu() {
    echo "Please select an option:"
    echo ""
    echo -e "  ${GREEN}1${NC} - Start all services"
    echo -e "  ${GREEN}2${NC} - Start application services (frontend + backend)"
    echo -e "  ${GREEN}3${NC} - Start infrastructure services (db + redis)"
    echo ""
    echo -e "  ${RED}0${NC} - Exit"
    echo ""
    if [ -n "$BUILD_FLAG" ]; then
        if [ "$BUILD_MODE_SELECTED" == "true" ] && [ "$BUILD_CACHE_MODE" == "no-cache" ]; then
            echo -e "${YELLOW}Note: Build cache disabled (full rebuild).${NC}"
        elif [ "$BUILD_MODE_SELECTED" == "true" ]; then
            echo -e "${YELLOW}Note: Build cache enabled (uses Docker cache).${NC}"
        else
            echo -e "${YELLOW}Note: --build flag detected, will prompt for cache/no-cache before building.${NC}"
        fi
        echo ""
    fi
}

# Build helper with cache selection
compose_build_and_up() {
    local -a services=("$@")
    local target="all services"
    if [ ${#services[@]} -gt 0 ]; then
        target="${services[*]}"
    fi

    if [ "$BUILD_CACHE_MODE" == "no-cache" ]; then
        echo -e "${YELLOW}Building $target without cache (full rebuild).${NC}"
        if [ ${#services[@]} -eq 0 ]; then
            $COMPOSE_CMD build --no-cache
            $COMPOSE_CMD up -d
        else
            $COMPOSE_CMD build --no-cache "${services[@]}"
            $COMPOSE_CMD up -d "${services[@]}"
        fi
    else
        echo -e "${YELLOW}Building $target with cache (faster incremental build).${NC}"
        if [ ${#services[@]} -eq 0 ]; then
            $COMPOSE_CMD up -d --build
        else
            $COMPOSE_CMD up -d --build "${services[@]}"
        fi
    fi
}

# Function to start services
start_services() {
    local services="$1"
    local description="$2"
    local -a service_list=()
    if [ -n "$services" ]; then
        read -r -a service_list <<< "$services"
    fi

    echo ""
    echo -e "${GREEN}Starting $description...${NC}"

    if [ -n "$BUILD_FLAG" ]; then
        select_build_cache_mode
        compose_build_and_up "${service_list[@]}"
    else
        $COMPOSE_CMD up -d "${service_list[@]}"
    fi

    if [ $? -eq 0 ]; then
        echo ""
        echo -e "${GREEN}$description started successfully!${NC}"
    else
        echo ""
        echo -e "${RED}Failed to start $description.${NC}"
        return 1
    fi
}

# Function to show service status
show_status() {
    echo ""
    echo -e "${CYAN}Current service status:${NC}"
    $COMPOSE_CMD ps
}

# Function to check if a container is running
check_container_running() {
    local container=$1
    docker ps --filter "name=$container" --filter "status=running" --format "{{.Names}}" | grep -q "$container"
}

# Function to check PostgreSQL health
check_postgres_health() {
    local max_attempts=30
    local attempt=1

    echo -ne "  ${YELLOW}[Checking]${NC} PostgreSQL (ards-db)..."

    while [ $attempt -le $max_attempts ]; do
        if docker exec ards-db pg_isready -U ards > /dev/null 2>&1; then
            echo -e "\r  ${GREEN}[  OK  ]${NC} PostgreSQL (ards-db) - Ready to accept connections"
            return 0
        fi
        sleep 1
        attempt=$((attempt + 1))
    done

    echo -e "\r  ${RED}[FAILED]${NC} PostgreSQL (ards-db) - Not responding after ${max_attempts}s"
    return 1
}

# Function to check Redis health
check_redis_health() {
    local max_attempts=20
    local attempt=1

    echo -ne "  ${YELLOW}[Checking]${NC} Redis (ards-redis)..."

    while [ $attempt -le $max_attempts ]; do
        if docker exec ards-redis redis-cli ping > /dev/null 2>&1; then
            echo -e "\r  ${GREEN}[  OK  ]${NC} Redis (ards-redis) - PONG received"
            return 0
        fi
        sleep 1
        attempt=$((attempt + 1))
    done

    echo -e "\r  ${RED}[FAILED]${NC} Redis (ards-redis) - Not responding after ${max_attempts}s"
    return 1
}

# Function to check Backend health
check_backend_health() {
    local max_attempts=60
    local attempt=1

    echo -ne "  ${YELLOW}[Checking]${NC} Backend API (ards-backend)..."

    while [ $attempt -le $max_attempts ]; do
        if ! command -v curl >/dev/null 2>&1; then
            echo -e "\r  ${RED}[FAILED]${NC} Backend API (ards-backend) - curl not installed for health check"
            return 1
        fi
        local response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8001/health 2>/dev/null)
        if [ "$response" == "200" ]; then
            echo -e "\r  ${GREEN}[  OK  ]${NC} Backend API (ards-backend) - HTTP 200 on /health"
            return 0
        fi
        sleep 1
        attempt=$((attempt + 1))
    done

    echo -e "\r  ${RED}[FAILED]${NC} Backend API (ards-backend) - Not responding after ${max_attempts}s"
    return 1
}

# Function to check Frontend health
check_frontend_health() {
    local max_attempts=30
    local attempt=1

    echo -ne "  ${YELLOW}[Checking]${NC} Frontend (ards-frontend)..."

    while [ $attempt -le $max_attempts ]; do
        if ! command -v curl >/dev/null 2>&1; then
            echo -e "\r  ${RED}[FAILED]${NC} Frontend (ards-frontend) - curl not installed for health check"
            return 1
        fi
        local response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3008 2>/dev/null)
        if [ "$response" == "200" ]; then
            echo -e "\r  ${GREEN}[  OK  ]${NC} Frontend (ards-frontend) - HTTP 200 on port 3008"
            return 0
        fi
        sleep 1
        attempt=$((attempt + 1))
    done

    echo -e "\r  ${RED}[FAILED]${NC} Frontend (ards-frontend) - Not responding after ${max_attempts}s"
    return 1
}

# Function to perform comprehensive health check
perform_health_check() {
    local check_infra=${1:-true}
    local check_app=${2:-true}

    echo ""
    echo -e "${CYAN}=========================================="
    echo "  Health Check"
    echo -e "==========================================${NC}"
    echo ""

    local all_healthy=true

    if [ "$check_infra" == "true" ]; then
        check_postgres_health || all_healthy=false
        check_redis_health || all_healthy=false
    fi

    if [ "$check_app" == "true" ]; then
        check_backend_health || all_healthy=false
        check_frontend_health || all_healthy=false
    fi

    echo ""

    if [ "$all_healthy" == "true" ]; then
        echo -e "${GREEN}${BOLD}All services are healthy!${NC}"
        return 0
    else
        echo -e "${RED}${BOLD}Some services failed health check. Please check the logs.${NC}"
        echo -e "${YELLOW}Tip: Use 'docker compose logs <service>' to view logs.${NC}"
        return 1
    fi
}

# Function to show access info
show_access_info() {
    echo ""
    echo -e "${GREEN}=========================================="
    echo "  ARDS Started Successfully!"
    echo "=========================================="
    echo ""
    echo "  Frontend:  http://localhost:3008"
    echo "  Backend:   http://localhost:8001"
    echo "  API Docs:  http://localhost:8001/docs"
    echo "  Database:  localhost:5433"
    echo ""
    echo "  Default login: admin / admin123"
    echo ""
    echo "  To stop: ./scripts/stop-service.sh"
    echo "  To restart: ./scripts/restart.sh"
    echo -e "==========================================${NC}"
}

# Function to show timing summary
show_timing_summary() {
    local start_epoch=$1
    local end_epoch=$2
    local start_time=$3
    local end_time=$4

    local duration=$(calc_duration $start_epoch $end_epoch)

    echo ""
    echo -e "${CYAN}=========================================="
    echo "  Execution Time Summary"
    echo -e "==========================================${NC}"
    echo -e "  Start Time : ${GREEN}$start_time${NC}"
    echo -e "  End Time   : ${GREEN}$end_time${NC}"
    echo -e "  Duration   : ${BOLD}${GREEN}$duration${NC}"
    echo -e "${CYAN}==========================================${NC}"
}

# Main logic
main() {
    show_header
    show_menu

    read -p "Enter your choice [0-3]: " choice

    # Record start time after user makes choice
    local start_epoch=$(get_seconds)
    local start_time=$(get_timestamp)

    echo ""
    echo -e "${CYAN}>>> Operation started at: ${BOLD}$start_time${NC}"

    case $choice in
        1)
            echo ""
            echo -e "${CYAN}>>> Starting all services${NC}"
            start_services "" "all services"
            perform_health_check true true
            show_status
            show_access_info
            ;;
        2)
            echo ""
            echo -e "${CYAN}>>> Starting application services (frontend + backend)${NC}"

            # Check if infrastructure is running
            if ! check_container_running "ards-db"; then
                echo -e "${RED}WARNING: Infrastructure services (db, redis) are not running!${NC}"
                echo -e "${YELLOW}Backend requires db and redis to function properly.${NC}"
                read -p "Start infrastructure first? [Y/n]: " start_infra

                if [[ ! "$start_infra" =~ ^[Nn]$ ]]; then
                    echo ""
                    echo -e "${GREEN}Starting infrastructure services first...${NC}"
                    $COMPOSE_CMD up -d db redis
                    perform_health_check true false
                fi
            fi

            start_services "frontend backend" "application services (frontend + backend)"
            perform_health_check false true
            show_status
            show_access_info
            ;;
        3)
            echo ""
            echo -e "${CYAN}>>> Starting infrastructure services (db + redis)${NC}"
            start_services "db redis" "infrastructure services (db + redis)"
            perform_health_check true false
            show_status
            echo ""
            echo -e "${CYAN}=========================================="
            echo "  Infrastructure Started"
            echo "=========================================="
            echo ""
            echo "  Database:  localhost:5433"
            echo "  Redis:     internal only (redis:6379)"
            echo ""
            echo "  To start app services: ./scripts/start.sh (option 2)"
            echo -e "==========================================${NC}"
            ;;
        0)
            echo ""
            echo -e "${YELLOW}Exiting...${NC}"
            exit 0
            ;;
        *)
            echo ""
            echo -e "${RED}Invalid option. Please enter 0-3.${NC}"
            exit 1
            ;;
    esac

    # Record end time and show summary
    local end_epoch=$(get_seconds)
    local end_time=$(get_timestamp)
    show_timing_summary $start_epoch $end_epoch "$start_time" "$end_time"
}

# Run main function
main
