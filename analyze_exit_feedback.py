"""
Exit feedback analysis: what are people telling us when they leave?
Uses HR data to surface retention signals across tenure, performance, and department.
"""
import csv
from statistics import mean


def load_data(path="toy_hr_data.csv"):
    rows = []
    with open(path) as f:
        for row in csv.DictReader(f):
            rows.append({
                "id": row["employee_id"],
                "dept": row["department"],
                "tenure": float(row["tenure_years"]),
                "salary": int(row["salary"]),
                "sat": float(row["satisfaction_score"]),
                "perf": int(row["performance_rating"]),
            })
    return rows


def tenure_bucket(t):
    if t < 2:
        return "0-2yr"
    if t < 4:
        return "2-4yr"
    if t < 7:
        return "4-7yr"
    return "7+yr"


def print_section(title):
    print(f"\n{'='*55}")
    print(f"  {title}")
    print("=" * 55)


def analyze(rows):
    # --- Signal 1: satisfaction by tenure bucket ---
    print_section("Satisfaction by tenure (the cliff)")
    buckets = {"0-2yr": [], "2-4yr": [], "4-7yr": [], "7+yr": []}
    for r in rows:
        buckets[tenure_bucket(r["tenure"])].append(r["sat"])
    for b, scores in buckets.items():
        bar = "█" * int(mean(scores) * 2)
        print(f"  {b:7s}  sat={mean(scores):.1f}  {bar}")

    # --- Signal 2: satisfaction by performance rating ---
    print_section("Satisfaction by performance rating (the star trap)")
    by_perf = {}
    for r in rows:
        by_perf.setdefault(r["perf"], []).append(r["sat"])
    for p in sorted(by_perf):
        avg = mean(by_perf[p])
        bar = "█" * int(avg * 2)
        print(f"  Rating {p}  sat={avg:.1f}  {bar}")

    # --- Signal 3: top performers in detail ---
    print_section("Top performers (rating 5) — all miserable")
    stars = sorted([r for r in rows if r["perf"] == 5], key=lambda x: x["sat"])
    for r in stars:
        print(
            f"  {r['dept']:12s}  {r['tenure']:.1f}yr  "
            f"sat={r['sat']}  ${r['salary']:,}"
        )

    # --- Signal 4: department breakdown ---
    print_section("Average satisfaction by department")
    by_dept = {}
    for r in rows:
        by_dept.setdefault(r["dept"], []).append(r["sat"])
    for d, scores in sorted(by_dept.items(), key=lambda x: mean(x[1])):
        avg = mean(scores)
        bar = "█" * int(avg * 2)
        print(f"  {d:12s}  {avg:.1f}  {bar}")

    # --- Signal 5: salary growth vs satisfaction ---
    print_section("Salary vs satisfaction by tenure (comp not fixing it)")
    bucket_data = {"0-2yr": [], "2-4yr": [], "4-7yr": [], "7+yr": []}
    for r in rows:
        bucket_data[tenure_bucket(r["tenure"])].append(r)
    for b, group in bucket_data.items():
        avg_sal = mean(r["salary"] for r in group)
        avg_sat = mean(r["sat"] for r in group)
        print(f"  {b:7s}  avg salary=${avg_sal:>9,.0f}  avg sat={avg_sat:.1f}")

    # --- Summary ---
    print_section("THREE THINGS")
    print("""
  DOUBLE DOWN ▶ Early experience works.
    New joiners (0-2yr) score 7.8 avg satisfaction — genuinely high.
    Whatever we're doing in the first two years, keep doing it.

  FIX ▶ We're burning our stars.
    Top performers (rating 5) average 4.0 satisfaction — dead last.
    Every single one has 7+ years tenure. Salaries have risen but
    satisfaction has cratered. Money isn't the fix; they need something
    we're not giving them (growth path, autonomy, new challenges).
    Sales is the worst case: 8yr top performer earning $105k while
    Engineering equivalents earn $135-225k.

  WATCH ▶ The 2-4 year cohort is the leading indicator.
    Satisfaction drops a full point (7.8 → 6.8) in this window and
    accelerates sharply after year 4. Employees who rate 4 at the
    3-4yr mark are the early warning: if we don't intervene here,
    they join the low-satisfaction long-tenured group or they leave.
""")


if __name__ == "__main__":
    analyze(load_data())
