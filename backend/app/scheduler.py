"""Deterministic scheduler. No AI here: same input, same plan."""
from datetime import date, timedelta

def order(tasks, done):
    ready, left, out = set(done), [t for t in tasks if t["id"] not in done], []
    while left:
        open_ = [t for t in left if all(n in ready for n in t["needs"])]
        if not open_:
            raise ValueError("Circular or missing prerequisite")
        t = min(open_, key=lambda x: (x["priority"], x["id"]))
        out.append(t); left.remove(t); ready.add(t["id"])
    return out

def fill(queue, start, cap):
    days, day, free = {}, start, cap
    for t in queue:
        left = t["hours"]
        while left > 1e-6:
            h = min(left, free)
            days.setdefault(day.isoformat(), []).append({"id": t["id"], "title": t["title"], "hours": round(h, 2)})
            left -= h; free -= h
            if free <= 1e-6:
                day += timedelta(days=1); free = cap
    return days

def plan(tasks, done, start: date, deadline: date, daily: float):
    if daily <= 0:
        raise ValueError("Daily hours must be above 0")
    queue, dropped, notes = order(tasks, done), [], []
    span = max((deadline - start).days + 1, 0)
    hours = lambda: sum(t["hours"] for t in queue)
    cap = daily * 0.85                     # keep 15% as buffer
    if hours() > span * cap:
        cap = daily; notes.append("Using your buffer time to hold the deadline.")
    for level in (3, 2):                   # drop the least important first
        if hours() <= span * cap:
            break
        needed = {n for t in queue if t["priority"] < level for n in t["needs"]}
        cut = [t for t in queue if t["priority"] == level and t["id"] not in needed]
        queue = [t for t in queue if t not in cut]
        dropped += [t["title"] for t in cut]
    days = fill(queue, start, cap)
    end = max(days, default=start.isoformat())
    if dropped:
        notes.append("Left out to stay realistic: " + ", ".join(dropped))
    if end > deadline.isoformat():
        notes.append(f"The deadline is not realistic. New finish date: {end}.")
    return {"days": days, "finish": end, "notes": notes}
