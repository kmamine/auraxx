"""Runs the photo retention/purge job once, synchronously, without waiting
for its arq cron schedule (workers/worker.py: daily at 03:00) or needing a
running worker process — useful for manually catching up a backlog, or
for verifying the job against real infra.

Usage: python scripts/run_retention_purge.py
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from workers.retention import purge_expired_photos_task


def main() -> None:
    result = asyncio.run(purge_expired_photos_task({}))
    print(f"Purged {result['photos_purged']} photo(s), "
          f"cleared landmarks for {result['landmark_sets_purged']} session(s).")


if __name__ == "__main__":
    main()
