"""Generate a self-contained HTML plot with no network dependencies."""
import json


def export_html(path, x, profiles, picks, chosen, truth):
    data = [dict(row, series=profiles[row['samples']].round(3).tolist()) for row in picks]
    payload = json.dumps(dict(rows=data, x=x.tolist(), start=chosen, truth=truth))
    path.write_text("""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Peak spacing | Synthetic strain</title>
<style>
body{margin:6vw auto;padding:0 4vw;max-width:850px;color:#142f46;font:17px/1.55 system-ui}
b{color:#007a78;font-size:14px;letter-spacing:.1em}h1{line-height:1.15}
svg{width:100%;margin:20px 0}text{fill:#142f46;font-size:15px}
input{width:100%;accent-color:#007a78}output{font-weight:650}
</style>
<b>SYNTHETIC STRAIN &nbsp; / &nbsp; 115</b>
<h1>Do the picks move as you average?</h1>
<p>Drag the slider to average more samples around 60 s. The dashed lines mark the known centers. Orange dots mark the two maxima.</p>
<label for="window">Averaging window &nbsp; <output id="readout"></output></label>
<input type="range" id="window" min="0" step="1">
<svg viewBox="0 0 820 340" role="img" aria-label="Strain profiles with true centers and picked maxima"></svg>
<output id="summary" aria-live="polite"></output>
<p>Gray shows one sample. Teal shows the selected profile. One realization can get worse even when the mean error falls across many trials.</p>
<script>
const data = """ + payload + """;
const slider=document.querySelector('input'), plot=document.querySelector('svg');
slider.max=data.rows.length-1; slider.value=data.start;
const X=x=>435+x*2.4,Y=y=>186-y*1.08;
const line=(row,color)=>`<polyline fill="none" stroke="${color}" stroke-width="2" points="${row.series.map((v,i)=>X(data.x[i])+','+Y(v)).join(' ')}"/>`;
function draw(){
 const r=data.rows[+slider.value];
 document.querySelector('#readout').textContent=r.samples+' samples · '+r.span_s+' s span';
 plot.innerHTML=[-50,0,50,100].map(y=>`<path stroke="#dae5ef" d="M75 ${Y(y)}h720"/><text x="65" y="${Y(y)+5}" text-anchor="end">${y}</text>`).join('')
 +[-150,-100,-50,0,50,100,150].map(x=>`<text x="${X(x)}" y="300" text-anchor="middle">${x}</text>`).join('')
 +'<text x="15" y="20">Strain (nε)</text><text x="435" y="333" text-anchor="middle">Position along fiber (m)</text>'
 +[-1,1].map(s=>`<path stroke="#142f46" stroke-dasharray="5 4" d="M${X(s*data.truth/2)} 28v242"/>`).join('')
 +line(data.rows[0],'#bccbd6')+line(r,'#007a78')
 +[r.left_m,r.right_m].map(x=>`<circle cx="${X(x)}" cy="${Y(r.series[data.x.indexOf(x)])}" r="6" fill="#c54521"/>`).join('');
 document.querySelector('#summary').textContent='Picks at '+r.left_m+' and '+r.right_m+' m · Spacing '+r.spacing_m+' m · Signed error '+r.error_m+' m';
}
slider.oninput=draw; draw();
</script></html>""")
