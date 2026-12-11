"""Reproduce the RC1 submission from frozen records without model calls."""
import json
from pathlib import Path
from vaclab.p6_submission_reproduce import verify
print(json.dumps(verify(Path(__file__).resolve().parent), ensure_ascii=False, sort_keys=True))
