import argparse, csv, os, sys, xml.etree.ElementTree as ET
from collections import defaultdict

HISTORY = os.path.join(os.path.dirname(__file__), "test_history.csv")

def read_history(path=HISTORY):
    rows = []
    if not os.path.exists(path):
        return rows
    with open(path, newline="") as f:
        r = csv.DictReader(f)
        for row in r:
            row["failures"] = int(row["failures"])
            row["passes"] = int(row["passes"])
            row["avg_duration_ms"] = float(row["avg_duration_ms"])
            rows.append(row)
    return rows

def write_history(rows, path=HISTORY):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["test_file","failures","passes","avg_duration_ms"])
        w.writeheader()
        for row in rows:
            w.writerow(row)

def merge_junit(xml_path, rows):
    # Aggregate per file stats
    stats = defaultdict(lambda: {"failures":0, "passes":0, "durations": []})
    tree = ET.parse(xml_path)
    for tc in tree.findall(".//testcase"):
        classname = tc.get("classname","")
        name = tc.get("name","")
        time = float(tc.get("time", "0")) * 1000.0
        # best effort: pytest classname ~ test_file
        # when classname includes module path, convert dots to slashes
        file_guess = classname.replace(".", "/") + ".py"
        failed = tc.find("failure") is not None or tc.find("error") is not None
        if failed:
            stats[file_guess]["failures"] += 1
        else:
            stats[file_guess]["passes"] += 1
        stats[file_guess]["durations"].append(time)
    # Map to rows; update or insert
    by_file = {r["test_file"]: r for r in rows}
    for fpath, s in stats.items():
        avg_ms = sum(s["durations"])/len(s["durations"]) if s["durations"] else 0.0
        if fpath in by_file:
            r = by_file[fpath]
            r["failures"] += s["failures"]
            r["passes"] += s["passes"]
            # simple moving average
            r["avg_duration_ms"] = (r["avg_duration_ms"] + avg_ms)/2 if r["avg_duration_ms"]>0 else avg_ms
        else:
            by_file[fpath] = {"test_file": fpath, "failures": s["failures"], "passes": s["passes"], "avg_duration_ms": avg_ms}
    return list(by_file.values())

def suggest(rows):
    # Rank: higher failure rate first; then shorter duration first (fast feedback)
    def score(r):
        total = r["failures"] + r["passes"]
        fail_rate = (r["failures"] / total) if total else 0.0
        return (-fail_rate, r["avg_duration_ms"])  # sort asc: so negative fail_rate yields descending by failures
    ordered = sorted(rows, key=score)
    return [r["test_file"] for r in ordered]

def as_regex(files):
    # Turn file list into -k compatible pattern (module names without .py and paths converted to ::)
    # pytest -k matches expression on nodeid, so simplest is or-joined file basenames
    parts = [os.path.basename(f).replace(".py","") for f in files]
    return " or ".join(parts)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--update-from", help="path to pytest junit xml to merge")
    ap.add_argument("--suggest", action="store_true", help="print suggested order of test files")
    ap.add_argument("--regex", action="store_true", help="print a -k expression for pytest")
    args = ap.parse_args()

    rows = read_history()
    if args.update_from:
        rows = merge_junit(args.update_from, rows)
        write_history(rows)
    if args.suggest:
        for f in suggest(rows):
            print(f)
    if args.regex:
        print(as_regex(suggest(rows)))

if __name__ == "__main__":
    main()