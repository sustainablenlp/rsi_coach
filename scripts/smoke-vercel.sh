#!/bin/sh
# Check routing, Auth, and the read-only production database probe.
set -eu

deployment=${1:?Pass the Vercel deployment URL}
case "${2:-}" in
  preflight) check_database=false ;;
  ready) check_database=true ;;
  *) echo 'Pass preflight or ready as the second argument' >&2; exit 1 ;;
esac
: "${VERCEL_TOKEN:?Set VERCEL_TOKEN}" "${EXPECTED_SUPABASE_URL:?Set EXPECTED_SUPABASE_URL}"
: "${SUPABASE_PROJECT_REF:?Set SUPABASE_PROJECT_REF}" "${RSI_COACH_RELEASE_PROBE_TOKEN:?Set RSI_COACH_RELEASE_PROBE_TOKEN}"

# Never print raw CLI output, headers, or response bodies: they may contain credentials.
umask 077
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' 0
trap 'exit 1' HUP INT TERM
response="$scratch/response"

request() {
  method=$1
  path=$2
  shift 2
  printf 'Smoke request: %s %s\n' "$method" "$path"
  : > "$response"
  exit_code=0
  status=$(vercel curl "$path" --deployment "$deployment" --token "$VERCEL_TOKEN" -- \
    --silent --max-time 30 --request "$method" --output "$response" \
    --write-out '%{http_code}' "$@" 2>/dev/null) || exit_code=$?
  case "$status" in
    [1-5][0-9][0-9]) ;;
    *) status=unavailable ;;
  esac
  printf 'Smoke response: %s %s HTTP %s (CLI exit %s)\n' "$method" "$path" "$status" "$exit_code"
  if [ "$exit_code" -ne 0 ] || [ "$status" != 200 ]; then
    # Report only fixed labels for known server errors, never arbitrary response text.
    node - "$response" <<'NODE'
const fs = require("node:fs");
let reason = "unrecognized or non-JSON response (check Vercel routing/protection and runtime logs)";
try {
  const body = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
  const known = new Map([
    ["Not found", "application not found or probe authorization rejected"],
    ["Expected a JSON object", "invalid JSON request"],
    ["Expected a project ref and a boolean check_database", "invalid release probe payload"],
    ["Authentication is not configured", "hosted Auth configuration missing"],
    ["Release target is not configured for the selected Supabase project", "release target configuration mismatch"],
    ["Release database check failed", "release database check failed"],
  ]);
  reason = known.get(body?.error) ?? "unrecognized JSON response";
} catch {}
console.error("Smoke failure: " + reason);
NODE
    return 1
  fi
}

request GET /
node - "$response" <<'NODE'
const page = require("node:fs").readFileSync(process.argv[2], "utf8");
if (!page.includes("/frontend/app.js")) {
  console.error("Smoke failure: app entry point is missing");
  process.exit(1);
}
NODE

request GET /api/config
node - "$response" <<'NODE'
let config;
try {
  config = JSON.parse(require("node:fs").readFileSync(process.argv[2], "utf8"));
} catch {
  console.error("Smoke failure: expected JSON Auth configuration");
  process.exit(1);
}
if (config?.supabase_url !== process.env.EXPECTED_SUPABASE_URL.replace(/\/+$/, "") ||
    config?.allow_password !== false || !config?.supabase_publishable_key) {
  console.error("Smoke failure: deployment is missing its expected hosted Auth configuration");
  process.exit(1);
}
NODE

body=$(node -e 'process.stdout.write(JSON.stringify({project_ref: process.env.SUPABASE_PROJECT_REF, check_database: process.argv[1] === "true"}))' "$check_database")
request POST /api/release/check \
  --header 'Content-Type: application/json' \
  --header "Authorization: Bearer $RSI_COACH_RELEASE_PROBE_TOKEN" --data "$body"
node - "$response" <<'NODE'
let result;
try {
  result = JSON.parse(require("node:fs").readFileSync(process.argv[2], "utf8"));
} catch {
  console.error("Smoke failure: expected JSON release probe response");
  process.exit(1);
}
if (result?.ok !== true) {
  console.error("Smoke failure: production database probe did not succeed");
  process.exit(1);
}
NODE
