#!/bin/sh
# Keep local OAuth credentials out of Supabase config and shell history.
set -eu

if [ -f .env.oauth.local ]; then
  set -a
  . ./.env.oauth.local
  set +a
fi

export SUPABASE_AUTH_EXTERNAL_GOOGLE_ENABLED="${SUPABASE_AUTH_EXTERNAL_GOOGLE_ENABLED:-false}"
export SUPABASE_AUTH_EXTERNAL_GITHUB_ENABLED="${SUPABASE_AUTH_EXTERNAL_GITHUB_ENABLED:-false}"
export SUPABASE_AUTH_EXTERNAL_FACEBOOK_ENABLED="${SUPABASE_AUTH_EXTERNAL_FACEBOOK_ENABLED:-false}"

exec npx supabase "$@"
