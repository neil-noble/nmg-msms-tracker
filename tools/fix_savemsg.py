"""2026-12-02 fix: keep the Saving/Saved/Not saved message through live re-renders, and don't re-render the tracker
while someone is typing in it (a remote change would wipe their unsaved note)."""
from pathlib import Path

p = Path(r"C:\claude\NMG MSMS Tracker\src\app.html")
t = p.read_text(encoding="utf-8")
swaps = [
    ('let REC={}, LOG=[], CAN=false, view="dash";',
     'let REC={}, LOG=[], CAN=false, view="dash", PENDING=false;\nconst MSG={}; // id -> html of the last save message'),
    ('<div class="msg"></div></td>',
     '<div class="msg">${MSG[a.id]||""}</div></td>'),
    ('const tr=e.target.closest("tr"),id=tr.dataset.id,msg=tr.querySelector(".msg");',
     'const tr=e.target.closest("tr"),id=tr.dataset.id;\n  const show=h=>{MSG[id]=h;const m=document.querySelector(`tr[data-id="${id}"] .msg`);if(m)m.innerHTML=h};'),
    ('msg.innerHTML=`<span class="saved">Saving&hellip;</span>`;', 'show(`<span class="saved">Saving&hellip;</span>`);'),
    ('msg.innerHTML=`<span class="saved">Saved</span>`;}',
     'show(`<span class="saved">Saved</span>`);setTimeout(()=>{if(MSG[id]&&MSG[id].includes("Saved"))show("")},6000);}'),
    ('catch(err){msg.innerHTML=`<span class="err">Not saved. Reload and enter the password again.</span>`;console.warn(err)}',
     'catch(err){show(`<span class="err">Not saved. Reload and enter the password again.</span>`);console.warn(err)}'),
    ('B.onActions(recs=>{REC=recs;render()});',
     'const typing=()=>{const a=document.activeElement;return view==="track"&&a&&a.closest&&a.closest("#tbl")&&a.tagName==="TEXTAREA"};\n'
     'B.onActions(recs=>{REC=recs;if(typing()){PENDING=true;return}render()});\n'
     'document.addEventListener("focusout",()=>setTimeout(()=>{if(PENDING&&!typing()){PENDING=false;render()}},0));'),
]
for a, b in swaps:
    assert t.count(a) == 1, a
    t = t.replace(a, b)
p.write_text(t, encoding="utf-8")
print("patched", len(swaps))
