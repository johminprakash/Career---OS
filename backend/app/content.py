# Software development track. Quiz rows: question|correct|wrong|wrong (first 2 = baseline, last 2 = recheck)
SKILLS = {
 "prog": {"name": "Programming", "needs": [], "priority": 1, "learn": 6, "practice": 6, "quiz": [
  "Which structure is last in, first out?|Stack|Queue|Tree",
  "What does a recursive function need to stop?|A base case|A loop|A global variable",
  "Hiding data behind methods is called?|Encapsulation|Recursion|Compilation",
  "Average lookup time in a hash table?|O(1)|O(n)|O(n log n)"]},
 "sql": {"name": "SQL", "needs": [], "priority": 1, "learn": 5, "practice": 5, "quiz": [
  "Which clause filters grouped rows?|HAVING|WHERE|ORDER BY",
  "Which join keeps every left row?|LEFT JOIN|INNER JOIN|CROSS JOIN",
  "What uniquely identifies a row?|Primary key|Foreign key|View",
  "Which removes duplicate results?|DISTINCT|UNIQUE BY|GROUP ALL"]},
 "dsa": {"name": "Data structures and algorithms", "needs": ["prog"], "priority": 1, "learn": 10, "practice": 12, "quiz": [
  "Binary search needs the data to be?|Sorted|Unique|Linked",
  "Breadth-first search uses a?|Queue|Stack|Heap",
  "Worst case of quicksort?|O(n^2)|O(n)|O(log n)",
  "Which gives the minimum fastest?|Min-heap|Linked list|Hash table"]},
 "api": {"name": "REST APIs", "needs": ["prog", "sql"], "priority": 2, "learn": 4, "practice": 6, "quiz": [
  "Which method usually creates a resource?|POST|GET|DELETE",
  "Status code for not found?|404|200|500",
  "Which method should not change data?|GET|POST|PATCH",
  "Status code for unauthenticated?|401|201|302"]},
}
EXTRA = {"id": "git-learn", "skill": "git", "title": "Git and GitHub basics", "hours": 3, "needs": [], "priority": 3}

def questions(skill, recheck=False):
    rows = SKILLS[skill]["quiz"][2:] if recheck else SKILLS[skill]["quiz"][:2]
    out = []
    for row in rows:
        q, right, *wrong = row.split("|")
        out.append({"q": q, "options": sorted([right, *wrong]), "answer": right})
    return out

def roadmap(scores):
    """Skip what the student already shows; 50% means practice only."""
    tasks = []
    for key, s in SKILLS.items():
        score = scores.get(key, 0)
        if score >= 1:
            continue
        needs = [f"{n}-practice" for n in s["needs"] if scores.get(n, 0) < 1]
        if score < 0.5:
            tasks.append({"id": f"{key}-learn", "skill": key, "title": f"Learn {s['name']}",
                          "hours": s["learn"], "needs": needs, "priority": s["priority"]})
            needs = [f"{key}-learn"]
        tasks.append({"id": f"{key}-practice", "skill": key, "title": f"Practise {s['name']}",
                      "hours": s["practice"], "needs": needs, "priority": s["priority"]})
    return tasks + [dict(EXTRA)]
