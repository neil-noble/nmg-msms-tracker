"""2026-12-02: one combined 'today' label when done == due (labels collided at 0/0); narrower tracker side columns."""
from pathlib import Path

p = Path(r"C:\claude\NMG MSMS Tracker\src\app.html")
t = p.read_text(encoding="utf-8")
old_start = t.index("  const hiDone=c>=planNow")
old_end = t.index("\n", t.index('due by today</text>`;', old_start)) + 1
new = """  s+=`<circle cx="${X(td)}" cy="${Y(planNow)}" r="5" fill="#B19045" stroke="#fff" stroke-width="2"/><circle cx="${X(td)}" cy="${Y(c)}" r="5" fill="#083045" stroke="#fff" stroke-width="2"/>`;
  const lab=(y,txt,col)=>`<text x="${X(td)+10}" y="${Math.max(T+12,Math.min(y,H-Bm-6))}" font-size="12" font-weight="700" style="fill:${col}">${txt}</text>`;
  if(Math.abs(Y(c)-Y(planNow))<16){const y=Math.min(Y(c),Y(planNow))-8;s+=lab(y,`${c} complete \\u00b7 ${planNow} due by today`,"#333334")}
  else{s+=lab(Y(c)+4,`${c} complete`,"#333334")+lab(Y(planNow)+4,`${planNow} due by today`,"#7A5E1F")}
"""
t = t[:old_start] + new + t[old_end:]
swaps = [
    ('<th style="width:118px">Owner</th><th style="width:92px">Due</th><th style="width:150px">Status</th><th style="width:150px">Completed on</th><th style="width:230px">Notes</th>',
     '<th style="width:110px">Owner</th><th style="width:88px">Due</th><th style="width:132px">Status</th><th style="width:136px">Completed on</th><th style="width:200px">Notes</th>'),
    (".tbl select,.tbl input[type=date]{padding:5px 6px;border:1px solid var(--line);border-radius:4px;background:#fff;max-width:140px}",
     ".tbl select,.tbl input[type=date]{padding:5px 6px;border:1px solid var(--line);border-radius:4px;background:#fff;max-width:124px}"),
    (".tbl textarea{width:100%;min-width:180px;", ".tbl textarea{width:100%;min-width:150px;"),
    (".tbl .own{font-size:12px;font-weight:600;white-space:nowrap}", ".tbl .own{font-size:12px;font-weight:600}"),
]
for a, b in swaps:
    assert t.count(a) == 1, a
    t = t.replace(a, b)
p.write_text(t, encoding="utf-8")
print("ok")
