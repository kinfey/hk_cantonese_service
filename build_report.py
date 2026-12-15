#!/usr/bin/env python3
"""Build out/index.html from out/results.json (self-contained page; audio is referenced relatively)."""
import json
from pathlib import Path

OUT = Path(__file__).parent / "out"
data = json.loads((OUT / "results.json").read_text())

TEMPLATE = r"""<!doctype html>
<html lang="zh-HK"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>粵語 TTS 中英混雜對比</title>
<style>
:root{--a:#1d4ed8;--b:#b45309;--ok:#15803d;--bad:#b91c1c;--bg:#fbfbf9;--card:#fff;--bd:#e5e5e0;--ink:#1a1a1a;--mute:#6b6b66}
*{box-sizing:border-box}
body{font-family:Georgia,"Noto Serif TC","Songti TC","PingFang HK",serif;margin:0;background:var(--bg);color:var(--ink);line-height:1.75;font-size:17px}
main{max-width:860px;margin:0 auto;padding:56px 24px 80px}
.kicker{font:600 12px/1 -apple-system,"Helvetica Neue",sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--mute)}
h1{font-size:34px;line-height:1.3;margin:12px 0 8px;font-weight:700;letter-spacing:-.01em}
.sub{color:var(--mute);margin:0 0 20px;font-size:16px}
.byline{font:13px -apple-system,"Helvetica Neue",sans-serif;color:var(--mute);border-top:1px solid var(--bd);border-bottom:1px solid var(--bd);padding:10px 0;margin-bottom:28px}
h2{font-size:22px;margin:44px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--bd)}
h2 .n{color:var(--mute);margin-right:8px;font-weight:400}
.abstract{background:#f3f3ee;border-left:3px solid var(--ink);padding:14px 18px;margin:0 0 8px;font-size:15.5px}
.abstract b{font-family:-apple-system,sans-serif;font-size:12px;letter-spacing:.12em;text-transform:uppercase}
.card{background:var(--card);border:1px solid var(--bd);border-radius:4px;padding:18px 20px;margin:18px 0}
table{border-collapse:collapse;width:100%;font-size:14.5px}
th{font:600 12px -apple-system,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:var(--mute)}
th,td{padding:8px 6px;border-bottom:1px solid var(--bd);text-align:left;vertical-align:top}
.A{color:var(--a)} .B{color:var(--b)} .tag{font-weight:700}
.bar{height:6px;border-radius:3px;background:#e5e5e0;overflow:hidden;min-width:100px}
.bar>i{display:block;height:100%}
.run{display:grid;grid-template-columns:36px 1fr 1fr;gap:16px;padding:12px 0;border-bottom:1px dashed var(--bd)}
.col audio{width:100%;height:34px;margin:4px 0}
.asr{font-size:15px;margin-top:4px;line-height:1.7;word-break:break-all}
.meta{font:12.5px -apple-system,"Helvetica Neue",sans-serif;color:var(--mute)}
figcaption,.cap{font:13px -apple-system,sans-serif;color:var(--mute);margin-top:8px}
mark.d{background:#fde2e2;color:var(--bad);border-radius:2px;padding:0 1px}
.pill{display:inline-block;padding:0 8px;border-radius:3px;font:12px -apple-system,sans-serif;margin-right:4px;border:1px solid}
.pill.y{color:var(--ok);border-color:#bbe5c9;background:#f0faf3} .pill.n{color:var(--bad);border-color:#f3c3c3;background:#fdf3f3}
.vote{margin-top:6px;font:13px -apple-system,sans-serif} .vote button{border:1px solid var(--bd);background:#fff;border-radius:3px;padding:3px 10px;cursor:pointer;margin-right:4px}
.vote button.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.toolbar{display:flex;gap:14px;align-items:center;flex-wrap:wrap;font:14px -apple-system,sans-serif}
button.big{border:1px solid var(--ink);background:#fff;border-radius:3px;padding:5px 12px;cursor:pointer;font:13px -apple-system,sans-serif}
button.big:hover{background:var(--ink);color:#fff}
.target{font-size:18px;font-weight:600}
footer{margin-top:56px;padding-top:14px;border-top:1px solid var(--bd);font:13px -apple-system,sans-serif;color:var(--mute)}
@media(max-width:640px){.run{grid-template-columns:1fr}h1{font-size:26px}}
</style></head><body><main>
<div class="kicker">Research Note · Cantonese TTS</div>
<h1>粵語 TTS 中英混雜對比</h1>
<p class="sub">macOS Sinji 與 hk-cantonese-cc0 Qwen3-TTS 在廣東話夾雜英文句子上的清晰度評測</p>
<div class="byline">方法:同一 ASR(Qwen3-ASR Cantonese,llama.cpp + Metal,temperature=0)回轉寫 · 指標:CER 與英文關鍵詞命中率</div>

<div class="abstract"><b>Abstract</b><br>用同一個 ASR 轉寫每段合成音頻,以字元錯誤率(CER)及英文詞命中率量化 TTS 讀得是否清晰,並提供盲測投票,方便主觀比較自然度。</div>

<h2><span class="n">1</span>實驗設定</h2>
<div class="card">
  <div class="toolbar">
    <label><input type="checkbox" id="blind"> 盲測模式(隱藏系統名稱、隨機左右位置)</label>
    <button class="big" id="export">匯出我的評分</button>
    <button class="big" id="reset">清除評分</button>
  </div>
  <div class="meta" style="margin-top:10px"><span class="tag A">A</span> = macOS Sinji(zh_HK,語速每次不同) &nbsp;
  <span class="tag B">B</span> = hk-cantonese-cc0 Qwen3-TTS(qwen3-tts.cpp,Metal,每次不同 seed)</div>
</div>

<h2><span class="n">2</span>結果總結</h2>
<div class="card"><div id="summary"></div></div>

<h2><span class="n">3</span>主觀評分</h2>
<div class="card"><div id="myscore" class="meta">尚未評分。</div></div>

<h2><span class="n">4</span>逐句樣本</h2>
<div id="sections"></div>
<footer>Generated locally · audio samples embedded for listening · votes stored in your browser only.</footer>

<script>
const DATA = __DATA__;
const NAME = {sinji:"A · Sinji", qwen:"B · Qwen3-TTS HK"};
const COLOR = {sinji:"var(--a)", qwen:"var(--b)"};
const store = JSON.parse(localStorage.getItem("tts_votes")||"{}");
const save = () => localStorage.setItem("tts_votes", JSON.stringify(store));
const $ = s => document.querySelector(s);
const pct = x => (x*100).toFixed(1)+"%";
const avg = a => a.length? a.reduce((x,y)=>x+y,0)/a.length : 0;
// stable pseudo-random order per clip for blind mode
const flip = (sid,run) => ((sid.charCodeAt(1)*31 + run*17) % 2) === 1;

function diffHTML(hyp, ref){
  const norm = s => s.replace(/[\s，。,.?？!！、；;：:"'「」]/g,"");
  const h = [...hyp], r = norm(ref).toLowerCase();
  // mark hypothesis chars that are not in the reference at the aligned position (LCS)
  const a = [...hyp.toLowerCase()], b = [...r];
  const keep = new Array(a.length).fill(false);
  const idx = []; a.forEach((c,i)=>{ if(!/[\s，。,.?？!！、；;：:"'「」]/.test(c)) idx.push(i); });
  const x = idx.map(i=>a[i]);
  const dp = Array.from({length:x.length+1},()=>new Array(b.length+1).fill(0));
  for(let i=x.length-1;i>=0;i--)for(let j=b.length-1;j>=0;j--)
    dp[i][j]= x[i]===b[j]? dp[i+1][j+1]+1 : Math.max(dp[i+1][j],dp[i][j+1]);
  let i=0,j=0; while(i<x.length&&j<b.length){ if(x[i]===b[j]){keep[idx[i]]=true;i++;j++} else if(dp[i+1][j]>=dp[i][j+1]) i++; else j++; }
  return h.map((c,k)=> (keep[k]||/[\s，。,.?？!！、；;：:"'「」]/.test(c))? c : `<mark class="d">${c}</mark>`).join("");
}

function summary(){
  let rows = "";
  for(const s of DATA){
    for(const sys of ["sinji","qwen"]){
      const cers = s.runs.map(r=>r[sys].cer);
      const exact = s.runs.filter(r=>r[sys].cer===0).length;
      let kwTxt = "—";
      if(s.keywords.length){
        const per = s.keywords.map(k=>s.runs.filter(r=>r[sys].hits[k]).length/s.runs.length);
        kwTxt = s.keywords.map((k,i)=>`${k} ${pct(per[i])}`).join(" · ");
      }
      rows += `<tr><td>${sys==="sinji"?s.text:""}</td><td style="color:${COLOR[sys]}"><b>${NAME[sys]}</b></td>
        <td>${s.runs.length}</td><td>${pct(avg(cers))}</td>
        <td>${exact}/${s.runs.length}</td><td>${kwTxt}</td>
        <td><div class="bar"><i style="width:${(1-Math.min(avg(cers),1))*100}%;background:${COLOR[sys]}"></i></div></td></tr>`;
    }
  }
  // overall
  let tot = "";
  for(const sys of ["sinji","qwen"]){
    const all = DATA.flatMap(s=>s.runs.map(r=>r[sys]));
    const kw = DATA.flatMap(s=>s.keywords.flatMap(k=>s.runs.map(r=>r[sys].hits[k])));
    tot += `<td style="color:${COLOR[sys]}"><b>${NAME[sys]}</b><br>平均 CER ${pct(avg(all.map(x=>x.cer)))}<br>
      完全正確 ${all.filter(x=>x.cer===0).length}/${all.length}<br>英文詞命中 ${pct(kw.filter(Boolean).length/kw.length)}</td>`;
  }
  $("#summary").innerHTML = `<table><tr>${tot}</tr></table><br>
   <table><tr><th>句子</th><th>系統</th><th>次數</th><th>平均 CER</th><th>完全正確</th><th>英文詞命中率</th><th></th></tr>${rows}</table>
   <div class="meta">CER = 字元錯誤率(去除標點與空格、英文小寫比較),越低越好。</div>`;
}

function vote(sid, run, v){ store[sid+"_"+run]=v; save(); render(); }

function render(){
  const blind = $("#blind").checked;
  let html = "";
  for(const s of DATA){
    html += `<div class="card"><div class="target">${s.text}</div>
      <div class="meta">共 ${s.runs.length} 次重複;關鍵英文詞:${s.keywords.join("、")||"無"}</div>`;
    for(const r of s.runs){
      let order = ["sinji","qwen"]; if(blind && flip(s.id,r.run)) order.reverse();
      const v = store[s.id+"_"+r.run];
      html += `<div class="run"><div class="meta">#${r.run}</div>`;
      order.forEach((sys,pos)=>{
        const c = r[sys];
        const label = blind? `<b>${pos?"右":"左"}</b>` : `<b style="color:${COLOR[sys]}">${NAME[sys]}</b>`;
        const result = blind? `<span class="meta">(揭曉前不顯示轉寫)</span>` :
          `<div class="asr">${diffHTML(c.asr,s.ref)}</div>
           <div class="meta">CER ${pct(c.cer)} · ${c.dur}s · ${sys==="sinji"?"語速 "+r.sinji_rate:"seed "+r.qwen_seed}</div>
           <div>${s.keywords.map(k=>`<span class="pill ${c.hits[k]?"y":"n"}">${k} ${c.hits[k]?"✓":"✗"}</span>`).join("")}</div>`;
        html += `<div class="col">${label}<br><audio controls preload="none" src="${c.audio}"></audio>${result}</div>`;
      });
      const mk = (val,txt)=>`<button class="${v===val?"on":""}" onclick="vote('${s.id}',${r.run},'${val}')">${txt}</button>`;
      const l = order[0], rr = order[1];
      html += `</div><div class="vote" style="margin-left:52px">邊個更自然清晰? ${mk(l,blind?"左":"A/B 左")} ${mk(rr,blind?"右":"A/B 右")} ${mk("tie","差不多")}</div>`;
    }
    html += `</div>`;
  }
  $("#sections").innerHTML = html;
  const keys = Object.keys(store);
  if(keys.length){
    const c = {sinji:0,qwen:0,tie:0}; keys.forEach(k=>c[store[k]]++);
    $("#myscore").innerHTML = `已評 ${keys.length} 段:<b style="color:var(--a)">Sinji ${c.sinji}</b> · <b style="color:var(--b)">Qwen3-TTS HK ${c.qwen}</b> · 差不多 ${c.tie}`;
  } else $("#myscore").textContent = "尚未評分。";
}

$("#blind").onchange = render;
$("#reset").onclick = ()=>{ if(confirm("清除所有評分?")){ for(const k in store) delete store[k]; save(); render(); } };
$("#export").onclick = ()=>{
  const blob = new Blob([JSON.stringify(store,null,1)],{type:"application/json"});
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "tts_votes.json"; a.click();
};
summary(); render();
</script></main></body></html>
"""
(OUT / "index.html").write_text(TEMPLATE.replace("__DATA__", json.dumps(data, ensure_ascii=False)))
print("wrote", OUT / "index.html")
