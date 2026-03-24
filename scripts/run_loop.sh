#!/bin/bash
# run_loop.sh - Loop Claude Code calls for automated development cycles
# Usage: ./run_loop.sh <iterations>
# Example: ./run_loop.sh 5

set -e

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
SESSION_PROMPT_PATH="$PROJECT_ROOT/config/prompts/session_prompt.txt"
PROGRESS_FILE="$PROJECT_ROOT/claude-progress.txt"
LOG_FILE="$PROJECT_ROOT/loop-run.log"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m' # No Color

# Logging function
log() {
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo "[$timestamp] $1" >> "$LOG_FILE"
}

# Print functions
print_info() { echo -e "${CYAN}[INFO]${NC} $1"; }
print_success() { echo -e "${GREEN}[OK]${NC} $1"; }
print_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
print_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# Main script
clear

echo ""
echo -e "${MAGENTA}========================================${NC}"
echo -e "${MAGENTA}  Claude Code Loop Runner${NC}"
echo -e "${MAGENTA}========================================${NC}"
echo ""

# Validate arguments
if [ -z "$1" ]; then
    print_error "Usage: $0 <iterations>"
    print_info "Example: $0 5"
    exit 1
fi

ITERATIONS="$1"

# Validate iterations is a number
if ! [[ "$ITERATIONS" =~ ^[0-9]+$ ]]; then
    print_error "Iterations must be a positive integer"
    exit 1
fi

if [ "$ITERATIONS" -le 0 ]; then
    print_error "Iterations must be greater than 0"
    exit 1
fi

# Check if session prompt exists
if [ ! -f "$SESSION_PROMPT_PATH" ]; then
    print_error "Session prompt file not found: $SESSION_PROMPT_PATH"
    exit 1
fi

# Read session prompt
SESSION_PROMPT=$(cat "$SESSION_PROMPT_PATH")

# Initialize log
START_TIME=$(date '+%Y-%m-%d %H:%M:%S')
log "========================================"
log "Loop run started at $START_TIME"
log "Total iterations: $ITERATIONS"
log "Project root: $PROJECT_ROOT"
log "========================================"

print_info "Configuration:"
echo "  - Iterations: $ITERATIONS"
echo "  - Project root: $PROJECT_ROOT"
echo "  - Session prompt: $SESSION_PROMPT_PATH"
echo "  - Log file: $LOG_FILE"
echo ""

# Change to project directory
cd "$PROJECT_ROOT"

# Run loop
for ((i=1; i<=ITERATIONS; i++)); do
    echo ""
    echo -e "${YELLOW}========================================${NC}"
    echo -e "${YELLOW}  Iteration $i / $ITERATIONS${NC}"
    echo -e "${YELLOW}========================================${NC}"
    echo ""

    ITER_START=$(date +%s)
    log "Iteration $i started at $(date '+%H:%M:%S')"
    print_info "Starting iteration $i at $(date '+%H:%M:%S')"

    # Check if there are pending features before running
    FEATURE_LIST_PATH="$PROJECT_ROOT/config/feature_list.json"
    if [ -f "$FEATURE_LIST_PATH" ]; then
        PENDING_COUNT=$(grep -c '"status": "pending"' "$FEATURE_LIST_PATH" 2>/dev/null || echo "0")
        IN_PROGRESS_COUNT=$(grep -c '"status": "in_progress"' "$FEATURE_LIST_PATH" 2>/dev/null || echo "0")
        
        print_info "Feature status: $PENDING_COUNT pending, $IN_PROGRESS_COUNT in-progress"
        log "Features: $PENDING_COUNT pending, $IN_PROGRESS_COUNT in-progress"
        
        if [ "$PENDING_COUNT" -eq 0 ] && [ "$IN_PROGRESS_COUNT" -eq 0 ]; then
            print_success "All features completed! No more work to do."
            log "All features completed. Stopping early."
            break
        fi
    fi

    # Run Claude Code with the session prompt
    print_info "Running Claude Code..."
    log "Executing: claude --dangerously-skip-permissions --print"
    
    # Run claude and capture output
    if echo "$SESSION_PROMPT" | claude --dangerously-skip-permissions --print 2>&1; then
        print_success "Iteration $i completed successfully"
        log "Iteration $i completed successfully"
    else
        EXIT_CODE=$?
        print_warn "Iteration $i completed with exit code: $EXIT_CODE"
        log "Iteration $i completed with exit code: $EXIT_CODE"
    fi

    ITER_END=$(date +%s)
    ITER_DURATION=$((ITER_END - ITER_START))
    DURATION_STR=$(printf '%02d:%02d:%02d' $((ITER_DURATION/3600)) $((ITER_DURATION%3600/60)) $((ITER_DURATION%60)))
    
    echo ""
    print_info "Iteration $i duration: $DURATION_STR"
    log "Iteration $i finished. Duration: $DURATION_STR"
    
    # Show progress summary
    if [ -f "$PROGRESS_FILE" ]; then
        echo ""
        echo -e "\033[90mRecent progress:\033[0m"
        tail -5 "$PROGRESS_FILE" | while read -r line; do
            echo -e "\033[90m  $line\033[0m"
        done
    fi
    
    # Small pause between iterations (except for the last one)
    if [ $i -lt $ITERATIONS ]; then
        echo ""
        print_info "Waiting 5 seconds before next iteration..."
        sleep 5
    fi
done

# Final summary
echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  Loop Run Complete${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

log "Loop run completed at $(date '+%Y-%m-%d %H:%M:%S')"
log "Total iterations run: $i"

print_info "Summary:"
echo "  - Total iterations: $i"
echo "  - Log file: $LOG_FILE"
echo ""

# Show final feature status
if [ -f "$FEATURE_LIST_PATH" ]; then
    COMPLETED=$(grep -c '"status": "completed"' "$FEATURE_LIST_PATH" 2>/dev/null || echo "0")
    PENDING=$(grep -c '"status": "pending"' "$FEATURE_LIST_PATH" 2>/dev/null || echo "0")
    FAILED=$(grep -c '"status": "failed"' "$FEATURE_LIST_PATH" 2>/dev/null || echo "0")
    
    echo -e "${CYAN}Feature status:${NC}"
    echo "  - Completed: $COMPLETED"
    echo "  - Pending: $PENDING"
    echo "  - Failed: $FAILED"
fi
