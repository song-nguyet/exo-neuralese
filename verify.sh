#!/data/user/0/ai.antigem/files/usr/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -m unittest discover -s tests -v
LEAN_BIN="${LEAN_BIN:-$HOME/projects/lean4/build/release/stage1/bin}"
PATH="$LEAN_BIN:$PATH" lake build
if grep -rnE '^\s*axiom\b|\bsorry\b|decide \+native|native_decide|trustEvalAsAxioms' ExoNeuralese.lean; then
  echo "ERROR: non-kernel construct found" >&2; exit 1
fi
PATH="$LEAN_BIN:$PATH" lake env lean AuditMain.lean
