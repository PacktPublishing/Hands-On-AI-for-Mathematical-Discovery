#!/bin/bash
#SBATCH --job-name=ch7-llm
#SBATCH --partition=gpu
#SBATCH --gres=gpu:RTX6000BW:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=128G
#SBATCH --time=02:00:00
#SBATCH --output=ch7-llm-%j.out

# One 96 GB GPU (gpt-oss-120b does not fit into 48 GB).
# Serve an open-weight model with vLLM (installed as in Chapter 2,
# in its own environment) and ask it for conjectures. The client
# needs only this chapter's environment.
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
export PYTHONNOUSERSITE=1 PYTHONUNBUFFERED=1
VLLM=${VLLM:-$HOME/envs/ch2/bin/vllm}
MODEL=${MODEL:-openai/gpt-oss-120b}
PORT=${PORT:-8000}
RUN=${RUN:-runs/$(date +%F)-$(hostname -s)}
mkdir -p logs "$RUN/llm"

"$(dirname "$VLLM")/python" -c "import vllm; print(vllm.__version__)" \
  > "$RUN/llm/vllm-version.txt"
"$VLLM" serve "$MODEL" --port "$PORT" --seed 0 --max-model-len 32768 \
  > "logs/vllm-$SLURM_JOB_ID.log" 2>&1 &
SERVER=$!
trap 'kill $SERVER' EXIT
until curl -sf "http://localhost:$PORT/v1/models" > /dev/null; do
  kill -0 $SERVER || { echo "vLLM exited, see logs/"; exit 1; }
  sleep 10
done
python examples/llm_conjectures.py --url "http://localhost:$PORT/v1" \
  --model "$MODEL" --samples 5 --out "$RUN/llm" \
  | tee "$RUN/llm/summary.txt"
