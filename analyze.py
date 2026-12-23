"""Check Maze2D trajectory and clearance records."""
import csv
import json
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent




def read_rows(filename):
    with (ROOT / filename).open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def read_json(filename):
    return json.loads((ROOT / filename).read_text(encoding="utf-8"))


def intersects(start, end, center, half_size, buffer):
    """Clip a closed segment against a buffered axis-aligned rectangle."""
    enter, leave = 0.0, 1.0
    for a, b, c, h in zip(start, end, center, half_size):
        low, high = c - (h + buffer), c + (h + buffer)
        if a == b:
            if not low <= a <= high:
                return False
            continue
        near, far = sorted(((low - a) / (b - a), (high - a) / (b - a)))
        enter, leave = max(enter, near), min(leave, far)
        if enter > leave:
            return False
    return True


def hit_segments(trace, key):
    walls = list(zip(trace["centers_qpos"], trace["half_sizes"]))
    buffer = trace["particle_radius"] + trace["safety_margin"]
    path = trace[key]
    return [i for i, (a, b) in enumerate(zip(path, path[1:]))
            if any(intersects(a, b, c, h, buffer) for c, h in walls)]


def summarize(rows):
    def count(records, column):
        return sum({"True": 1, "False": 0}[r[column]] for r in records)

    rejected = count(rows, "rejected")
    accepted = [r for r in rows if r["rejected"] == "False"]
    # Rejections count against reach rate. Only executed paths have clearance data.
    return {
        "requests": len(rows),
        "rejected": rejected,
        "executed": len(accepted),
        "reached": (count(rows, "baseline_success"), count(accepted, "filtered_success")),
        "plans_in_buffer": (count(rows, "baseline_plan_radius_collision"),
                            count(accepted, "selected_plan_radius_collision")),
        "runs_in_buffer": (count(rows, "baseline_execution_radius_clearance_violation"),
                           count(accepted, "filtered_execution_radius_clearance_violation")),
        "median_seconds": tuple(round(median(float(r[col]) for r in rows), 3)
                                for col in ("baseline_sampling_seconds",
                                            "full_filtering_planning_seconds")),
    }


if __name__ == "__main__":
    print("Maze2D pairs are (single sample, screened).")
    for group in ("new50", "old60"):
        print(group, summarize([r for r in read_rows("planning.csv") if r["group"] == group]))
    trace = read_json("trace.json")
    for key in ("plan", "execution"):
        print("Seed", trace["seed"], key, "segments in buffer:", hit_segments(trace, key))
