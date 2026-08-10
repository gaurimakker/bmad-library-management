#!/usr/bin/env bash
# Source this (don't execute it) before running `omni run`, from inside
# LibraryManagement/, to point Omnigent's OpenTelemetry export at Langfuse:
#
#   cd LibraryManagement
#   source omnigent/with-langfuse.sh
#   omni run omnigent/bmad-crew
#
# Requires LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY in .env (see
# .env.example-style setup — never commit real keys).
#
# Change LANGFUSE_HOST below if you're self-hosting instead of using
# cloud.langfuse.com.

set -a
[ -f .env ] && source .env
set +a

if [ -z "$LANGFUSE_PUBLIC_KEY" ] || [ -z "$LANGFUSE_SECRET_KEY" ]; then
  echo "with-langfuse.sh: LANGFUSE_PUBLIC_KEY / LANGFUSE_SECRET_KEY not set in .env — not enabling telemetry." >&2
  return 1 2>/dev/null || exit 1
fi

LANGFUSE_HOST="https://cloud.langfuse.com"
AUTH_B64="$(printf '%s' "${LANGFUSE_PUBLIC_KEY}:${LANGFUSE_SECRET_KEY}" | base64)"

export OMNIGENT_TELEMETRY_ENABLED=true
export OTEL_EXPORTER_OTLP_ENDPOINT="${LANGFUSE_HOST}/api/public/otel"
export OTEL_EXPORTER_OTLP_PROTOCOL="http/protobuf"
export OTEL_EXPORTER_OTLP_TRACES_HEADERS="Authorization=Basic ${AUTH_B64}"

echo "with-langfuse.sh: tracing enabled, exporting to ${OTEL_EXPORTER_OTLP_ENDPOINT}"
