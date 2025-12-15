#!/bin/bash
set -euo pipefail

# ARDS image export script
# Builds (optional) and exports Docker images into compressed bundles for production transfer.

# -----------------------------
# Paths and defaults
# -----------------------------
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

IMAGE_TAG="${IMAGE_TAG:-$(date +%Y%m%d)}"
BACKEND_IMAGE="${BACKEND_IMAGE:-self_service-backend}"
FRONTEND_IMAGE="${FRONTEND_IMAGE:-self_service-frontend}"
POSTGRES_IMAGE="${POSTGRES_IMAGE:-postgres:15-alpine}"
REDIS_IMAGE="${REDIS_IMAGE:-redis:7-alpine}"
OUTPUT_DIR="${OUTPUT_DIR:-$PROJECT_ROOT/image-bundles}"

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
}

# -----------------------------
# Helpers
# -----------------------------
ensure_output_dir() {
  mkdir -p "$OUTPUT_DIR"
  log_info "Bundles will be saved to: $OUTPUT_DIR"
}

tag_if_missing() {
  local image=$1
  local tag=$2
  if docker image inspect "${image}:${tag}" >/dev/null 2>&1; then
    return 0
  fi

  if docker image inspect "${image}:latest" >/dev/null 2>&1; then
    log_warn "Tag '${tag}' missing for ${image}; tagging from :latest."
    docker tag "${image}:latest" "${image}:${tag}"
  else
    log_error "Image ${image} not found (neither :${tag} nor :latest). Build it first."
    exit 1
  fi
}

maybe_rebuild() {
  read -p "Rebuild backend/frontend images before export? (y/N): " rebuild
  if [[ "${rebuild:-N}" =~ ^[Yy]$ ]]; then
    log_info "Rebuilding images via docker compose..."
    docker compose build backend frontend
    log_success "Build finished."
  else
    log_info "Skipping rebuild; using existing local images."
  fi
}

export_bundle() {
  local output_file=$1
  shift
  local images=("$@")

  log_info "Exporting images to ${output_file}"
  if docker save "${images[@]}" | gzip > "${output_file}"; then
    local size
    size=$(du -h "${output_file}" | cut -f1)
    log_success "Saved bundle (${size}): ${output_file}"
  else
    log_error "Failed to export images."
    rm -f "${output_file}"
    exit 1
  fi
}

show_menu() {
  echo -e "${BLUE}==========================================${NC}"
  echo -e "${BOLD}ARDS - Export Images${NC} (tag: ${IMAGE_TAG})"
  echo -e "${BLUE}==========================================${NC}"
  echo ""
  echo " 1) Frontend only      (${FRONTEND_IMAGE}:${IMAGE_TAG})"
  echo " 2) Backend only       (${BACKEND_IMAGE}:${IMAGE_TAG})"
  echo " 3) Frontend + Backend (app bundle)"
  echo " 4) Full stack (app + Postgres + Redis)"
  echo " 0) Exit"
  echo ""
}

# -----------------------------
# Main flow
# -----------------------------
main() {
  require_docker
  ensure_output_dir
  maybe_rebuild

  show_menu
  read -p "Choose an option [0-4]: " choice

  case "$choice" in
    1)
      tag_if_missing "$FRONTEND_IMAGE" "$IMAGE_TAG"
      export_bundle "${OUTPUT_DIR}/ards-frontend-${IMAGE_TAG}.tar.gz" "${FRONTEND_IMAGE}:${IMAGE_TAG}"
      ;;
    2)
      tag_if_missing "$BACKEND_IMAGE" "$IMAGE_TAG"
      export_bundle "${OUTPUT_DIR}/ards-backend-${IMAGE_TAG}.tar.gz" "${BACKEND_IMAGE}:${IMAGE_TAG}"
      ;;
    3)
      tag_if_missing "$FRONTEND_IMAGE" "$IMAGE_TAG"
      tag_if_missing "$BACKEND_IMAGE" "$IMAGE_TAG"
      export_bundle "${OUTPUT_DIR}/ards-app-images-${IMAGE_TAG}.tar.gz" \
        "${FRONTEND_IMAGE}:${IMAGE_TAG}" \
        "${BACKEND_IMAGE}:${IMAGE_TAG}"
      ;;
    4)
      tag_if_missing "$FRONTEND_IMAGE" "$IMAGE_TAG"
      tag_if_missing "$BACKEND_IMAGE" "$IMAGE_TAG"
      export_bundle "${OUTPUT_DIR}/ards-full-images-${IMAGE_TAG}.tar.gz" \
        "${FRONTEND_IMAGE}:${IMAGE_TAG}" \
        "${BACKEND_IMAGE}:${IMAGE_TAG}" \
        "${POSTGRES_IMAGE}" \
        "${REDIS_IMAGE}"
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
  log_info "To import on the target host:"
  echo "  docker load -i <bundle.tar.gz>"
  echo "Then restart services, e.g.:"
  echo "  docker compose up -d backend frontend"
}

main "$@"
