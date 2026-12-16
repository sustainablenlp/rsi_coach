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
page=$(vercel curl / --deployment "$deployment" --token "$VERCEL_TOKEN" -- --fail --silent --show-error)
printf '%s' "$page" |
  node -e 'const page = require("node:fs").readFileSync(0, "utf8"); if (!page.includes("/frontend/app.js")) throw Error("App entry point is missing");'
config=$(vercel curl /api/config --deployment "$deployment" --token "$VERCEL_TOKEN" -- --fail --silent --show-error)
printf '%s' "$config" |
  node -e '
    const config = JSON.parse(require("node:fs").readFileSync(0, "utf8"));
    if (config.supabase_url !== process.env.EXPECTED_SUPABASE_URL.replace(/\/+$/, "") ||
        config.allow_password !== false || !config.supabase_publishable_key) {
      throw Error("Deployment is missing its expected hosted Auth configuration");
    }
  '
body=$(node -e 'process.stdout.write(JSON.stringify({project_ref: process.env.SUPABASE_PROJECT_REF, check_database: process.argv[1] === "true"}))' "$check_database")
result=$(vercel curl /api/release/check --deployment "$deployment" --token "$VERCEL_TOKEN" -- \
  --fail --silent --show-error --max-time 30 --request POST \
  --header 'Content-Type: application/json' \
  --header "Authorization: Bearer $RSI_COACH_RELEASE_PROBE_TOKEN" --data "$body")
printf '%s' "$result" | node -e '
  const response = JSON.parse(require("node:fs").readFileSync(0, "utf8"));
  if (response.ok !== true) throw Error("Production database probe failed");
'
