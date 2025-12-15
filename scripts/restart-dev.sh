#!/bin/bash
set -euo pipefail

# ARDS Service Restart Script
# Interactive menu for selectively restarting services

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' # No Color
BUILD_CACHE_MODE="cache"
BUILD_MODE_SELECTED=false

# Usage info
usage() {
    cat <<EOF
Usage: $(basename "$0") [options]

Options:
  -b, --build        Rebuild images before restarting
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

# Navigate to project root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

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

BUILD_FLAG=""
SHOW_HELP=false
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
    echo "  ARDS - Service Restart Menu"
    echo -e "==========================================${NC}"
    echo ""
    if [ -n "$BUILD_FLAG" ]; then
        echo -e "${YELLOW}Mode: REBUILD (--build)${NC}"
        if [ "$BUILD_MODE_SELECTED" == "true" ] && [ "$BUILD_CACHE_MODE" == "no-cache" ]; then
            echo -e "${YELLOW}Build cache: disabled (full rebuild).${NC}"
        elif [ "$BUILD_MODE_SELECTED" == "true" ]; then
            echo -e "${YELLOW}Build cache: enabled (uses Docker cache).${NC}"
        else
            echo -e "${YELLOW}Build cache: will prompt (cache = faster; no-cache = fresh).${NC}"
        fi
        echo ""
    fi
}

# Function to show menu
show_menu() {
    echo "Please select an option:"
    echo ""
    echo -e "  ${GREEN}1${NC} - Restart frontend + backend services"
    echo -e "  ${GREEN}2${NC} - Restart frontend service only"
    echo -e "  ${GREEN}3${NC} - Restart backend service only"
    echo -e "  ${GREEN}4${NC} - Restart infrastructure services (db + redis)"
    echo -e "  ${GREEN}5${NC} - Restart all services"
    echo ""
    echo -e "  ${RED}0${NC} - Exit"
    echo ""
    echo -e "${CYAN}Tip: Use './restart-dev.sh --build' to rebuild images, or '--no-cache' for a full rebuild when dependencies/Dockerfile change.${NC}"
    echo ""
}

# Build helper with cache selection
compose_build_and_up() {
    local no_deps=false
    if [ "${1:-}" == "--no-deps" ]; then
        no_deps=true
        shift
    fi

    local -a services=("$@")
    local target="all services"
    if [ ${#services[@]} -gt 0 ]; then
        target="${services[*]}"
    fi

    local -a up_flags=(-d)
    if [ "$no_deps" == "true" ]; then
        up_flags+=(--no-deps)
    fi

    if [ "$BUILD_CACHE_MODE" == "no-cache" ]; then
        echo -e "${YELLOW}Building $target without cache (full rebuild).${NC}"
        if [ ${#services[@]} -eq 0 ]; then
            $COMPOSE_CMD build --no-cache
            $COMPOSE_CMD up "${up_flags[@]}"
        else
            $COMPOSE_CMD build --no-cache "${services[@]}"
            $COMPOSE_CMD up "${up_flags[@]}" "${services[@]}"
        fi
    else
        echo -e "${YELLOW}Building $target with cache (faster incremental build).${NC}"
        if [ ${#services[@]} -eq 0 ]; then
            $COMPOSE_CMD up -d --build
        else
            # Avoid `up --build <service>` because it may rebuild dependencies (e.g. frontend depends_on backend).
            $COMPOSE_CMD build "${services[@]}"
            $COMPOSE_CMD up "${up_flags[@]}" "${services[@]}"
        fi
    fi
}

# Function to restart services with optional rebuild
restart_services() {
    local services="$1"
    local description="$2"
    local need_build=${3:-false}
    local -a service_list=()
    if [ -n "$services" ]; then
        read -r -a service_list <<< "$services"
    fi

    echo ""
    echo -e "${YELLOW}Stopping $description...${NC}"
    $COMPOSE_CMD stop "${service_list[@]}"

    echo ""
    if [ -n "$BUILD_FLAG" ] || [ "$need_build" == "true" ]; then
        select_build_cache_mode
        echo -e "${GREEN}Rebuilding and starting $description...${NC}"
        compose_build_and_up "${service_list[@]}"
    else
        echo -e "${GREEN}Starting $description...${NC}"
        $COMPOSE_CMD up -d "${service_list[@]}"
    fi

    echo ""
    echo -e "${GREEN}$description restarted successfully!${NC}"
}

# Function to ask about rebuild for frontend
ask_rebuild_frontend() {
    if [ -n "$BUILD_FLAG" ]; then
        return 0  # Already has build flag
    fi

    echo ""
    echo -e "${YELLOW}===========================================${NC}"
    echo -e "${YELLOW}  Frontend Rebuild Check${NC}"
    echo -e "${YELLOW}===========================================${NC}"
    echo ""
    echo -e "Frontend code is packaged inside Docker image."
    echo -e "If you modified frontend code (JS/CSS/HTML), you need to rebuild."
    echo ""
    read -p "Rebuild frontend image to apply code changes? [Y/n]: " rebuild

    if [[ ! "$rebuild" =~ ^[Nn]$ ]]; then
        return 0  # Yes, rebuild
    else
        return 1  # No, don't rebuild
    fi
}

# Function to ask about rebuild for backend
ask_rebuild_backend() {
    if [ -n "$BUILD_FLAG" ]; then
        return 0  # Already has build flag
    fi

    echo ""
    echo -e "${YELLOW}===========================================${NC}"
    echo -e "${YELLOW}  Backend Rebuild Check${NC}"
    echo -e "${YELLOW}===========================================${NC}"
    echo ""
    echo -e "Backend has volume mapping, but if you modified Dockerfile"
    echo -e "or requirements.txt, you need to rebuild."
    echo ""
    read -p "Rebuild backend image? [y/N]: " rebuild

    if [[ "$rebuild" =~ ^[Yy]$ ]]; then
        return 0  # Yes, rebuild
    else
        return 1  # No, don't rebuild
    fi
}

# Function to show service status
show_status() {
    echo ""
    echo -e "${CYAN}Current service status:${NC}"
    $COMPOSE_CMD ps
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

    read -p "Enter your choice [0-5]: " choice

    # Record start time after user makes choice
    local start_epoch=$(get_seconds)
    local start_time=$(get_timestamp)

    echo ""
    echo -e "${CYAN}>>> Operation started at: ${BOLD}$start_time${NC}"

    case $choice in
        1)
            echo ""
            echo -e "${CYAN}>>> Restarting frontend + backend services${NC}"

            # Check if need to rebuild frontend
            local rebuild_frontend=false
            local rebuild_backend=false

            if ask_rebuild_frontend; then
                rebuild_frontend=true
            fi

            if ask_rebuild_backend; then
                rebuild_backend=true
            fi

            echo ""
            echo -e "${YELLOW}Stopping application services...${NC}"
            $COMPOSE_CMD stop frontend backend

            echo ""
            if [ "$rebuild_frontend" == "true" ] || [ "$rebuild_backend" == "true" ]; then
                select_build_cache_mode
                local build_services=()
                [ "$rebuild_frontend" == "true" ] && build_services+=("frontend")
                [ "$rebuild_backend" == "true" ] && build_services+=("backend")

                echo -e "${GREEN}Rebuilding: ${build_services[*]}${NC}"
                # Build only the services that need rebuilding
                if [ "$BUILD_CACHE_MODE" == "no-cache" ]; then
                    $COMPOSE_CMD build --no-cache "${build_services[@]}"
                else
                    $COMPOSE_CMD build "${build_services[@]}"
                fi
                # Start ALL application services (both frontend and backend)
                $COMPOSE_CMD up -d frontend backend
            else
                echo -e "${GREEN}Starting application services (no rebuild)...${NC}"
                $COMPOSE_CMD up -d frontend backend
            fi

            perform_health_check false true
            show_status
            ;;
        2)
            echo ""
            echo -e "${CYAN}>>> Restarting frontend service${NC}"

            local rebuild_frontend=false
            if ask_rebuild_frontend; then
                rebuild_frontend=true
            fi

            echo ""
            echo -e "${YELLOW}Stopping frontend...${NC}"
            $COMPOSE_CMD stop frontend

            echo ""
            if [ "$rebuild_frontend" == "true" ]; then
                select_build_cache_mode
                echo -e "${GREEN}Rebuilding and starting frontend...${NC}"
                compose_build_and_up --no-deps frontend
            else
                echo -e "${GREEN}Starting frontend (no rebuild)...${NC}"
                $COMPOSE_CMD up -d --no-deps frontend
            fi

            echo ""
            echo -e "${CYAN}=========================================="
            echo "  Health Check"
            echo -e "==========================================${NC}"
            echo ""
            check_frontend_health
            echo ""

            show_status
            ;;
        3)
            echo ""
            echo -e "${CYAN}>>> Restarting backend service${NC}"

            local rebuild_backend=false
            if ask_rebuild_backend; then
                rebuild_backend=true
            fi

            echo ""
            echo -e "${YELLOW}Stopping backend...${NC}"
            $COMPOSE_CMD stop backend

            echo ""
            if [ "$rebuild_backend" == "true" ]; then
                select_build_cache_mode
                echo -e "${GREEN}Rebuilding and starting backend...${NC}"
                compose_build_and_up "backend"
            else
                echo -e "${GREEN}Starting backend (no rebuild)...${NC}"
                $COMPOSE_CMD up -d backend
            fi

            echo ""
            echo -e "${CYAN}=========================================="
            echo "  Health Check"
            echo -e "==========================================${NC}"
            echo ""
            check_backend_health
            echo ""

            show_status
            ;;
        4)
            echo ""
            echo -e "${CYAN}>>> Restarting infrastructure services (db + redis)${NC}"
            echo -e "${YELLOW}Note: Backend will also be restarted to ensure proper connections.${NC}"

            # Stop backend first, then infrastructure
            echo ""
            echo -e "${YELLOW}Stopping backend...${NC}"
            $COMPOSE_CMD stop backend

            echo ""
            echo -e "${YELLOW}Stopping infrastructure services...${NC}"
            $COMPOSE_CMD stop db redis

            # Start infrastructure first, then backend
            echo ""
            echo -e "${GREEN}Starting infrastructure services...${NC}"
            $COMPOSE_CMD up -d db redis

            perform_health_check true false

            echo ""
            echo -e "${GREEN}Starting backend...${NC}"
            $COMPOSE_CMD up -d backend

            echo ""
            echo -e "${CYAN}=========================================="
            echo "  Health Check - Backend"
            echo -e "==========================================${NC}"
            echo ""
            check_backend_health
            echo ""

            echo -e "${GREEN}Infrastructure and backend restarted successfully!${NC}"
            show_status
            ;;
        5)
            echo ""
            echo -e "${CYAN}>>> Restarting all services${NC}"

            # Check if need rebuild
            local need_rebuild=false
            echo ""
            echo -e "${YELLOW}===========================================${NC}"
            echo -e "${YELLOW}  Rebuild Check${NC}"
            echo -e "${YELLOW}===========================================${NC}"
            echo ""
            read -p "Rebuild all application images (frontend + backend)? [Y/n]: " rebuild

            if [[ ! "$rebuild" =~ ^[Nn]$ ]]; then
                need_rebuild=true
            fi

            echo ""
            echo -e "${YELLOW}Stopping all services...${NC}"
            $COMPOSE_CMD down

            echo ""
            if [ "$need_rebuild" == "true" ]; then
                select_build_cache_mode
                echo -e "${GREEN}Rebuilding and starting all services...${NC}"
                compose_build_and_up
            else
                echo -e "${GREEN}Starting all services (no rebuild)...${NC}"
                $COMPOSE_CMD up -d
            fi

            perform_health_check true true
            echo -e "${GREEN}All services restarted successfully!${NC}"
            show_status
            ;;
        0)
            echo ""
            echo -e "${YELLOW}Exiting...${NC}"
            exit 0
            ;;
        *)
            echo ""
            echo -e "${RED}Invalid option. Please enter 0-5.${NC}"
            exit 1
            ;;
    esac

    # Record end time and show summary
    local end_epoch=$(get_seconds)
    local end_time=$(get_timestamp)
    show_timing_summary $start_epoch $end_epoch "$start_time" "$end_time"

    echo ""
    echo -e "${CYAN}=========================================="
    echo "  Restart Complete"
    echo -e "==========================================${NC}"
}

# Run main function
main
