#!/bin/bash
#SBATCH --job-name=ch13-live
#SBATCH --partition=gpu
#SBATCH --gres=gpu:RTX6000BW:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=160G
#SBATCH --time=01:30:00
#SBATCH --output=ch13-live-%j.out

# The discovery system with gpt-oss-120b as its generator, then a
# replay of the stored replies on the same node, without the model.
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
ROOT=${ROOT:-$HOME/ch13}
BIN=$ROOT/gpu/bin
PY=$ROOT/env/bin/python
export HF_HOME=$ROOT/hf XDG_CACHE_HOME=$ROOT/cache
export PYTHONNOUSERSITE=1 PYTHONUNBUFFERED=1
MODEL=${MODEL:-openai/gpt-oss-120b}
PORT=${PORT:-8000}
RUN=${RUN:-runs/cluster}
mkdir -p logs "$RUN"
"$PY" -m unittest discover -s tests 2>&1 | tail -3 | tee "$RUN/tests.txt"
sha256sum predictions/predictions.json bench/labels.json \
  | tee "$RUN/registration.txt"
"$BIN/python" -c "import vllm; print(vllm.__version__)" \
  > "$RUN/vllm-version.txt"
"$PY" -m pip freeze > "$RUN/pip-freeze.txt"
nvidia-smi > "$RUN/nvidia-smi.txt"
lscpu | grep "Model name" > "$RUN/cpu.txt"

export CUDA_HOME=${CUDA_HOME:-/usr/local/cuda}
export VLLM_USE_FLASHINFER_SAMPLER=0
PATH="$BIN:$CUDA_HOME/bin:$PATH" \
"$BIN/vllm" serve "$MODEL" --port "$PORT" --seed 0 \
  --max-model-len 32768 --max-num-seqs 8 \
  --gpu-memory-utilization 0.85 \
  > "logs/vllm-$SLURM_JOB_ID.log" 2>&1 &
SERVER=$!
trap 'kill $SERVER 2> /dev/null || true' EXIT
until curl -sf "http://localhost:$PORT/v1/models" > /dev/null; do
  kill -0 $SERVER || { echo "vLLM exited, see logs/"; exit 1; }
  sleep 10
done
echo "server ready $(date +%T)"
"$PY" examples/live.py --url "http://localhost:$PORT/v1" \
  --model "$MODEL" --root "$RUN/live" | tee "$RUN/live.txt"
kill $SERVER
"$PY" examples/replay.py "$RUN/live" "$RUN/replay" \
  | tee "$RUN/replay.txt"
