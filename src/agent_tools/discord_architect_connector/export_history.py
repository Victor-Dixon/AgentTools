"""Export one fixed Dream devlog thread to a new private JSON file."""
import argparse
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

from . import DEVLOG_ROUTE, DEVLOG_THREAD, read_messages


def _page(before=None, limit=50):
    for attempt in range(4):
        response = read_messages(DEVLOG_ROUTE, limit=limit, before=before, live=True)
        if response.get("ok") and response.get("dry_run") is False:
            return response["messages"]
        if response.get("http_status") != 429 or attempt == 3:
            raise RuntimeError(str(response.get("reason") or response.get("http_status")
                                   or response.get("error") or "READ_FAILED"))
        time.sleep(2 ** (attempt + 1))


def collect():
    cursor = None
    pages = 0
    rows = []
    while True:
        page = _page(cursor)
        if not page:
            break
        pages += 1
        for row in page:
            if not row["timestamp"]:
                raise RuntimeError("MISSING_TIMESTAMP")
            row.pop("content_preview", None)
            rows.append(row)
        cursor = page[-1]["id"]
    if not rows:
        raise RuntimeError("EMPTY_OR_HISTORY_PERMISSION_MISSING")
    if not any(x["content"].strip() or x["embeds"] for x in rows):
        raise RuntimeError("NO_READABLE_CONTENT")
    # Recheck both ends. No empty initial result can count as live verification.
    for oldest, row in ((True, rows[-1]), (False, rows[0])):
        bound = str(int(row["id"]) + 1)
        check = _page(bound if oldest else None, 1)
        if not check or check[0]["id"] != row["id"]:
            raise RuntimeError("HISTORY_CHANGED_RETRY")
    return {
        "schema": "dream.devlog.v1", "thread_id": DEVLOG_THREAD,
        "receipt": {"oldest": rows[-1]["id"], "newest": rows[0]["id"],
                    "pages": pages, "terminal_empty": True, "bounds_rechecked": True,
                    "count": len(rows), "observed": datetime.now(timezone.utc).isoformat()},
        "messages": list(reversed(rows)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    path = parser.parse_args().output
    data = collect()
    fd = os.open(path, os.O_CREAT | os.O_WRONLY | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "w", encoding="utf8") as stream:
            json.dump(data, stream, ensure_ascii=False)
    except BaseException:
        path.unlink()
        raise
    print(json.dumps(data["receipt"]))


if __name__ == "__main__":
    main()
