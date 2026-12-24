#!/usr/bin/env python3
"""Report codex rate-limit usage from the latest session rollout files."""
import argparse, glob, json, os, sys
from datetime import datetime, timezone


def find_limits(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "rate_limits" and isinstance(v, dict):
                return v
            r = find_limits(v)
            if r:
                return r
    elif isinstance(obj, list):
        for v in obj:
            r = find_limits(v)
            if r:
                return r
    return None


def parse_ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)


def label(w):
    m = w.get("window_minutes")
    return {300: "5-hour", 10080: "weekly"}.get(m, f"{m}-min")


def dur(sec):
    sec = max(int(sec), 0)
    d, r = divmod(sec, 86400)
    h, r = divmod(r, 3600)
    m = r // 60
    if d:
        return f"{d}d {h}h"
    if h:
        return f"{h}h {m}m"
    return f"{m}m"


def fmt(dt):
    return dt.strftime("%Y-%m-%d %H:%MZ")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--files", type=int, default=40)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    root = os.path.expanduser("~/.codex/sessions")
    files = glob.glob(os.path.join(root, "**", "rollout-*.jsonl"), recursive=True)
    files.sort(key=os.path.getmtime, reverse=True)
    best = {}
    for f in files[: a.files]:
        try:
            with open(f, errors="replace") as fh:
                for line in fh:
                    if '"rate_limits"' not in line:
                        continue
                    try:
                        rec = json.loads(line)
                        rl = find_limits(rec)
                        ts = parse_ts(rec["timestamp"])
                    except Exception:
                        continue
                    if not rl or (not rl.get("primary") and not rl.get("secondary")):
                        continue
                    lid = rl.get("limit_id", "unknown")
                    if lid not in best or ts > best[lid][0]:
                        best[lid] = (ts, rl)
        except OSError:
            continue
    if not best:
        print("no rate_limits reading found in codex sessions", file=sys.stderr)
        return 1
    now = datetime.now(timezone.utc)
    out = {}
    for lid, (ts, rl) in best.items():
        wins = []
        for key in ("primary", "secondary"):
            w = rl.get(key)
            if not w:
                continue
            at = w.get("resets_at")
            reset = datetime.fromtimestamp(at, timezone.utc) if at else None
            wins.append({"window": label(w), "used_percent": w.get("used_percent"),
                         "resets_at": reset.isoformat() if reset else None,
                         "has_reset": bool(reset and reset <= now),
                         "_reset": reset})
        out[lid] = {"plan_type": rl.get("plan_type"), "reading_at": ts.isoformat(),
                    "age_minutes": int((now - ts).total_seconds() // 60),
                    "rate_limit_reached_type": rl.get("rate_limit_reached_type"),
                    "windows": wins, "_ts": ts}
    if a.json:
        for v in out.values():
            v.pop("_ts")
            for w in v["windows"]:
                w.pop("_reset")
        print(json.dumps(out, indent=2))
        return 0
    for lid, v in out.items():
        print(f"{lid} (plan {v['plan_type']}), reading from {fmt(v['_ts'])} "
              f"({dur((now - v['_ts']).total_seconds())} ago)")
        for w in v["windows"]:
            if w["has_reset"]:
                print(f"  {w['window']}: window has reset since this reading (0% assumed)")
            else:
                pct = w["used_percent"]
                used = "unknown use" if pct is None else f"{pct:g}% used"
                resets = (f"resets {fmt(w['_reset'])} (in {dur((w['_reset'] - now).total_seconds())})"
                          if w["_reset"] else "reset time unknown")
                print(f"  {w['window']}: {used}, {resets}")
    return 0


sys.exit(main())
