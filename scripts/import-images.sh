#!/bin/bash
set -euo pipefail

# ARDS image import script
# Loads Docker image bundles created by scripts/export-images.sh.

# -----------------------------
# Paths and defaults
# -----------------------------
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Prefer production layout if present
PROD_ROOT_DEFAULT="/data/apps/devpm"
if [ -d "$PROD_ROOT_DEFAULT" ]; then
  PROD_ROOT="$PROD_ROOT_DEFAULT"
else
  PROD_ROOT="$PROJECT_ROOT"
fi

CONFIG_DIR="${CONFIG_DIR:-$PROD_ROOT/config}"
COMPOSE_FILE="${COMPOSE_FILE:-$CONFIG_DIR/docker-compose.prod.yml}"
ENV_FILE="${ENV_FILE:-$CONFIG_DIR/.env.production}"

# Source directory for bundles
DEFAULT_SOURCE_DIR="$PROD_ROOT/image"
FALLBACK_SOURCE_DIR="$PROJECT_ROOT/image-bundles"
if [ -d "$DEFAULT_SOURCE_DIR" ]; then
  SOURCE_DIR="${SOURCE_DIR:-$DEFAULT_SOURCE_DIR}"
else
  SOURCE_DIR="${SOURCE_DIR:-$FALLBACK_SOURCE_DIR}"
fi

BACKEND_IMAGE="${BACKEND_IMAGE:-self_service-backend}"
FRONTEND_IMAGE="${FRONTEND_IMAGE:-self_service-frontend}"
IMAGE_TAG="${IMAGE_TAG:-latest}"

cd "$PROJECT_ROOT"

# -----------------------------
# Colors
# -----------------------------
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
BOLD='\033[1m'
NC='\033[0m' # No Color

log_info()    { echo -e "${BLUE}ℹ️  $1${NC}"; }
log_success() { echo -e "${GREEN}✅ $1${NC}"; }
log_warn()    { echo -e "${YELLOW}⚠️  $1${NC}"; }
log_error()   { echo -e "${RED}❌ $1${NC}" >&2; }

require_docker() {
  if ! command -v docker >/dev/null 2>&1; then
    log_error "Docker is not installed. Please install Docker."
    exit 1
  fi
  if ! docker info >/dev/null 2>&1; then
    log_error "Docker daemon unavailable. Start Docker and retry."
    exit 1
  fi

  if [ ! -f "$COMPOSE_FILE" ]; then
    log_warn "Compose file not found at ${COMPOSE_FILE}. Restart actions will be skipped."
  fi
}

select_bundle() {
  local base_pattern=$1
  local description=$2

  echo ""
  log_info "Looking for bundles in ${SOURCE_DIR}"
  local latest
  latest=$(find "${SOURCE_DIR}" -maxdepth 1 -type f \
    \( -name "${base_pattern}" -o -name "devpm-${base_pattern}" -o -name "ards-${base_pattern}" -o -name "self_service-${base_pattern}" \) \
    -printf '%T@ %p\n' 2>/dev/null | sort -rn | head -1 | cut -d' ' -f2-)

  if [ -z "$latest" ]; then
    log_error "No bundle found matching pattern: ${pattern}"
    return 1
  fi

  echo "Suggested file (${description}): $(basename "$latest")"
  read -p "File to import [press Enter to accept]: " chosen
  chosen=${chosen:-$latest}

  if [ ! -f "$chosen" ]; then
    log_error "File does not exist: $chosen"
    return 1
  fi

  echo "$chosen"
}

import_bundle() {
  local file=$1
  log_info "Importing from bundle: $(basename "$file")"

  if [[ "$file" == *.gz ]]; then
    if ! gzip -t "$file" >/dev/null 2>&1; then
      log_error "Bundle failed gzip integrity check."
      return 1
    fi
  fi

  docker load -i "$file"
  log_success "Import completed."
}

maybe_retag_latest() {
  # Ensure :latest exists for convenience after load.
  local image=$1
  local tag=$2
  if docker image inspect "${image}:${tag}" >/dev/null 2>&1; then
    docker tag "${image}:${tag}" "${image}:latest" || true
  fi
}

maybe_restart() {
  local services=$1
  if [ ! -f "$COMPOSE_FILE" ]; then
    log_warn "Compose file missing; cannot restart automatically."
    return 0
  fi
  read -p "Restart ${services} via docker compose? (y/N): " restart
  if [[ "${restart:-N}" =~ ^[Yy]$ ]]; then
    log_info "Restarting services: ${services}"
    if command -v docker compose >/dev/null 2>&1; then
      docker compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" up -d $services
    else
      docker-compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" up -d $services
    fi
    log_success "Restart triggered."
  else
    log_info "Skipped restart. Restart manually if needed."
  fi
}

show_menu() {
  echo -e "${BLUE}==========================================${NC}"
  echo -e "${BOLD}ARDS - Import Images${NC}"
  echo -e "${BLUE}==========================================${NC}"
  echo ""
  echo "Bundles directory: ${SOURCE_DIR}"
  echo ""
  echo " 1) Frontend bundle (ards-frontend-*.tar.gz)"
  echo " 2) Backend bundle  (ards-backend-*.tar.gz)"
  echo " 3) App bundle      (frontend + backend)"
  echo " 4) Full stack      (app + Postgres + Redis)"
  echo " 0) Exit"
  echo ""
}

main() {
  require_docker
  show_menu
  read -p "Choose an option [0-4]: " choice

  case "$choice" in
    1)
      file=$(select_bundle "frontend-*.tar.gz" "frontend")
      [ -n "$file" ] || exit 1
      import_bundle "$file"
      maybe_restart "frontend"
      ;;
    2)
      file=$(select_bundle "backend-*.tar.gz" "backend")
      [ -n "$file" ] || exit 1
      import_bundle "$file"
      maybe_restart "backend"
      ;;
    3)
      file=$(select_bundle "app-images-*.tar.gz" "frontend + backend")
      [ -n "$file" ] || exit 1
      import_bundle "$file"
      maybe_retag_latest "$FRONTEND_IMAGE" "$IMAGE_TAG"
      maybe_retag_latest "$BACKEND_IMAGE" "$IMAGE_TAG"
      maybe_restart "backend frontend"
      ;;
    4)
      file=$(select_bundle "full-images-*.tar.gz" "full stack")
      [ -n "$file" ] || exit 1
      import_bundle "$file"
      maybe_restart "backend frontend"
      ;;
    0)
      log_info "Exit."
      exit 0
      ;;
    *)
      log_error "Invalid option."
      exit 1
      ;;
  esac

  echo ""
  log_success "Import finished."
  echo "Verify with: docker images | grep self_service"
}

main "$@"
