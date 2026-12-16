"""Read only the public provider-name setting from a local OAuth env file."""

import shlex
import sys
from pathlib import Path


ENV_FILE = Path(sys.argv[1])
SETTING_NAME = "SUPABASE_OAUTH_PROVIDERS"

if not ENV_FILE.is_file():
    print("")
    raise SystemExit(0)

for line in ENV_FILE.read_text().splitlines():
    name, separator, value = line.partition("=")
    if separator and name.strip() == SETTING_NAME:
        values = shlex.split(value, comments=True)
        print(values[0] if values else "")
        break
else:
    print("")
