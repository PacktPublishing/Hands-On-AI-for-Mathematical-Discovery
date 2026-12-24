#!/bin/bash
#SBATCH --job-name=ch8-run
#SBATCH --partition=gpu
#SBATCH --gres=gpu:RTX6000BW:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=128G
#SBATCH --time=03:00:00
#SBATCH --output=ch8-run-%j.out

# Chapter 8 in one job: tests and the three small demonstrations on
# the CPU, then vLLM with gpt-oss-120b and three runs of the search:
# four islands, one island, and four islands with the weak evaluator.
# The runs resume from runs/main/*/samples.jsonl if resubmitted,
# for example after the time limit; finished runs are skipped.
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
export PYTHONNOUSERSITE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=1
VLLM=${VLLM:-$HOME/envs/ch2/bin/vllm}
MODEL=${MODEL:-openai/gpt-oss-120b}
PORT=${PORT:-8000}
RUN=${RUN:-runs/main}
MAX_SEQS=${MAX_SEQS:-32}   # 8 if vLLM runs out of GPU memory
mkdir -p logs "$RUN"

python -c "import json, platform, numpy, scipy, networkx;\
print(json.dumps({'python': platform.python_version(),\
'numpy': numpy.__version__, 'scipy': scipy.__version__,\
'networkx': networkx.__version__, 'host': platform.node()}))" \
  > "$RUN/env.json"
python -m unittest discover -s tests 2>&1 | tail -3 > "$RUN/tests.txt"
python examples/baselines.py > "$RUN/baselines.txt"
python examples/sandbox_demo.py > "$RUN/sandbox.txt"
python examples/reward_hacking.py > "$RUN/reward-hacking.txt"

"$(dirname "$VLLM")/python" -c "import vllm; print(vllm.__version__)" \
  > "$RUN/vllm-version.txt"
nvidia-smi > "$RUN/nvidia-smi.txt"
lscpu > "$RUN/lscpu.txt"
# FlashInfer compiles its kernels on first use: it needs nvcc and
# ninja (pip install ninja into the vLLM environment) on the PATH.
export CUDA_HOME=${CUDA_HOME:-/usr/local/cuda}
"$CUDA_HOME/bin/nvcc" --version | tail -1 > "$RUN/nvcc-version.txt"
export VLLM_USE_FLASHINFER_SAMPLER=0
PATH="$(dirname "$VLLM"):$CUDA_HOME/bin:$PATH" \
"$VLLM" serve "$MODEL" --port "$PORT" --seed 0 --max-model-len 16384 \
  --max-num-seqs "$MAX_SEQS" --gpu-memory-utilization 0.85 \
  > "logs/vllm-$SLURM_JOB_ID.log" 2>&1 &
SERVER=$!
trap 'kill $SERVER' EXIT
until curl -sf "http://localhost:$PORT/v1/models" > /dev/null; do
  kill -0 $SERVER || { echo "vLLM exited, see logs/"; exit 1; }
  sleep 10
done

URL="http://localhost:$PORT/v1"
python examples/run_search.py --url "$URL" --model "$MODEL" \
  --samples 2000 --islands 4 --out "$RUN/islands4" > /dev/null
python examples/run_search.py --url "$URL" --model "$MODEL" \
  --samples 2000 --islands 1 --out "$RUN/islands1" > /dev/null
python examples/run_search.py --url "$URL" --model "$MODEL" \
  --samples 1000 --islands 4 --weak --out "$RUN/weak" > /dev/null
python examples/report.py "$RUN/islands4" "$RUN/islands1" \
  "$RUN/weak" | tee "$RUN/report.txt"
