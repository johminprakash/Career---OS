from datetime import date
from app.content import roadmap
from app.scheduler import plan

def test_prerequisites_come_first():
    p = plan(roadmap({}), [], date(2027, 1, 1), date(2027, 6, 1), 2)
    seen = [i["id"] for day in p["days"].values() for i in day]
    assert seen.index("prog-practice") < seen.index("dsa-learn")

def test_never_exceeds_daily_limit():
    p = plan(roadmap({}), [], date(2027, 1, 1), date(2027, 1, 3), 2)
    assert all(sum(i["hours"] for i in d) <= 2.01 for d in p["days"].values())
    assert p["finish"] > "2027-01-03" and p["notes"]
