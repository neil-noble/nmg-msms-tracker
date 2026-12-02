"""One-off 2026-12-02: add the MSMS tracker block to the shared Firestore ruleset and write it to all three repos.
Also nudges the burn-up 'due by today' label off the axis in src/app.html."""
from pathlib import Path

app = Path(r"C:\claude\NMG MSMS Tracker\src\app.html")
t = app.read_text(encoding="utf-8")
a = "yP=Y(planNow)+(gap?(hiDone?8:-8):4);"
b = "yP=Math.min(Y(planNow)+(gap?(hiDone?8:-8):4),H-Bm-8);"
if a in t:
    app.write_text(t.replace(a, b), encoding="utf-8")

REPOS = [Path(r"C:\claude\NMG Hygiene Planner"), Path(r"C:\claude\NMG Document Control"), Path(r"C:\claude\NMG MSMS Tracker")]
r = (REPOS[0] / "firestore.rules").read_text(encoding="utf-8")
assert "apps/msms" not in r
E = "msms@nmg-hygiene-planner.web.app"
blk = f"""    // --- NMG MSMS Compliance Tracker: private. Only the msms team login may read or write.
    match /apps/msms/actions/{{id}} {{
      allow read: if request.auth != null && request.auth.token.email == '{E}';
      allow create, update: if request.auth != null
        && request.auth.token.email == '{E}'
        && id.matches('^A[0-9]{{2}}$')
        && request.resource.data.keys().hasOnly(['status', 'done', 'note', 'by', 'at'])
        && request.resource.data.status in ['Not started', 'In progress', 'Blocked', 'Complete']
        && request.resource.data.done is string && request.resource.data.done.size() <= 10
        && request.resource.data.note is string && request.resource.data.note.size() <= 500
        && request.resource.data.by is string && request.resource.data.by.size() <= 40
        && request.resource.data.at is string && request.resource.data.at.size() <= 40;
      allow delete: if false;
    }}
    match /apps/msms/log/{{id}} {{
      allow read: if request.auth != null && request.auth.token.email == '{E}';
      allow create: if request.auth != null
        && request.auth.token.email == '{E}'
        && request.resource.data.keys().hasOnly(['id', 'by', 'at', 'what'])
        && request.resource.data.id is string && request.resource.data.id.size() <= 4
        && request.resource.data.by is string && request.resource.data.by.size() <= 40
        && request.resource.data.at is string && request.resource.data.at.size() <= 40
        && request.resource.data.what is string && request.resource.data.what.size() <= 200;
      allow update, delete: if false;
    }}
"""
anchor = "    match /{document=**} {"
assert anchor in r
old_head = "This file is identical in BOTH repos:"
assert old_head in r
lines = r.split("\n")
i = next(n for n, l in enumerate(lines) if old_head in l)
lines[i] = "// SHARED Firebase project nmg-hygiene-planner. This file is identical in ALL THREE repos:"
lines[i + 1] = "//   C:\\claude\\NMG Hygiene Planner, C:\\claude\\NMG Document Control and C:\\claude\\NMG MSMS Tracker (firestore.rules)"
r = "\n".join(lines).replace(anchor, blk + anchor)
for repo in REPOS:
    (repo / "firestore.rules").write_bytes(r.encode("utf-8"))
print("rules written to", len(REPOS), "repos")
