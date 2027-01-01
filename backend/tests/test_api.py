from datetime import date, timedelta
from fastapi.testclient import TestClient
from app import content, main

c = TestClient(main.app)

def signup():
    answers = {k: [q["answer"] for q in content.questions(k)] for k in ["prog"]}
    r = c.post("/students", json={"name": "A", "daily_hours": 2, "answers": answers,
               "deadline": str(date.today() + timedelta(days=90))})
    assert r.status_code == 200, r.text
    return r.json()

def test_flow():
    me = signup(); url = f"/students/{me['id']}"
    ids = [t["id"] for t in me["tasks"]]
    assert "prog-learn" not in ids and "dsa-learn" in ids
    assert c.post(url + "/tasks/dsa-practice/done").status_code == 409
    done = c.post(url + "/tasks/sql-learn/done").json()
    assert {t["id"]: t["state"] for t in done["tasks"]}["sql-learn"] == "done"
    r = c.post(url + "/recheck/sql", json={"answers": ["x", "x"]}).json()
    assert r["scores"]["sql"] == [0, 0] and any("revise" in t["id"] for t in r["tasks"])
    assert c.get(url).json()["scores"] == r["scores"]
    assert c.get("/students/999999").status_code == 404

def test_delay_only_after_due_date(monkeypatch):
    me = signup(); url = f"/students/{me['id']}"
    class Later(date):
        offset = 1
        @classmethod
        def today(cls): return date.fromordinal(date(2000,1,1).today().toordinal() + cls.offset)
    monkeypatch.setattr(main, "date", Later)
    states = lambda: [t["state"] for t in c.get(url).json()["tasks"]]
    assert "delayed" not in states()      # long first task is still on track
    Later.offset = 30
    assert "delayed" in states()
