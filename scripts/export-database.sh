#!/bin/bash
set -euo pipefail

# ARDS database export script
# Backs up the Postgres database from the running container via pg_dump.

# -----------------------------
# Paths and defaults
# -----------------------------
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

CONTAINER_NAME="${CONTAINER_NAME:-ards-db}"
OUTPUT_DIR="${OUTPUT_DIR:-$PROJECT_ROOT/backups}"
TIMESTAMP="$(date +%Y%m%d-%H%M%S)"
OUTPUT_FILE="${OUTPUT_DIR}/ards-database-${TIMESTAMP}.sql"

# -----------------------------
# Colors
# -----------------------------
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

log_info()    { echo -e "${BLUE}ℹ️  $1${NC}"; }
log_success() { echo -e "${GREEN}✅ $1${NC}"; }
log_warn()    { echo -e "${YELLOW}⚠️  $1${NC}"; }
log_error()   { echo -e "${RED}❌ $1${NC}" >&2; }

# -----------------------------
# Validation
# -----------------------------
require_docker() {
  if ! command -v docker >/dev/null 2>&1; then
    log_error "Docker is not installed. Please install Docker first."
    exit 1
  fi
  if ! docker info >/dev/null 2>&1; then
    log_error "Docker daemon is not available. Start Docker and retry."
    exit 1
  fi
}

ensure_container() {
  if ! docker ps --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
    log_error "Container '${CONTAINER_NAME}' is not running."
    log_warn "Start the stack with: docker compose up -d"
    exit 1
  fi
}

# -----------------------------
# DB metadata
# -----------------------------
fetch_db_info() {
  DB_NAME=$(docker exec "${CONTAINER_NAME}" printenv POSTGRES_DB 2>/dev/null || true)
  DB_USER=$(docker exec "${CONTAINER_NAME}" printenv POSTGRES_USER 2>/dev/null || true)
  DB_NAME=${DB_NAME:-ards}
  DB_USER=${DB_USER:-ards}
  log_info "Using database '${DB_NAME}' with user '${DB_USER}'."
}

show_db_stats() {
  local table_count db_size
  table_count=$(docker exec "${CONTAINER_NAME}" psql -U "${DB_USER}" -d "${DB_NAME}" -t -c \
    "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE';" 2>/dev/null | xargs)
  db_size=$(docker exec "${CONTAINER_NAME}" psql -U "${DB_USER}" -d "${DB_NAME}" -t -c \
    "SELECT pg_size_pretty(pg_database_size('${DB_NAME}'));" 2>/dev/null | xargs)
  log_info "Tables: ${table_count:-unknown}, Size: ${db_size:-unknown}"
}

# -----------------------------
# Export
# -----------------------------
export_db() {
  mkdir -p "$OUTPUT_DIR"

  echo ""
  log_info "Exporting database to ${OUTPUT_FILE}"
  if docker exec "${CONTAINER_NAME}" pg_dump \
      -U "${DB_USER}" \
      -d "${DB_NAME}" \
      --clean \
      --if-exists \
      --no-owner \
      --no-privileges \
      > "${OUTPUT_FILE}"; then
    :
  else
    log_error "pg_dump failed; removing partial output."
    rm -f "${OUTPUT_FILE}"
    exit 1
  fi

  if [ ! -s "${OUTPUT_FILE}" ]; then
    log_error "Output file is empty. Aborting."
    rm -f "${OUTPUT_FILE}"
    exit 1
  fi

  local size lines
  size=$(du -h "${OUTPUT_FILE}" | cut -f1)
  lines=$(wc -l < "${OUTPUT_FILE}")
  log_success "Export finished. Size: ${size}, Lines: ${lines}"

  echo ""
  echo "Next steps:"
  echo "  - Copy to server: scp ${OUTPUT_FILE} <user>@<host>:/path/"
  echo "  - Restore example (on server):"
  echo "      docker exec -i ${CONTAINER_NAME} psql -U ${DB_USER} -d ${DB_NAME} < ${OUTPUT_FILE}"
}

# -----------------------------
# Main
# -----------------------------
main() {
  require_docker
  ensure_container
  fetch_db_info
  show_db_stats
  export_db
}

main "$@"
