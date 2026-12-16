"""Génère l'interface dynamique de Disaster Intelligence (page HTML autonome).

Usage, à la racine du dépôt :
    python build_interface.py                  -> 8_Interface/index.html
    python build_interface.py <racine> <sortie.html>

Lit : fond de carte (mar_admin2.shp), predictions_val_test.csv,
comparaison_detail_complet.csv. Aucune connexion Internet n'est nécessaire
pour ouvrir la page produite (double-clic ou GitHub Pages).
"""
import json, math, re, sys
from pathlib import Path
import geopandas as gpd
import pandas as pd

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
out = Path(sys.argv[2]) if len(sys.argv) > 2 else root / "8_Interface" / "index.html"
SHP = root / "2_Donnees/fond_de_carte/fond_de_carte/mar_admin2.shp"
PRED = root / "4_Modeles_sauvegardes/predictions_val_test.csv"
CMP = root / "5_Cartes_et_figures/comparaison_detail_complet.csv"

def propre(n):
    n = re.sub(r"^(Province|Prefecture|Préfecture)\s+(de\s+|d'?\s*|du\s+|of\s+)?", "", n.strip())
    return re.sub(r"\s+(Province|Prefecture)$", "", n).strip()

# --- provinces -> chemins SVG (projection équirectangulaire corrigée de la latitude)
g = gpd.read_file(SHP)
g.columns = [c.lower() if c != "geometry" else c for c in g.columns]
g["geometry"] = g.geometry.simplify(0.01, preserve_topology=True)
x0, y0, x1, y1 = g.total_bounds
S, K = 72.0, math.cos(math.radians(32))
px = lambda lon: (lon - x0) * K * S
py = lambda lat: (y1 - lat) * S
def chemin(geom):
    polys = geom.geoms if geom.geom_type == "MultiPolygon" else [geom]
    d = []
    for p in polys:
        for ring in [p.exterior, *p.interiors]:
            pts = [f"{px(x):.1f},{py(y):.1f}" for x, y in ring.coords]
            d.append("M" + "L".join(pts) + "Z")
    return "".join(d)
g = g.sort_values("adm2_pcode").reset_index(drop=True)
idx = {c: i for i, c in enumerate(g.adm2_pcode)}
P = [{"c": r.adm2_pcode, "n": propre(r.adm2_name), "d": chemin(r.geometry)} for r in g.itertuples()]

# --- prédictions : une ligne par province et par mois (2023-2025)
df = pd.read_csv(PRED)
df["annee"] = df["mois"].str[:4].astype(int)
df["mm"] = df["mois"].str[5:7].astype(int)
cols = ["proba_boost_y1", "proba_boost_y3", "proba_boost_y5", "proba_rf_y1", "proba_rf_y3", "proba_rf_y5"]
R = [[idx[r.adm2_pcode], r.annee, r.mm, int(r.y1), int(r.y3), int(r.y5)]
     + [int(round(getattr(r, c) * 1000)) for c in cols] for r in df.itertuples()]

# --- seuils et comparaison des modèles
cmp_ = pd.read_csv(CMP)
T = {"b": [], "r": []}
for cible in ["y1", "y3", "y5"]:
    sub = cmp_[cmp_.cible == cible]
    T["b"].append(float(sub[sub.modele == "Boosting"].seuil.iloc[0]))
    T["r"].append(float(sub[sub.modele == "Forêt aléatoire"].seuil.iloc[0]))
M = [[r.cible, r.modele, r.PR_AUC_test, r.précision, r.rappel, r.F1] for r in cmp_.itertuples()]
D = {"W": round(px(x1)), "H": round(py(g.total_bounds[1])), "P": P, "R": R, "T": T, "M": M}

html = TEMPLATE = r'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Disaster Intelligence · Risque de feux au Maroc</title>
<meta name="claude:search" content="Tableau de bord interactif de risque de feux au Maroc : carte des provinces où l’on choisit la cible, le modèle (boosting ou forêt aléatoire), la période et le mois pour voir la probabilité estimée de détection de feux, un seuil d’alerte réglable avec rappel, précision et F1, le classement des provinces et la courbe saisonnière. Projet de master d’apprentissage automatique, estimation à partir de la météo et non prévision. Aussi : wildfire risk map Morocco, carte de risque d’incendie.">
<style>
:root{--bg:#f3f5fa;--card:#fff;--ink:#14213d;--mut:#5b6678;--line:#d3dae6;--acc:#1f4e9c;--acc2:#e08a00;--soft:#e8eef8;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#0e1626;--card:#17223a;--ink:#e8edf7;--mut:#9eabc3;--line:#2b3a59;--acc:#79a6ff;--acc2:#ffb938;--soft:#1f2d4a}}
:root[data-theme="dark"]{--bg:#0e1626;--card:#17223a;--ink:#e8edf7;--mut:#9eabc3;--line:#2b3a59;--acc:#79a6ff;--acc2:#ffb938;--soft:#1f2d4a}
html{scroll-padding-top:env(safe-area-inset-top,0px)}
*,*::before,*::after{box-sizing:inherit}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}
header{padding:20px 20px 4px;max-width:1180px;margin:0 auto}
h1{margin:0;font-size:1.6rem}h2{margin:0 0 10px;font-size:1.02rem}
.sub{color:var(--mut);margin:2px 0 8px}
.badge{display:inline-block;background:var(--soft);color:var(--acc);border-radius:99px;padding:3px 12px;font-size:.82rem;font-weight:600}
main{max-width:1180px;margin:0 auto;padding:10px 20px 30px;display:grid;gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;min-width:0}
.ctl{display:flex;flex-wrap:wrap;gap:16px 24px;align-items:flex-end}
.ctl label,.lb{display:block;font-size:.76rem;color:var(--mut);margin-bottom:4px;font-weight:600;text-transform:uppercase;letter-spacing:.03em}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:10px;overflow:hidden}
.seg button{border:0;background:transparent;color:var(--ink);padding:7px 13px;font:inherit;cursor:pointer}
.seg button.on{background:var(--acc);color:#fff}
select,button.rs{font:inherit;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:10px;padding:7px 10px}
input[type=range]{width:210px;accent-color:var(--acc);vertical-align:middle}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.kpi b{display:block;font-size:1.55rem;line-height:1.15}.kpi span{font-size:.76rem;color:var(--mut)}
.kpi small{display:block;color:var(--mut);font-size:.74rem}
.grid{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:14px}
.col{display:grid;gap:14px;align-content:start}
@media (max-width:820px){.grid{grid-template-columns:1fr}}
#map{width:100%;height:auto;max-height:560px;display:block}
#map path{stroke:var(--line);stroke-width:.6;cursor:pointer}#map path:hover{opacity:.8}
#map path.sel{stroke:var(--ink);stroke-width:2.2}
.leg{display:flex;align-items:center;gap:8px;font-size:.78rem;color:var(--mut);margin-top:8px}
.leg i{flex:1;height:9px;border-radius:5px;background:linear-gradient(90deg,#ffffcc,#fed976,#fd8d3c,#e31a1c,#800026)}
.rk{display:grid;grid-template-columns:116px 1fr 52px;gap:8px;align-items:center;padding:3px 4px;border-radius:7px;cursor:pointer;font-size:.88rem}
.rk:hover,.rk.on{background:var(--soft)}.rk .bar{height:9px;background:var(--soft);border-radius:5px;overflow:hidden}
.rk .bar b{display:block;height:100%;background:var(--acc)}.rk em{font-style:normal;text-align:right;font-variant-numeric:tabular-nums}
.rk .nm{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#curve{width:100%;height:auto}.gr{stroke:var(--line);stroke-width:.6}.ax{fill:var(--mut);font-size:9px}
table{width:100%;border-collapse:collapse;font-size:.88rem}th,td{padding:7px 8px;border-bottom:1px solid var(--line);text-align:right}
th:first-child,td:first-child{text-align:left}th{color:var(--mut);font-size:.76rem;text-transform:uppercase}tr.on td{background:var(--soft);font-weight:600}
.mut{color:var(--mut);font-size:.84rem}ul{margin:6px 0 0;padding-left:20px}li{margin:3px 0}
.wr{overflow-x:auto}
#tip{position:fixed;display:none;pointer-events:none;background:var(--ink);color:var(--bg);padding:7px 10px;border-radius:8px;font-size:.82rem;z-index:9;max-width:230px}
footer{max-width:1180px;margin:0 auto;padding:0 20px 24px;color:var(--mut);font-size:.8rem}
</style></head><body>
<header><h1>Disaster Intelligence</h1>
<p class="sub">Estimation du risque de détection de feux de forêt au Maroc, par province et par mois, à partir de la météo.</p>
<span class="badge">Estimation du risque, pas une prévision</span></header>
<main>
<section class="card ctl">
<div><span class="lb">Cible : feux détectés</span><div class="seg" id="sT"></div></div>
<div><span class="lb">Modèle</span><div class="seg" id="sM"></div></div>
<div><label for="per">Période</label><select id="per"></select></div>
<div><label for="mon">Mois</label><select id="mon"></select></div>
<div><label for="th">Seuil d’alerte : <b id="thv"></b></label><input id="th" type="range" min="0" max="1" step="0.01"> <button class="rs" id="rs">Seuil optimal</button></div>
</section>
<section class="kpis" id="kpi"></section>
<div class="grid">
<section class="card"><h2 id="mt"></h2><svg id="map" role="img" aria-label="Carte des provinces du Maroc colorée selon la probabilité estimée"></svg>
<div class="leg"><span id="l0">0 %</span><i></i><span id="l1"></span></div><p class="mut" id="mn"></p></section>
<div class="col">
<section class="card"><h2 id="rt"></h2><div id="rank"></div></section>
<section class="card"><h2 id="ct"></h2><svg id="curve" viewBox="0 0 320 168"></svg>
<p class="mut"><b style="color:var(--acc)">━ Probabilité estimée</b> · <b style="color:var(--acc2)">━ Fréquence observée</b> · <span>┅ seuil</span></p><p class="mut" id="cn"></p></section>
</div></div>
<section class="card"><h2 id="mdt"></h2><div class="wr"><table id="mod"></table></div>
<p class="mut">Valeurs sur le test 2024–2025 ; précision, rappel et F1 au seuil choisi sur 2023 (maximisation du F1).</p></section>
<section class="card"><h2>Comment lire cette page</h2><ul>
<li><b>La carte</b> montre, pour chaque province, la probabilité moyenne estimée qu’au moins un feu soit détecté dans le mois. Cliquez sur une province pour voir sa courbe saisonnière.</li>
<li><b>Le seuil d’alerte</b> transforme la probabilité en décision. Le baisser détecte plus de feux (rappel) mais déclenche plus de fausses alertes ; le relever fait l’inverse.</li>
<li><b>Rappel</b> : part des feux réels signalés. <b>Précision</b> : part des alertes justifiées. <b>F1</b> : compromis entre les deux.</li>
<li><b>Limites</b> : 24 mois de test, une détection satellite n’est pas toujours un feu de forêt, météo prise au centroïde de la province. La météo n’ajoute que peu à la connaissance de la province et du mois.</li></ul></section>
</main>
<footer>Données : NASA FIRMS (détections VIIRS), Open-Meteo / ERA5, limites administratives du Maroc. Projet de master MSD (FST Settat), module Intelligence artificielle et machine learning, ARIRI Camelea et BOUJADI Ihssane. Code et rapport : github.com/1camelea/Disaster_Intelligence_Incendies</footer>
<div id="tip"></div>
<script>
const D=__DATA__;
const $=s=>document.querySelector(s),MO=['Janvier','Février','Mars','Avril','Mai','Juin','Juillet','Août','Septembre','Octobre','Novembre','Décembre'];
const TL=['au moins 1 détection','au moins 3 détections','au moins 5 détections'],TS=['y1','y3','y5'];
const PL={test:'Test 2024–2025','2024':'Année 2024','2025':'Année 2025','2023':'Validation 2023'};
const S={t:0,m:'b',p:'test',mo:0,th:null,sel:-1};
const ST=[[255,255,204],[254,217,118],[253,141,60],[227,26,28],[128,0,38]];
const pc=v=>Math.round(v*100)+' %',f3=v=>v.toFixed(3).replace('.',',');
const col=t=>{t=Math.max(0,Math.min(1,t))*4;const i=Math.min(3,Math.floor(t)),f=t-i,a=ST[i],b=ST[i+1];return 'rgb('+a.map((x,k)=>Math.round(x+(b[k]-x)*f)).join(',')+')'};
const pr=r=>r[(S.m==='b'?6:9)+S.t]/1000;
const rows=all=>D.R.filter(r=>(S.p==='test'?r[1]>=2024:r[1]==S.p)&&(all||!S.mo||r[2]==S.mo));
function agg(rs){const a=D.P.map(()=>({s:0,y:0,n:0}));for(const r of rs){const o=a[r[0]];o.s+=pr(r);o.y+=r[3+S.t];o.n++}return a}
function met(rs){let tp=0,fp=0,fn=0;for(const r of rs){const a=pr(r)>=S.th,y=r[3+S.t];if(a&&y)tp++;else if(a)fp++;else if(y)fn++}
const P=tp/(tp+fp)||0,R=tp/(tp+fn)||0;return{tp,fp,fn,P,R,F:2*P*R/(P+R)||0,n:rs.length}}
function seg(el,opts,get,set){el.innerHTML=opts.map(([v,l])=>'<button data-v="'+v+'" aria-pressed="'+(String(get())===String(v))+'" class="'+(String(get())===String(v)?'on':'')+'">'+l+'</button>').join('');
el.onclick=e=>{const b=e.target.closest('button');if(b){set(b.dataset.v);S.th=null;ctl();render()}}}
function ctl(){seg($('#sT'),[[0,'≥ 1'],[1,'≥ 3'],[2,'≥ 5']],()=>S.t,v=>S.t=+v);seg($('#sM'),[['b','Boosting'],['r','Forêt aléatoire']],()=>S.m,v=>S.m=v)}
$('#per').innerHTML=Object.entries(PL).map(([k,l])=>'<option value="'+k+'">'+l+'</option>').join('');
$('#mon').innerHTML='<option value="0">Tous les mois</option>'+MO.map((m,i)=>'<option value="'+(i+1)+'">'+m+'</option>').join('');
$('#per').onchange=e=>{S.p=e.target.value;render()};$('#mon').onchange=e=>{S.mo=+e.target.value;render()};
$('#th').oninput=e=>{S.th=+e.target.value;render()};$('#rs').onclick=()=>{S.th=null;render()};
const map=$('#map'),tip=$('#tip');map.setAttribute('viewBox','0 0 '+D.W+' '+D.H);
map.innerHTML=D.P.map((p,i)=>'<path data-i="'+i+'" d="'+p.d+'"/>').join('');
const paths=[...map.querySelectorAll('path')];let A=[];
map.onpointermove=e=>{const p=e.target.closest('path');if(!p){tip.style.display='none';return}const i=+p.dataset.i,o=A[i];
tip.innerHTML='<b>'+D.P[i].n+'</b><br>Probabilité estimée : '+pc(o.n?o.s/o.n:0)+'<br>Fréquence observée : '+pc(o.n?o.y/o.n:0);
tip.style.display='block';tip.style.left=Math.min(e.clientX+14,innerWidth-240)+'px';tip.style.top=(e.clientY+14)+'px'};
map.onpointerleave=()=>tip.style.display='none';
map.onclick=e=>{const p=e.target.closest('path');const i=p?+p.dataset.i:-1;S.sel=i===S.sel?-1:i;render()};
$('#rank').onclick=e=>{const r=e.target.closest('.rk');if(r){const i=+r.dataset.i;S.sel=i===S.sel?-1:i;render()}};
function curve(){const rs=rows(true).filter(r=>S.sel<0||r[0]===S.sel),a=Array.from({length:12},()=>({s:0,y:0,n:0}));
for(const r of rs){const o=a[r[2]-1];o.s+=pr(r);o.y+=r[3+S.t];o.n++}
const ps=a.map(o=>o.n?o.s/o.n:0),ys=a.map(o=>o.n?o.y/o.n:0),mx=Math.max(.2,Math.ceil(Math.max(...ps,...ys,S.th)*10)/10);
const X=i=>34+i*276/11,Y=v=>136-v/mx*126,L=v=>v.map((q,i)=>X(i)+','+Y(q)).join(' ');let g='';
for(let k=0;k<=4;k++){const v=mx*k/4;g+='<line class="gr" x1="34" x2="310" y1="'+Y(v)+'" y2="'+Y(v)+'"/><text class="ax" x="30" y="'+(Y(v)+3)+'" text-anchor="end">'+Math.round(v*100)+'</text>'}
if(S.mo)g+='<rect x="'+(X(S.mo-1)-11)+'" y="10" width="22" height="126" fill="var(--soft)"/>';
g+='<line x1="34" x2="310" y1="'+Y(S.th)+'" y2="'+Y(S.th)+'" stroke="var(--mut)" stroke-dasharray="3 3"/>';
g+='<polyline points="'+L(ys)+'" fill="none" stroke="var(--acc2)" stroke-width="2"/><polyline points="'+L(ps)+'" fill="none" stroke="var(--acc)" stroke-width="2.4"/>';
g+=[...'JFMAMJJASOND'].map((m,i)=>'<text class="ax" x="'+X(i)+'" y="152" text-anchor="middle">'+m+'</text>').join('');$('#curve').innerHTML=g;
const d=ps.map((p,i)=>p-ys[i]),k=d.reduce((b,v,i)=>Math.abs(v)>Math.abs(d[b])?i:b,0);
$('#cn').textContent='Écart le plus fort en '+MO[k].toLowerCase()+' : le modèle '+(d[k]>0?'surestime':'sous-estime')+' le risque de '+Math.round(Math.abs(d[k])*100)+' points en moyenne.'}
function render(){if(S.th===null)S.th=D.T[S.m][S.t];$('#th').value=S.th;$('#thv').textContent=S.th.toFixed(2).replace('.',',');
const rs=rows(),a=agg(rs);A=a;const mv=a.map(o=>o.n?o.s/o.n:0),mx=Math.max(.05,...mv),m=met(rs);
const mean=rs.reduce((s,r)=>s+pr(r),0)/rs.length,al=mv.filter(v=>v>=S.th).length,sc=PL[S.p]+' · '+(S.mo?MO[S.mo-1]:'tous les mois');
$('#kpi').innerHTML=[['Risque moyen estimé',pc(mean),'toutes provinces'],['Provinces en alerte',al+' / '+D.P.length,'probabilité moyenne ≥ seuil'],['Rappel',pc(m.R),m.tp+' feux détectés, '+m.fn+' manqués'],['Précision',pc(m.P),m.fp+' fausses alertes'],['F1',f3(m.F),m.n+' cas province-mois']].map(k=>'<div class="kpi"><span>'+k[0]+'</span><b>'+k[1]+'</b><small>'+k[2]+'</small></div>').join('');
paths.forEach((p,i)=>{p.style.fill=col(mv[i]/mx);p.classList.toggle('sel',i===S.sel)});
$('#l1').textContent=pc(mx);$('#mt').textContent='Probabilité estimée de détection ('+TL[S.t]+') · '+sc;
$('#mn').textContent=S.p==='2023'?'Validation 2023 : le seuil et les réglages y ont été choisis, les résultats sont optimistes.':'Moyenne des probabilités estimées par le modèle sur la période choisie. Cliquez sur une province pour la détailler.';
const top=mv.map((v,i)=>[v,i]).sort((x,y)=>y[0]-x[0]).slice(0,10);$('#rt').textContent='Dix provinces les plus exposées';
$('#rank').innerHTML=top.map(([v,i])=>'<div class="rk'+(i===S.sel?' on':'')+'" data-i="'+i+'"><span class="nm">'+D.P[i].n+'</span><span class="bar"><b style="width:'+(v/mx*100)+'%"></b></span><em>'+pc(v)+'</em></div>').join('');
$('#ct').textContent='Saisonnalité · '+(S.sel<0?'ensemble du Maroc':D.P[S.sel].n);curve();
const cb='y'+[1,3,5][S.t];$('#mdt').textContent='Comparaison des modèles · '+TL[S.t];
$('#mod').innerHTML='<tr><th>Modèle</th><th>PR-AUC</th><th>Précision</th><th>Rappel</th><th>F1</th></tr>'+D.M.filter(r=>r[0]===cb).map(r=>'<tr class="'+((r[1]==='Boosting'&&S.m==='b')||(r[1]==='Forêt aléatoire'&&S.m==='r')?'on':'')+'"><td>'+r[1]+'</td><td>'+f3(r[2])+'</td><td>'+f3(r[3])+'</td><td>'+f3(r[4])+'</td><td>'+f3(r[5])+'</td></tr>').join('')}
ctl();render();
</script></body></html>'''.replace("__DATA__", json.dumps(D, ensure_ascii=False, separators=(",", ":")))
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(html, encoding="utf-8")
print(f"{out} : {out.stat().st_size / 1024:.0f} Ko, {len(P)} provinces, {len(R)} lignes")
