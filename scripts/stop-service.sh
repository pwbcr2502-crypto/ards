#!/bin/bash
set -euo pipefail

# ARDS Service Stop Script
# Interactive menu for selectively stopping services

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' # No Color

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
    echo "  ARDS - Service Stop Menu"
    echo -e "==========================================${NC}"
    echo ""
}

# Function to show menu
show_menu() {
    echo "Please select an option:"
    echo ""
    echo -e "  ${GREEN}1${NC} - Stop frontend + backend services"
    echo -e "  ${GREEN}2${NC} - Stop infrastructure services (db + redis)"
    echo -e "  ${GREEN}3${NC} - Stop all services"
    echo ""
    echo -e "  ${RED}0${NC} - Exit"
    echo ""
}

# Function to check if container is running
check_container_running() {
    local container=$1
    docker ps --filter "name=$container" --filter "status=running" --format "{{.Names}}" | grep -q "$container"
}

# Function to verify service stopped
verify_service_stopped() {
    local container=$1
    local service_name=$2
    local max_attempts=10
    local attempt=1

    echo -ne "  ${YELLOW}[Verifying]${NC} $service_name ($container)..."

    while [ $attempt -le $max_attempts ]; do
        if ! check_container_running "$container"; then
            echo -e "\r  ${GREEN}[STOPPED]${NC} $service_name ($container) - Container stopped"
            return 0
        fi
        sleep 1
        attempt=$((attempt + 1))
    done

    echo -e "\r  ${RED}[RUNNING]${NC} $service_name ($container) - Still running after ${max_attempts}s"
    return 1
}

# Function to stop services
stop_services() {
    local services="$1"
    local description="$2"

    echo ""
    echo -e "${YELLOW}Stopping $description...${NC}"
    $COMPOSE_CMD stop $services

    if [ $? -eq 0 ]; then
        echo ""
        echo -e "${GREEN}$description stopped successfully!${NC}"
    else
        echo ""
        echo -e "${RED}Failed to stop $description.${NC}"
        return 1
    fi
}

# Function to verify all services stopped
verify_stop_status() {
    local check_frontend=${1:-false}
    local check_backend=${2:-false}
    local check_db=${3:-false}
    local check_redis=${4:-false}

    echo ""
    echo -e "${CYAN}=========================================="
    echo "  Verifying Services Stopped"
    echo -e "==========================================${NC}"
    echo ""

    local all_stopped=true

    if [ "$check_frontend" == "true" ]; then
        verify_service_stopped "ards-frontend" "Frontend" || all_stopped=false
    fi

    if [ "$check_backend" == "true" ]; then
        verify_service_stopped "ards-backend" "Backend" || all_stopped=false
    fi

    if [ "$check_db" == "true" ]; then
        verify_service_stopped "ards-db" "PostgreSQL" || all_stopped=false
    fi

    if [ "$check_redis" == "true" ]; then
        verify_service_stopped "ards-redis" "Redis" || all_stopped=false
    fi

    echo ""

    if [ "$all_stopped" == "true" ]; then
        echo -e "${GREEN}${BOLD}All specified services have been stopped!${NC}"
        return 0
    else
        echo -e "${RED}${BOLD}Some services may still be running. Check 'docker ps' for details.${NC}"
        return 1
    fi
}

# Function to show service status
show_status() {
    echo ""
    echo -e "${CYAN}Current service status:${NC}"
    $COMPOSE_CMD ps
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
            echo -e "${CYAN}>>> Stopping frontend + backend services${NC}"
            stop_services "frontend backend" "application services (frontend + backend)"
            verify_stop_status true true false false
            show_status
            ;;
        2)
            echo ""
            echo -e "${CYAN}>>> Stopping infrastructure services (db + redis)${NC}"
            echo -e "${RED}WARNING: Stopping infrastructure will cause backend to fail!${NC}"
            read -p "Are you sure you want to continue? [y/N]: " confirm

            if [[ "$confirm" =~ ^[Yy]$ ]]; then
                # Stop backend first to avoid connection errors
                echo ""
                echo -e "${YELLOW}Stopping backend first to avoid connection errors...${NC}"
                $COMPOSE_CMD stop backend

                stop_services "db redis" "infrastructure services (db + redis)"
                verify_stop_status false true true true
                show_status
            else
                echo ""
                echo -e "${YELLOW}Operation cancelled.${NC}"
                # Still show timing for cancelled operation
                local end_epoch=$(get_seconds)
                local end_time=$(get_timestamp)
                show_timing_summary $start_epoch $end_epoch "$start_time" "$end_time"
                exit 0
            fi
            ;;
        3)
            echo ""
            echo -e "${CYAN}>>> Stopping all services${NC}"
            $COMPOSE_CMD down

            if [ $? -eq 0 ]; then
                echo ""
                echo -e "${GREEN}All services stopped successfully!${NC}"
            else
                echo ""
                echo -e "${RED}Failed to stop all services.${NC}"
            fi

            verify_stop_status true true true true
            show_status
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

    echo ""
    echo -e "${CYAN}=========================================="
    echo "  Stop Complete"
    echo -e "==========================================${NC}"
    echo ""
    echo "To restart services: ./scripts/restart.sh"
    echo "To start all services: ./scripts/start.sh"
}

# Run main function
main
