import argparse
import csv
import sys
from datetime import date

from .plan import build_plan, read_leads, summary


def main(argv=None):
    ap = argparse.ArgumentParser(description="Plan lead follow-ups. Dry run only: nothing is sent.")
    ap.add_argument("--input", required=True)
    ap.add_argument("--today", default=date.today().isoformat())
    ap.add_argument("--output", default="followup_plan.csv")
    a = ap.parse_args(argv)
    plans = build_plan(read_leads(a.input), date.fromisoformat(a.today))
    with open(a.output, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["lead_id", "action", "reason", "draft"])
        for p in plans:
            w.writerow([p.lead_id, p.action, p.reason, p.draft])
    print(summary(plans), "->", a.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
