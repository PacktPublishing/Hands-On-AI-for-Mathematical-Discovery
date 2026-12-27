#!/bin/bash
#SBATCH --job-name=ch10-llm
#SBATCH --partition=gpu
#SBATCH --gres=gpu:RTX6000BW:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=128G
#SBATCH --time=03:00:00
#SBATCH --output=ch10-llm-%j.out

# The model of Chapter 10 in one job: build the Lean project, test
# the harness, then let gpt-oss-120b try 23 theorems and one control
# in three ways at once: without Lean's answers, with them, and with
# a lookup of unknown names. Run tools/setup_lean.sh on a machine
# with internet access first. If the job hits the time limit, submit
# it again: finished chains are not repeated.
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
. tools/env.sh
export PYTHONNOUSERSITE=1 PYTHONUNBUFFERED=1
VLLM=${VLLM:-$HOME/envs/ch2/bin/vllm}
MODEL=${MODEL:-openai/gpt-oss-120b}
PORT=${PORT:-8000}
RUN=${RUN:-runs/main}
MAX_SEQS=${MAX_SEQS:-48}   # 8 if vLLM runs out of GPU memory
mkdir -p logs "$RUN"
[ -x "$VLLM" ] || { echo "no vLLM at $VLLM"; exit 1; }

lean --version | tee "$RUN/lean-version.txt"
lake build Discovery Census.Open 2>&1 | tail -3 \
  | tee "$RUN/lake-build.txt"
python -m unittest tests.test_prover 2>&1 | tail -3 \
  | tee "$RUN/tests.txt"

"$(dirname "$VLLM")/python" -c \
  "import vllm; print(vllm.__version__)" \
  > "$RUN/vllm-version.txt"
nvidia-smi > "$RUN/nvidia-smi.txt"
lscpu > "$RUN/lscpu.txt"
export CUDA_HOME=${CUDA_HOME:-/usr/local/cuda}
export VLLM_USE_FLASHINFER_SAMPLER=0
PATH="$(dirname "$VLLM"):$CUDA_HOME/bin:$PATH" \
"$VLLM" serve "$MODEL" --port "$PORT" --seed 0 \
  --max-model-len 32768 --max-num-seqs "$MAX_SEQS" \
  --gpu-memory-utilization 0.85 \
  > "logs/vllm-$SLURM_JOB_ID.log" 2>&1 &
SERVER=$!
trap 'kill $SERVER' EXIT
until curl -sf "http://localhost:$PORT/v1/models" > /dev/null; do
  kill -0 $SERVER || { echo "vLLM exited, see logs/"; exit 1; }
  sleep 10
done

URL="http://localhost:$PORT/v1"
RUNS=()
for mode in fresh repair lookup; do
  python -m prover.run --url "$URL" --model "$MODEL" --mode $mode \
    --out "$RUN/$mode.jsonl" &
  RUNS+=($!)
done
for pid in "${RUNS[@]}"; do wait "$pid"; done

python -m prover.report "$RUN"/{fresh,repair,lookup}.jsonl \
  | tee "$RUN/report.txt"
python -m prover.recheck "$RUN"/{fresh,repair,lookup}.jsonl \
  | tee "$RUN/recheck.txt"
