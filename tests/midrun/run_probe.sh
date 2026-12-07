#!/bin/sh
# Run inside copperline-pi-sandbox: sh /opt/copperline-router/tests/midrun/run_probe.sh
# PROBE_FROM / PROBE_TO = provider/model. Output goes to /out.
set -eu
mkdir -p ~/.pi/agent && cp /opt/copperline-router/docker/pi-sandbox/models.json ~/.pi/agent/models.json
cd "$(mktemp -d)"
FROM="${PROBE_FROM:-minimax/MiniMax-M3.1-Flash}"
export PROBE_LOG=/out/midrun-probe.jsonl PROBE_TO="${PROBE_TO:-minimax/MiniMax-M4}"
rm -f "$PROBE_LOG"
pi --print --mode json --no-session --provider "${FROM%%/*}" --model "${FROM#*/}" \
  -e /opt/copperline-router/tests/midrun/midrun-probe.ts \
  "Use the bash tool to run: echo one. After it finishes, use the bash tool again to run: echo two. Then reply with the single word DONE." > /out/midrun-pi-output.jsonl 2>/out/midrun-pi-stderr.txt || true
cat "$PROBE_LOG"
