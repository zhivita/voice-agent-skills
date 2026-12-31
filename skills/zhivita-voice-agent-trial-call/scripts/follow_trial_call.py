#!/usr/bin/env python3
"""Wait for one accepted trial call. Only emit the fields needed for review."""
import argparse
import json
import subprocess
import sys
import time


def follow(call_id, bot_id):
    timeout = 180
    while True:
        result = subprocess.run(
            ["zvt", "call-record", "--call-id", call_id, "--bot-id", bot_id,
             "--wait", "--timeout", str(timeout)],
            stdout=subprocess.PIPE, text=True, encoding="utf-8",
        )
        record = json.loads(result.stdout)
        if not isinstance(record, dict):
            raise ValueError("Invalid record")
        if (str(record.get("call_id", call_id)) != call_id
                or str(record.get("bot_id", bot_id)) != bot_id):
            raise ValueError("Unexpected call or bot ID")
        status = record.get("record_status")
        if result.returncode not in (0, 124) or record.get("ok") is False or status == "failed":
            error = record.get("error") or {}
            code = error.get("code") if isinstance(error, dict) else None
            return {"record_status": "failed", "call_id": call_id, "bot_id": bot_id,
                    "error_code": code or "CALL_RECORD_FAILED"}, 1
        if status == "ready":
            fields = ("bot_name", "call_result", "duration_sec", "summary", "transcript",
                      "intent_result", "extracted_vars", "preset_vars", "record_status", "recording_url")
            review = {key: record[key] for key in fields if key in record}
            return dict(review, call_id=call_id, bot_id=bot_id), 0
        if status not in ("calling", "generating"):
            raise ValueError("Unexpected status")
        timeout = 60
        if result.returncode == 0:
            time.sleep(3)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--call-id", required=True)
    parser.add_argument("--bot-id", required=True)
    args = parser.parse_args()
    try:
        payload, code = follow(args.call_id, args.bot_id)
    except (OSError, ValueError) as exc:
        print("无法核实本通记录，请检查 CLI 和通话标识。", type(exc).__name__, file=sys.stderr)
        return 1
    print(json.dumps(payload, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
