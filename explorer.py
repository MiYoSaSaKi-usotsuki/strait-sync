"""Build the self-contained browser explorer from computed timetables."""
from study import BASE, OUT, ROOT
import json

PAGE = """<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>海口接驳实验 · Strait Sync</title>
<style>
*{box-sizing:border-box}body{margin:auto;background:#f9f8f1;color:#0b3141;font:16px/1.6 system-ui,sans-serif;font-variant-numeric:tabular-nums}
main{max-width:890px;margin:auto;padding:32px 5%}header,section{border-bottom:1px solid #bbc9c6;padding:20px 0}
header{font-size:14px;letter-spacing:.07em;color:#006c61;font-weight:bold}
h1{font-size:clamp(28px,5vw,48px);line-height:1.2;margin:.6em 0}h2{font-size:20px;margin:.3em 0}
b,output{color:#006a60}output{font-weight:bold;font-size:22px}input,select{accent-color:#007a70;display:block;width:100%;height:40px;font:inherit}
select,button{border:1px solid #859d97;background:transparent;color:inherit;border-radius:4px;padding:5px 12px;cursor:pointer}
button{font:inherit;margin:5px 4px 0 0}button:hover{background:#d5e8df}
.grid{display:grid;grid-template-columns:1.4fr 1fr;gap:20px;align-items:end}
#count{font-size:50px;line-height:1.4;color:#72efcc}article{background:#0b3141;color:#fff;padding:20px 24px;margin:20px 0 0}
#dots{display:grid;grid-template-columns:repeat(14,1fr);gap:6px;margin:15px 0}
i{height:14px;border-radius:2px;background:#52717e}i.y{background:#72efcc}
table{width:100%;border-collapse:collapse;text-align:left;font-size:15px}
td,th{border-bottom:1px solid #d4ddda;padding:8px 0}th{background:#f9f8f1;position:sticky;top:0}
.good{color:#006a60;font-weight:700}small{display:block;color:#47656d;margin:18px 0}summary{cursor:pointer;color:#006a60}
@media(max-width:520px){body{font-size:15px}main{padding:10px 4%}table{font-size:13px}article{padding:16px}button{font-size:14px}.grid{gap:10px}}
</style>
<main>
<header>STRAIT SYNC　/　湛海高铁 · 海口接驳实验</header>
<h1>船晚了，车还赶得上吗？</h1>
<p>假设旅客已经完成下船和换乘，每半小时有一批人到海口站具备乘车条件，共 28 批。晚到 0 至 5 分钟都能赶上同一班车，并且等车不超过 10 分钟，记为有保障。</p>
<section>
<div class="grid">
<label>首批就绪　<output id="time"></output><input id="start" type="range" min="490" max="519" value="510"></label>
<label>每班最多调整<select id="radius"><option value="0">原表</option><option value="3">±3 分钟</option><option selected value="5">±5 分钟</option><option value="8">±8 分钟</option><option value="12">±12 分钟</option></select></label></div>
<button data-t="510">看 08:30</button><button data-t="492">看 08:12</button>
<article aria-live="polite"><strong id="count"></strong> 批有保障<div id="dots" aria-hidden="true"></div><div id="compare"></div></article>
<p id="local"></p>
<details><summary>这张图能说明什么？</summary><p>每个组合独立求解，使用 48 班海口至长流样本。首七班与末班固定，09:00 前不少于 10 班，相邻班次间隔 7–44 分钟，均匀随机到站的平均等待不超过原表。先最大化保障批数，再最小化本地平均等待。整体均值改善时，个别时段仍可能变差。</p>
<p>浅绿色代表有保障。批次等权且不考虑座位、线路冲突与船舶连锁晚点。实际接驳方式尚不确定，这里只研究海口站发车时刻。结果来自 150 组预计算，不能用于购票。</p></details></section>
<section><h2>逐批核对</h2><small>“—”表示没有一班车满足整个延误区间，仍可能搭乘后续列车。窗口含两端。</small>
<table><thead><tr><th>就绪</th><th>发车窗口</th><th>原表</th><th>选定方案</th></tr></thead><tbody id="connections"></tbody></table></section>
<details><summary>查看全部 48 班调整</summary><table><thead><tr><th>序号</th><th>原表</th><th>选定方案</th><th>变化 / 分</th></tr></thead><tbody id="moves"></tbody></table></details>
<small>数据取自海口至长流公开时刻样本。2026 年 12 月 · 独立情景研究，非官方运行图。</small></main>
<script>
const atlas=ATLAS,base=BASE_DATA;
const el=id=>document.getElementById(id), fmt=t=>t===undefined?'—':[Math.floor(t/60),t%60].map(x=>String(x).padStart(2,'0')).join(':');
function render(){
 const start=+el('start').value, radius=+el('radius').value, path=atlas.find(([a,r])=>a===start&&r===radius)[2];
 el('time').textContent=fmt(start);
 const waves=Array.from({length:28},(_,i)=>start+30*i);
 const match=p=>waves.map(a=>p.find(t=>t>=a+5&&t<=a+10));
 const now=match(path), orig=match(base), hits=p=>p.filter(v=>v!==undefined).length;
 el('count').textContent=hits(now)+' / 28';
 el('dots').innerHTML=now.map(t=>'<i class="'+(t?'y':'')+'"></i>').join('');
 el('compare').textContent='同一到站情景下，原表保障 '+hits(orig)+' 批。亮色格按时间排列。';
 const mean=p=>p.slice(1).reduce((s,v,j)=>s+(v-p[j])**2,0)/(2*(p[p.length-1]-p[0]));
 el('local').textContent='共调整 '+path.filter((t,j)=>t!==base[j]).length+' 班。本地随机到站平均等待 '+mean(path).toFixed(2)+' 分钟，原表 '+mean(base).toFixed(2)+' 分钟。';
 el('connections').innerHTML=waves.map((t,i)=>'<tr><td>'+fmt(t)+'</td><td>'+fmt(t+5)+'–'+fmt(t+10)+'</td><td>'+fmt(orig[i])+'</td><td class="'+(now[i]?'good':'')+'">'+fmt(now[i])+'</td></tr>').join('');
 el('moves').innerHTML=path.map((t,i)=>'<tr><td>'+(i+1)+'</td><td>'+fmt(base[i])+'</td><td>'+fmt(t)+'</td><td>'+(t-base[i])+'</td></tr>').join('');
}
el('start').oninput=render; el('radius').onchange=render;
document.querySelectorAll('button').forEach(b=>b.onclick=()=>{el('start').value=b.dataset.t;render()});render()
</script></html>"""

if __name__=='__main__':
    atlas=(OUT/'atlas.json').read_text()
    (ROOT/'Strait-Sync.html').write_text(PAGE.replace('ATLAS',atlas).replace('BASE_DATA',json.dumps(BASE)),encoding='utf8')
