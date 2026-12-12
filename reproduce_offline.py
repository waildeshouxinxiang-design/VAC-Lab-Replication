"""Reproduce the RC1 submission from frozen records without model calls."""
import json
import os
from pathlib import Path
if os.name == 'nt':
    from vaclab.p6_submission_reproduce import verify
else:
    from vaclab.p6_safe_reanalysis import verify
print(json.dumps(verify(Path(__file__).resolve().parent), ensure_ascii=False, sort_keys=True))
