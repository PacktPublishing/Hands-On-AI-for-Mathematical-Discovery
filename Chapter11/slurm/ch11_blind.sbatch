#!/bin/bash
#SBATCH --job-name=ch11-blind
#SBATCH --partition=gpu
#SBATCH --gres=gpu:RTX6000BW:1
#SBATCH --cpus-per-task=32
#SBATCH --mem=160G
#SBATCH --time=03:00:00
#SBATCH --output=ch11-blind-%j.out

# The blind test of Chapter 11 in one job: gpt-oss-120b listens to
# 24 bodies, once without tools and once with Python and a judge,
# four conversations for each body. If the job hits the time limit,
# submit it again: finished conversations are not repeated.
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
ROOT=${ROOT:-$HOME/ch11}          # environment and model
BIN=$ROOT/env/bin
export HF_HOME=$ROOT/hf XDG_CACHE_HOME=$ROOT/cache
export PYTHONNOUSERSITE=1 PYTHONUNBUFFERED=1
MODEL=${MODEL:-openai/gpt-oss-120b}
PORT=${PORT:-8000}
RUN=${RUN:-runs/main}
MAX_SEQS=${MAX_SEQS:-48}   # 8 if vLLM runs out of GPU memory
mkdir -p logs "$RUN"
[ -x "$BIN/vllm" ] || { echo "no vLLM in $BIN"; exit 1; }

"$BIN/python" -m unittest tests.test_blind 2>&1 | tail -3 \
  | tee "$RUN/tests.txt"
"$BIN/python" -c "import vllm; print(vllm.__version__)" \
  > "$RUN/vllm-version.txt"
nvidia-smi > "$RUN/nvidia-smi.txt"

export CUDA_HOME=${CUDA_HOME:-/usr/local/cuda}
export VLLM_USE_FLASHINFER_SAMPLER=0
PATH="$BIN:$CUDA_HOME/bin:$PATH" \
"$BIN/vllm" serve "$MODEL" --port "$PORT" --seed 0 \
  --max-model-len 65536 --max-num-seqs "$MAX_SEQS" \
  --gpu-memory-utilization 0.85 \
  > "logs/vllm-$SLURM_JOB_ID.log" 2>&1 &
SERVER=$!
trap 'kill $SERVER' EXIT
until curl -sf "http://localhost:$PORT/v1/models" > /dev/null; do
  kill -0 $SERVER || { echo "vLLM exited, see logs/"; exit 1; }
  sleep 10
done
echo "server ready $(date +%T)"

export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
URL="http://localhost:$PORT/v1"
"$BIN/python" -m blind.run --url "$URL" --model "$MODEL" \
  --mode alone --out "$RUN/alone.jsonl" &
ONE=$!
"$BIN/python" -m blind.run --url "$URL" --model "$MODEL" \
  --mode tools --out "$RUN/tools.jsonl" &
TWO=$!
wait $ONE; wait $TWO

"$BIN/python" -m blind.report "$RUN"/{alone,tools}.jsonl \
  | tee "$RUN/report.txt"
"$BIN/python" -m blind.recheck "$RUN/tools.jsonl" \
  | tee "$RUN/recheck.txt"
