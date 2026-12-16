"""Write only the local app's required Supabase connection settings."""

import json
import shlex
import sys


STATUS = json.load(sys.stdin)
LOCAL_ENV = STATUS["env"]
APP_ENV = {
    "SUPABASE_URL": LOCAL_ENV["API_URL"],
    "SUPABASE_PUBLISHABLE_KEY": LOCAL_ENV["PUBLISHABLE_KEY"],
    "DATABASE_URL": LOCAL_ENV["DB_URL"],
}

for name, value in APP_ENV.items():
    print(f"{name}={shlex.quote(value)}")
