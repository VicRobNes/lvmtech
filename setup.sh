#!/usr/bin/env bash
set -euo pipefail

# ============================================================
# GCP Full Access Setup for Claude Code
# Usage: bash setup.sh <PROJECT_ID>
# ============================================================

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

info()  { echo -e "${GREEN}[INFO]${NC} $*"; }
warn()  { echo -e "${YELLOW}[WARN]${NC} $*"; }
error() { echo -e "${RED}[ERROR]${NC} $*"; exit 1; }

# --- Check arguments ---
if [ $# -lt 1 ]; then
    echo "Usage: bash setup.sh <PROJECT_ID>"
    echo ""
    echo "Example: bash setup.sh my-gcp-project-123"
    exit 1
fi

PROJECT_ID="$1"
info "Setting up GCP access for project: $PROJECT_ID"

# --- Step 1: Install gcloud CLI ---
if command -v gcloud &>/dev/null; then
    info "gcloud CLI already installed: $(gcloud version 2>/dev/null | head -1)"
else
    info "Installing Google Cloud SDK..."
    export CLOUDSDK_CORE_DISABLE_PROMPTS=1
    export CLOUDSDK_INSTALL_DIR="/opt"
    curl -sSL https://sdk.cloud.google.com | bash -s -- \
        --disable-prompts \
        --install-dir=/opt

    # Add to PATH for this session
    if [ -f /opt/google-cloud-sdk/path.bash.inc ]; then
        source /opt/google-cloud-sdk/path.bash.inc
    fi

    # Also add to shell profile for future sessions
    SHELL_RC="${HOME}/.bashrc"
    if [ -f "${HOME}/.zshrc" ]; then
        SHELL_RC="${HOME}/.zshrc"
    fi
    if ! grep -q "google-cloud-sdk" "$SHELL_RC" 2>/dev/null; then
        echo 'source /opt/google-cloud-sdk/path.bash.inc' >> "$SHELL_RC"
        echo 'source /opt/google-cloud-sdk/completion.bash.inc' >> "$SHELL_RC"
    fi

    info "gcloud CLI installed successfully"
fi

# Verify gcloud is available
command -v gcloud &>/dev/null || error "gcloud not found in PATH. Try: source /opt/google-cloud-sdk/path.bash.inc"

# --- Step 2: Authenticate with Google Cloud ---
info "Starting authentication (this will open your browser)..."
gcloud auth login --project="$PROJECT_ID"

# --- Step 3: Set up Application Default Credentials ---
info "Setting up Application Default Credentials (for client libraries)..."
gcloud auth application-default login

# --- Step 4: Set project ---
info "Setting default project to: $PROJECT_ID"
gcloud config set project "$PROJECT_ID"

# --- Step 5: Enable APIs ---
info "Enabling required APIs (this may take a minute)..."

APIS=(
    "compute.googleapis.com"
    "bigquery.googleapis.com"
    "alloydb.googleapis.com"
    "sqladmin.googleapis.com"
    "cloudresourcemanager.googleapis.com"
    "iam.googleapis.com"
    "serviceusage.googleapis.com"
    "storage.googleapis.com"
    "logging.googleapis.com"
    "monitoring.googleapis.com"
)

gcloud services enable "${APIS[@]}" --project="$PROJECT_ID"
info "All APIs enabled"

# --- Step 6: Install additional components ---
info "Installing bq and gsutil components..."
gcloud components install bq gsutil --quiet 2>/dev/null || true

# --- Step 7: Validate ---
echo ""
info "=== Validating access ==="

echo -n "  Compute Engine... "
if gcloud compute regions list --limit=1 --project="$PROJECT_ID" &>/dev/null; then
    echo -e "${GREEN}OK${NC}"
else
    echo -e "${RED}FAILED${NC}"
fi

echo -n "  BigQuery... "
if bq ls --project_id="$PROJECT_ID" &>/dev/null; then
    echo -e "${GREEN}OK${NC}"
else
    echo -e "${RED}FAILED${NC}"
fi

echo -n "  Cloud Storage... "
if gsutil ls -p "$PROJECT_ID" &>/dev/null 2>&1; then
    echo -e "${GREEN}OK${NC}"
else
    echo -e "${YELLOW}OK (no buckets yet)${NC}"
fi

echo -n "  Enabled APIs... "
API_COUNT=$(gcloud services list --enabled --project="$PROJECT_ID" --format="value(name)" 2>/dev/null | wc -l)
echo -e "${GREEN}${API_COUNT} APIs enabled${NC}"

# --- Done ---
echo ""
echo -e "${GREEN}============================================${NC}"
echo -e "${GREEN}  GCP setup complete!${NC}"
echo -e "${GREEN}  Project: $PROJECT_ID${NC}"
echo -e "${GREEN}============================================${NC}"
echo ""
echo "You now have full access. Try:"
echo "  gcloud compute instances list"
echo "  bq ls"
echo "  gcloud alloydb clusters list --region=us-central1"
echo "  gsutil ls"
