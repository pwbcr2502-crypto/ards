#!/bin/bash
set -euo pipefail

# ARDS Service Restart Script - Production Environment
# Interactive menu for selectively restarting services
# Differences from restart-dev.sh:
# - Default NO rebuild (interactive prompt)
# - Default use cache for builds
# - Longer health check timeouts
# - Optional log file output
# - Stricter error handling

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' # No Color

BUILD_FLAG=""
BUILD_CACHE_MODE="cache"
LOG_FILE=""
SHOW_HELP=false

# Health check timeouts (longer for production stability)
POSTGRES_TIMEOUT=60
REDIS_TIMEOUT=40
BACKEND_TIMEOUT=120
FRONTEND_TIMEOUT=60

# Usage info
usage() {
    cat <<EOF
Usage: $(basename "$0") [options]

ARDS Production Restart Script (Interactive)

Options:
  -l, --log <file>   Output to log file (in addition to console)
  -h, --help         Show this help message

Examples:
  $(basename "$0")                         # Interactive menu
  $(basename "$0") -l /var/log/ards.log    # With logging

Note: Production environment. Rebuild options are selected interactively.
EOF
}

# Logging function
log() {
    local msg="[$(date '+%Y-%m-%d %H:%M:%S')] $1"
    echo -e "$msg"
    if [ -n "$LOG_FILE" ]; then
        echo -e "$msg" | sed 's/\x1b\[[0-9;]*m//g' >> "$LOG_FILE"
    fi
}

# Parse CLI arguments
parse_args() {
    while (($#)); do
        case "$1" in
            -l|--log)
                shift
                if [ -z "${1:-}" ]; then
                    echo -e "${RED}Error: --log requires a file path${NC}"
                    exit 1
                fi
                LOG_FILE="$1"
                # Create log file directory if needed
                mkdir -p "$(dirname "$LOG_FILE")" 2>/dev/null || true
                log "${GREEN}Logging to: $LOG_FILE${NC}"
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

# Interactive rebuild selection
select_rebuild_mode() {
    echo ""
    echo -e "${CYAN}===========================================${NC}"
    echo -e "${CYAN}  Build Mode Selection${NC}"
    echo -e "${CYAN}===========================================${NC}"
    echo ""
    echo "Do you want to rebuild Docker images?"
    echo ""
    echo -e "  ${GREEN}1${NC} - No rebuild (just restart)"
    echo -e "      ${YELLOW}Use when:${NC} Config changes, env vars, or just need a restart."
    echo ""
    echo -e "  ${GREEN}2${NC} - Rebuild with cache (incremental)"
    echo -e "      ${YELLOW}Use when:${NC} Source code changed (JS/CSS/Python files)."
    echo ""
    echo -e "  ${GREEN}3${NC} - Rebuild without cache (full rebuild)"
    echo -e "      ${YELLOW}Use when:${NC} Dockerfile, requirements.txt, package.json, or"
    echo -e "                 base image changed; or build cache is corrupted."
    echo ""
    read -p "Select build mode [1-3, default 1]: " build_choice

    case "${build_choice:-1}" in
        1)
            BUILD_FLAG=""
            BUILD_CACHE_MODE="cache"
            log "${GREEN}Mode: RESTART ONLY (no rebuild)${NC}"
            ;;
        2)
            BUILD_FLAG="--build"
            BUILD_CACHE_MODE="cache"
            log "${YELLOW}Mode: REBUILD with cache${NC}"
            ;;
        3)
            BUILD_FLAG="--build"
            BUILD_CACHE_MODE="no-cache"
            log "${YELLOW}Mode: REBUILD without cache (full rebuild)${NC}"
            ;;
        *)
            BUILD_FLAG=""
            BUILD_CACHE_MODE="cache"
            log "${GREEN}Mode: RESTART ONLY (no rebuild)${NC}"
            ;;
    esac
    echo ""
}

# Navigate to project root (prefer production layout)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
PROD_ROOT_DEFAULT="/data/apps/devpm"
if [ -d "$PROD_ROOT_DEFAULT" ]; then
    PROJECT_ROOT="$PROD_ROOT_DEFAULT"
fi
cd "$PROJECT_ROOT"

COMPOSE_FILE_DEFAULT="$PROJECT_ROOT/config/docker-compose.prod.yml"
ENV_FILE_DEFAULT="$PROJECT_ROOT/config/.env.production"
COMPOSE_FILE="${COMPOSE_FILE:-$COMPOSE_FILE_DEFAULT}"
ENV_FILE="${ENV_FILE:-$ENV_FILE_DEFAULT}"

if command -v docker compose &> /dev/null; then
    COMPOSE_BIN="docker compose"
elif command -v docker-compose &> /dev/null; then
    COMPOSE_BIN="docker-compose"
else
    echo -e "${RED}Error: Neither docker compose nor docker-compose found.${NC}"
    exit 1
fi

if [ ! -f "$COMPOSE_FILE" ]; then
    echo -e "${RED}Compose file not found: $COMPOSE_FILE${NC}"
    exit 1
fi

COMPOSE_CMD=("$COMPOSE_BIN" -f "$COMPOSE_FILE" --env-file "$ENV_FILE")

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
    log "${CYAN}=========================================="
    log "  ARDS - Production Restart Menu"
    log "==========================================${NC}"
    log ""
}

# Function to show menu
show_menu() {
    echo "Please select which service(s) to restart:"
    echo ""
    echo -e "  ${GREEN}1${NC} - Restart frontend + backend services"
    echo -e "  ${GREEN}2${NC} - Restart frontend service only"
    echo -e "  ${GREEN}3${NC} - Restart backend service only"
    echo -e "  ${GREEN}4${NC} - Restart infrastructure services (db + redis)"
    echo -e "  ${GREEN}5${NC} - Restart all services"
    echo ""
    echo -e "  ${RED}0${NC} - Exit"
    echo ""
}

# Build helper (production: always use cache unless -n specified)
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
        log "${YELLOW}Building $target without cache (full rebuild).${NC}"
        if [ ${#services[@]} -eq 0 ]; then
            "${COMPOSE_CMD[@]}" build --no-cache
            "${COMPOSE_CMD[@]}" up "${up_flags[@]}"
        else
            "${COMPOSE_CMD[@]}" build --no-cache "${services[@]}"
            "${COMPOSE_CMD[@]}" up "${up_flags[@]}" "${services[@]}"
        fi
    else
        log "${YELLOW}Building $target with cache (faster incremental build).${NC}"
        if [ ${#services[@]} -eq 0 ]; then
            "${COMPOSE_CMD[@]}" up -d --build
        else
            # Avoid `up --build <service>` because it may rebuild dependencies (e.g. frontend depends_on backend).
            "${COMPOSE_CMD[@]}" build "${services[@]}"
            "${COMPOSE_CMD[@]}" up "${up_flags[@]}" "${services[@]}"
        fi
    fi
}

# Function to restart services (production: no rebuild by default)
restart_services() {
    local services="$1"
    local description="$2"
    local -a service_list=()
    if [ -n "$services" ]; then
        read -r -a service_list <<< "$services"
    fi

    log ""
    log "${YELLOW}Stopping $description...${NC}"
    "${COMPOSE_CMD[@]}" stop "${service_list[@]}"

    log ""
    if [ -n "$BUILD_FLAG" ]; then
        log "${GREEN}Rebuilding and starting $description...${NC}"
        compose_build_and_up "${service_list[@]}"
    else
        log "${GREEN}Starting $description...${NC}"
        "${COMPOSE_CMD[@]}" up -d "${service_list[@]}"
    fi

    log ""
    log "${GREEN}$description restarted successfully!${NC}"
}

# Function to show service status
show_status() {
    log ""
    log "${CYAN}Current service status:${NC}"
    "${COMPOSE_CMD[@]}" ps
}

# Function to check PostgreSQL health (production: longer timeout)
check_postgres_health() {
    local max_attempts=$POSTGRES_TIMEOUT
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

# Function to check Redis health (production: longer timeout)
check_redis_health() {
    local max_attempts=$REDIS_TIMEOUT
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

# Function to check Backend health (production: longer timeout)
check_backend_health() {
    local max_attempts=$BACKEND_TIMEOUT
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

# Function to check Frontend health (production: longer timeout)
check_frontend_health() {
    local max_attempts=$FRONTEND_TIMEOUT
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

    log ""
    log "${CYAN}=========================================="
    log "  Health Check"
    log "==========================================${NC}"
    log ""

    local all_healthy=true

    if [ "$check_infra" == "true" ]; then
        check_postgres_health || all_healthy=false
        check_redis_health || all_healthy=false
    fi

    if [ "$check_app" == "true" ]; then
        check_backend_health || all_healthy=false
        check_frontend_health || all_healthy=false
    fi

    log ""

    if [ "$all_healthy" == "true" ]; then
        log "${GREEN}${BOLD}All services are healthy!${NC}"
        return 0
    else
        log "${RED}${BOLD}Some services failed health check. Please check the logs.${NC}"
        log "${YELLOW}Tip: Use 'docker compose logs <service>' to view logs.${NC}"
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

    log ""
    log "${CYAN}=========================================="
    log "  Execution Time Summary"
    log "==========================================${NC}"
    log "  Start Time : ${GREEN}$start_time${NC}"
    log "  End Time   : ${GREEN}$end_time${NC}"
    log "  Duration   : ${BOLD}${GREEN}$duration${NC}"
    log "${CYAN}==========================================${NC}"
}

# Main logic
main() {
    show_header
    show_menu

    read -p "Enter your choice [0-5]: " choice

    # Exit early if user chooses 0
    if [ "$choice" == "0" ]; then
        log ""
        log "${YELLOW}Exiting...${NC}"
        exit 0
    fi

    # Validate choice
    if ! [[ "$choice" =~ ^[1-5]$ ]]; then
        log ""
        log "${RED}Invalid option. Please enter 0-5.${NC}"
        exit 1
    fi

    # Interactive rebuild mode selection
    select_rebuild_mode

    # Record start time after user makes all choices
    local start_epoch=$(get_seconds)
    local start_time=$(get_timestamp)

    log ""
    log "${CYAN}>>> Operation started at: ${BOLD}$start_time${NC}"

    case $choice in
        1)
            log ""
            log "${CYAN}>>> Restarting frontend + backend services${NC}"

            log ""
            log "${YELLOW}Stopping application services...${NC}"
            "${COMPOSE_CMD[@]}" stop frontend backend

            log ""
            if [ -n "$BUILD_FLAG" ]; then
                log "${GREEN}Rebuilding and starting services...${NC}"
                compose_build_and_up "frontend" "backend"
            else
                log "${GREEN}Starting application services...${NC}"
                "${COMPOSE_CMD[@]}" up -d frontend backend
            fi

            perform_health_check false true
            show_status
            ;;
        2)
            log ""
            log "${CYAN}>>> Restarting frontend service${NC}"

            log ""
            log "${YELLOW}Stopping frontend...${NC}"
            "${COMPOSE_CMD[@]}" stop frontend

            log ""
            if [ -n "$BUILD_FLAG" ]; then
                log "${GREEN}Rebuilding and starting frontend...${NC}"
                compose_build_and_up --no-deps frontend
            else
                log "${GREEN}Starting frontend...${NC}"
                "${COMPOSE_CMD[@]}" up -d --no-deps frontend
            fi

            log ""
            log "${CYAN}=========================================="
            log "  Health Check"
            log "==========================================${NC}"
            log ""
            check_frontend_health
            log ""

            show_status
            ;;
        3)
            log ""
            log "${CYAN}>>> Restarting backend service${NC}"

            log ""
            log "${YELLOW}Stopping backend...${NC}"
            "${COMPOSE_CMD[@]}" stop backend

            log ""
            if [ -n "$BUILD_FLAG" ]; then
                log "${GREEN}Rebuilding and starting backend...${NC}"
                compose_build_and_up "backend"
            else
                log "${GREEN}Starting backend...${NC}"
                "${COMPOSE_CMD[@]}" up -d backend
            fi

            log ""
            log "${CYAN}=========================================="
            log "  Health Check"
            log "==========================================${NC}"
            log ""
            check_backend_health
            log ""

            show_status
            ;;
        4)
            log ""
            log "${CYAN}>>> Restarting infrastructure services (db + redis)${NC}"
            log "${YELLOW}Note: Backend will also be restarted to ensure proper connections.${NC}"

            # Stop backend first, then infrastructure
            log ""
            log "${YELLOW}Stopping backend...${NC}"
            "${COMPOSE_CMD[@]}" stop backend

            log ""
            log "${YELLOW}Stopping infrastructure services...${NC}"
            "${COMPOSE_CMD[@]}" stop db redis

            # Start infrastructure first, then backend
            log ""
            log "${GREEN}Starting infrastructure services...${NC}"
            "${COMPOSE_CMD[@]}" up -d db redis

            perform_health_check true false

            log ""
            log "${GREEN}Starting backend...${NC}"
            "${COMPOSE_CMD[@]}" up -d backend

            log ""
            log "${CYAN}=========================================="
            log "  Health Check - Backend"
            log "==========================================${NC}"
            log ""
            check_backend_health
            log ""

            log "${GREEN}Infrastructure and backend restarted successfully!${NC}"
            show_status
            ;;
        5)
            log ""
            log "${CYAN}>>> Restarting all services${NC}"

            log ""
            log "${YELLOW}Stopping all services...${NC}"
            "${COMPOSE_CMD[@]}" down

            log ""
            if [ -n "$BUILD_FLAG" ]; then
                log "${GREEN}Rebuilding and starting all services...${NC}"
                compose_build_and_up
            else
                log "${GREEN}Starting all services...${NC}"
                "${COMPOSE_CMD[@]}" up -d
            fi

            perform_health_check true true
            log "${GREEN}All services restarted successfully!${NC}"
            show_status
            ;;
    esac

    # Record end time and show summary
    local end_epoch=$(get_seconds)
    local end_time=$(get_timestamp)
    show_timing_summary $start_epoch $end_epoch "$start_time" "$end_time"

    log ""
    log "${CYAN}=========================================="
    log "  Production Restart Complete"
    log "==========================================${NC}"
}

# Run main function
main
