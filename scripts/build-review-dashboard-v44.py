#!/usr/bin/env python3
"""Build filtered REVIEW_IMAGES.html for V44 art validation."""
from __future__ import annotations
from pathlib import Path
from collections import Counter
import json

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "REPORTS_V44"
CAT = json.loads((DATA / "catalog-input.json").read_text(encoding="utf-8"))
CARDS = {c["id"]: c for c in CAT["items"] + CAT["relics"]}


def read(p, default):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def main():
    groups = read(DATA / "source-groups.json", [])
    results = read(DATA / "candidates.json", {})
    oa = read(DATA / "object-art.json", [])
    byid = {r["id"]: r for r in oa}
    records = []
    for g in groups:
        status_counts = Counter(byid.get(i, {}).get("status", "MISSING") for i in g["ids"])
        primary = status_counts.most_common(1)[0][0] if status_counts else "MISSING"
        cat = CARDS.get(g["ids"][0], {}).get("category", "")
        base = {
            "universe": g["universe"],
            "names": g["names"],
            "category": cat,
            "kind": g["kind"],
            "object_status": dict(status_counts),
            "primary_status": primary,
            "group": g["group"],
            "ids": g["ids"],
            "query": g["query"],
        }
        cands = results.get(g["group"], [])
        if cands:
            for c in cands:
                records.append({**c, **base})
        else:
            records.append(
                {
                    **base,
                    "candidate_id": "missing|" + g["group"],
                    "title": "(aucun candidat)",
                    "url": "",
                    "source_page": "",
                    "file_page": "",
                    "score": 0,
                    "license": "",
                    "source_kind": "NONE",
                }
            )
    payload = json.dumps(records, ensure_ascii=False).replace("<", "\\u003c")
    statuses = json.dumps(dict(Counter(r.get("status", "MISSING") for r in oa)), ensure_ascii=False)
    html = HTML.replace("DATA_PAYLOAD", payload).replace("STATUS_JSON", statuses)
    out = DATA / "REVIEW_IMAGES.html"
    out.write_text(html, encoding="utf-8")
    print("Review dashboard", out, "rows", len(records))


HTML = r"""<!doctype html><meta charset="utf-8"><title>KI ARENA V44 · Validation images</title>
<style>
:root{--bg:#120e10;--panel:#1d1719;--line:#5a4748;--text:#eee9df;--muted:#b7aaa3;--accent:#c43b3b;--metal:#c9b089}
body{background:radial-gradient(1200px 600px at 10% -10%,#3a1518,#120e10 55%);color:var(--text);font:15px "Segoe UI",system-ui;margin:0;padding:24px}
h1{font-size:28px;margin:0 0 8px}a{color:#e8c29a}p{color:var(--muted);max-width:920px}
header{position:sticky;top:0;z-index:5;background:#120e10f2;backdrop-filter:blur(8px);padding:12px 0 14px;border-bottom:1px solid #5a474866;display:flex;flex-wrap:wrap;gap:8px;align-items:center}
input,button,select{background:#2b2225;color:#fff;border:1px solid #76635d;border-radius:6px;padding:8px 10px}
button{cursor:pointer}button.primary{background:linear-gradient(120deg,#7a1f24,#c43b3b);border-color:#e08a8a}
article{display:grid;grid-template-columns:150px 1fr;gap:14px;padding:14px;background:var(--panel);border:1px solid var(--line);border-radius:10px;margin:12px 0}
article img{width:150px;height:165px;object-fit:contain;background:#0c0a0b;border:1px solid #3a3032}
small{color:var(--muted)}label{display:block;margin:7px 0}
.badge{display:inline-block;padding:2px 7px;border-radius:4px;border:1px solid #766;font-size:11px;margin-right:4px}
.badge.strong{border-color:#7dcea0;color:#9ee0b8}.badge.review{border-color:#e0c27a;color:#f0d79a}.badge.missing{border-color:#c76}.badge.editorial{border-color:#9aa}
#summary{font-size:12px;color:var(--metal);width:100%}
</style>
<h1>V44 · Contrôle des images</h1>
<p>Statuts stricts : SOURCED_STRONG · NEEDS_REVIEW · MISSING · ORIGINAL_DESIGNED. Jamais « authentique » sans preuve. Images distantes chargées uniquement après clic. Export : approvals-v44.json</p>
<header>
<input id="q" placeholder="Nom / univers / id" style="min-width:220px">
<select id="f-universe"><option value="">Tous univers</option></select>
<select id="f-category"><option value="">Toutes catégories</option></select>
<select id="f-status"><option value="">Tous statuts objet</option>
<option>SOURCED_STRONG</option><option>SOURCE_APPROVED</option><option>NEEDS_REVIEW</option><option>MISSING</option>
<option>EDITORIAL_ATLAS_COMPOSITION</option><option>EDITORIAL_FRUIT_NOT_CANON</option><option>LOCAL_SUBJECT_REVIEWED</option><option>ORIGINAL_DESIGNED</option></select>
<select id="f-kind"><option value="">Tous kinds</option></select>
<button id="prev">Précédent</button><button id="next">Suivant</button><span id="page"></span>
<button id="export" class="primary">Exporter approvals-v44.json</button>
<input type="file" id="restore" accept=".json">
<span id="count"></span>
<div id="summary"></div>
</header>
<main id="items"></main>
<script>
const rows=DATA_PAYLOAD; const STATUS_SUMMARY=STATUS_JSON;
let approved={}, page=0;
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const uniq=k=>[...new Set(rows.map(r=>r[k]).filter(Boolean))].sort();
for(const [id,vals] of [['f-universe',uniq('universe')],['f-category',uniq('category')],['f-kind',uniq('kind')]]){
  const s=document.getElementById(id); for(const v of vals){const o=document.createElement('option');o.value=v;o.textContent=v;s.append(o)}
}
document.getElementById('summary').textContent='Inventaire object-art : '+Object.entries(STATUS_SUMMARY).map(([k,v])=>k+'='+v).join(' · ');
const count=()=>document.getElementById('count').textContent=Object.keys(approved).length+' approuvées';
function filtered(){
  const q=document.getElementById('q').value.toLowerCase();
  const u=document.getElementById('f-universe').value;
  const cat=document.getElementById('f-category').value;
  const st=document.getElementById('f-status').value;
  const k=document.getElementById('f-kind').value;
  return rows.filter(r=>{
    if(u && r.universe!==u) return false;
    if(cat && r.category!==cat) return false;
    if(k && r.kind!==k) return false;
    if(st && r.primary_status!==st) return false;
    const hay=(r.query+' '+r.universe+' '+(r.names||[]).join(' ')+' '+(r.ids||[]).join(' ')+' '+r.primary_status).toLowerCase();
    return !q || hay.includes(q);
  });
}
function render(){
  const a=filtered(), max=Math.max(0,Math.ceil(a.length/30)-1); page=Math.max(0,Math.min(page,max));
  document.getElementById('page').textContent=(page+1)+' / '+(max+1)+' · '+a.length+' lignes';
  document.getElementById('items').innerHTML=a.slice(page*30,page*30+30).map(r=>{
    const st=r.primary_status||'MISSING';
    const cls=st.includes('STRONG')||st==='SOURCE_APPROVED'?'strong':st.includes('EDITORIAL')||st==='ORIGINAL_DESIGNED'?'editorial':st==='MISSING'?'missing':'review';
    const noImg=!r.url;
    return `<article data-cid="${esc(r.candidate_id)}"><div>${noImg?'<small>Pas de candidat réseau</small>':`<img alt=""><button class="load">Voir l’image</button>`}</div><div>
    <b>${esc(r.universe)} · ${esc(r.query)}</b>
    <div><span class="badge ${cls}">${esc(st)}</span><span class="badge">${esc(r.kind||'')}</span><span class="badge">${esc(r.category||'')}</span></div>
    <p>${esc(r.title)} <small>Score ${r.score} · ${(r.ids||[]).length} carte(s)</small></p>
    <p>${r.source_page?`<a href="${esc(r.source_page)}" target="_blank" rel="noopener noreferrer">Source</a>`:''} ${r.file_page?`· <a href="${esc(r.file_page)}" target="_blank" rel="noopener noreferrer">Fiche</a>`:''}</p>
    <small>Licence : ${esc(r.license||'—')}</small>
    ${noImg?'<p><small>ORIGINAL_DESIGNED dédié ou fichier local via approvals local_path.</small></p>':`
    <label>Justification droits <input class="rights" value="${esc(approved[r.candidate_id]?.rights||'')}"></label>
    <label>Nature <select class="kind"><option value="canonical_excerpt">canonique vérifié → SOURCED_STRONG</option><option value="editorial_illustration">éditorial autorisé → SOURCE_APPROVED</option></select></label>
    <label><input class="check" type="checkbox" ${approved[r.candidate_id]?'checked':''}> Identité + droits confirmés</label>`}
    <small>${esc((r.names||[]).join(' · '))}</small></div></article>`;
  }).join('');
  for(const el of document.querySelectorAll('article')){
    const r=rows.find(x=>x.candidate_id===el.dataset.cid); if(!r||!r.url) continue;
    const ch=el.querySelector('.check'), rights=el.querySelector('.rights'), kind=el.querySelector('.kind');
    if(approved[r.candidate_id]) kind.value=approved[r.candidate_id].kind;
    el.querySelector('.load').onclick=()=>{el.querySelector('img').src=r.url};
    const save=()=>{
      if(ch.checked&&rights.value.trim()){
        for(const k in approved) if(approved[k].group===r.group&&k!==r.candidate_id) delete approved[k];
        approved[r.candidate_id]={...r,rights:rights.value.trim(),identity_verified:true,permission_verified:true,kind:kind.value};
      } else delete approved[r.candidate_id];
      count();
    };
    ch.onchange=()=>{if(ch.checked&&!rights.value.trim()){ch.checked=false;alert('Justification nécessaire.')}save()};
    rights.onchange=save; kind.onchange=save;
  }
  count();
}
document.getElementById('q').oninput=()=>{page=0;render()};
['f-universe','f-category','f-status','f-kind'].forEach(id=>document.getElementById(id).onchange=()=>{page=0;render()});
document.getElementById('prev').onclick=()=>{page--;render()};
document.getElementById('next').onclick=()=>{page++;render()};
document.getElementById('export').onclick=()=>{
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([JSON.stringify(Object.values(approved),null,2)],{type:'application/json'}));
  a.download='approvals-v44.json';a.click();URL.revokeObjectURL(a.href);
};
document.getElementById('restore').onchange=async e=>{try{for(const r of JSON.parse(await e.target.files[0].text()))approved[r.candidate_id]=r;render()}catch{alert('Fichier invalide')}};
render();
</script>
"""

if __name__ == "__main__":
    main()
