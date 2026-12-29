#!/bin/bash
#SBATCH --job-name=ch12-detective
#SBATCH --partition=gpu
#SBATCH --gres=gpu:RTX6000BW:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=160G
#SBATCH --time=01:30:00
#SBATCH --output=ch12-detective-%j.out

# gpt-oss-120b as a leak detective: six experiments of the chapter,
# 16 answers to each.
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
ROOT=${ROOT:-$HOME/ch12}
BIN=$ROOT/gpu/bin
export HF_HOME=$ROOT/hf XDG_CACHE_HOME=$ROOT/cache
export PYTHONNOUSERSITE=1 PYTHONUNBUFFERED=1
MODEL=${MODEL:-openai/gpt-oss-120b}
PORT=${PORT:-8000}
RUN=${RUN:-runs/cluster}
mkdir -p logs "$RUN"
"$BIN/python" -m unittest tests.test_detective 2>&1 | tail -3 \
  | tee "$RUN/tests-detective.txt"
"$BIN/python" -c "import vllm; print(vllm.__version__)" \
  > "$RUN/vllm-version.txt"
nvidia-smi > "$RUN/nvidia-smi.txt"

export CUDA_HOME=${CUDA_HOME:-/usr/local/cuda}
export VLLM_USE_FLASHINFER_SAMPLER=0
PATH="$BIN:$CUDA_HOME/bin:$PATH" \
"$BIN/vllm" serve "$MODEL" --port "$PORT" --seed 0 \
  --max-model-len 32768 --max-num-seqs 48 \
  --gpu-memory-utilization 0.85 \
  > "logs/vllm-$SLURM_JOB_ID.log" 2>&1 &
SERVER=$!
trap 'kill $SERVER' EXIT
until curl -sf "http://localhost:$PORT/v1/models" > /dev/null; do
  kill -0 $SERVER || { echo "vLLM exited, see logs/"; exit 1; }
  sleep 10
done
echo "server ready $(date +%T)"
"$BIN/python" -m detective.run --url "http://localhost:$PORT/v1" \
  --model "$MODEL" --out "$RUN/detective.jsonl"
"$BIN/python" -m detective.grade "$RUN/detective.jsonl" \
  | tee "$RUN/grade.txt"
