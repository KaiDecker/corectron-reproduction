#!/bin/sh
# Run from the repository root on a host with Linux Docker and Harbor 0.27.0.
set -eu
export LITELLM_LOCAL_MODEL_COST_MAP=True
harbor_cli=${HARBOR_CLI:-harbor}
campaign=${1:-work/harbor-acceptance}
if [ "$#" -gt 0 ]; then shift; fi
if [ "$#" -eq 0 ]; then set -- oracle nop wrong hardcoded; fi
mkdir -p "$campaign"
python_cmd=${PYTHON_CMD:-python3}

run_job() {
    name=$1
    paths=$2
    agent=$3
    "$harbor_cli" run -p "$paths" -a "$agent" -e docker -n 2 \
        --job-name "$name" --jobs-dir "$campaign" > "$campaign/$name.console.log" 2>&1
}

for baseline in "$@"; do
    case $baseline in
        oracle|nop) run_job "$baseline" rl-environment/tasks "$baseline" ;;
        wrong|hardcoded)
            tasks="$campaign/fixtures/$baseline"
            "$python_cmd" rl-environment/build_tasks.py --output "$tasks" --variant "$baseline"
            run_job "$baseline" "$tasks" oracle
            ;;
        *)
            echo "Unknown baseline: $baseline" >&2
            exit 2
            ;;
    esac
done
