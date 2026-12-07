# -*- coding: utf-8 -*-
"""新大屏B 的 HTML 渲染（自包含，无外部依赖）。"""

import json

TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>优爆品·首次年客户 &amp; 十大行业客户数据大屏</title>
<style>
:root{
  --bg:#0a1220; --bg2:#0e1a2c; --panel:#111e33; --panel2:#16263d;
  --line:#22344f; --line2:#2c4463;
  --ink:#e8eef8; --ink2:#a9bcd6; --ink3:#6f86a4;
  --gold:#d9b06a; --cyan:#5ad2e6; --green:#3ecf8e; --red:#f2647a; --violet:#9a8cf0;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  margin:0; background:
    radial-gradient(1200px 600px at 12% -10%, #16304e 0%, transparent 60%),
    radial-gradient(900px 500px at 100% 0%, #1b2547 0%, transparent 55%),
    var(--bg);
  color:var(--ink);
  font-family:"HarmonyOS Sans SC","PingFang SC","Microsoft YaHei",sans-serif;
  font-size:14px; line-height:1.55;
  -webkit-font-smoothing:antialiased;
  padding-bottom:60px;
}
.wrap{max-width:1280px;margin:0 auto;padding:0 20px}
header{padding:34px 0 18px}
.eyebrow{letter-spacing:.32em;font-size:11px;color:var(--gold);text-transform:uppercase}
h1{
  font-family:"Source Han Serif SC","Songti SC",serif;
  font-size:34px;font-weight:600;margin:8px 0 6px;letter-spacing:.02em;
}
h1 span{color:var(--gold)}
.sub{color:var(--ink2);font-size:13px}
.meta{display:flex;flex-wrap:wrap;gap:8px 18px;margin-top:14px;font-size:12px;color:var(--ink3)}
.meta b{color:var(--ink2);font-weight:500}
nav{position:sticky;top:0;z-index:20;background:rgba(10,18,32,.92);backdrop-filter:blur(10px);
  border-bottom:1px solid var(--line);margin:18px 0 6px}
nav .wrap{display:flex;gap:6px;overflow-x:auto;padding:0 20px}
nav a{color:var(--ink2);text-decoration:none;font-size:13px;padding:12px 14px;white-space:nowrap;
  border-bottom:2px solid transparent;transition:.18s}
nav a:hover{color:var(--ink);border-bottom-color:var(--line2)}
nav a.on{color:var(--gold);border-bottom-color:var(--gold)}
section{margin:34px 0 0;scroll-margin-top:56px}
.sechead{display:flex;align-items:flex-end;gap:14px;flex-wrap:wrap;margin-bottom:12px}
.secno{font-family:"Source Han Serif SC","Songti SC",serif;font-size:30px;color:var(--gold);line-height:1}
.sectitle{font-size:19px;font-weight:600;letter-spacing:.02em}
.secsub{font-size:12px;color:var(--ink3);margin-left:auto}
.card{background:linear-gradient(180deg,var(--panel) 0%,var(--bg2) 100%);border:1px solid var(--line);
  border-radius:12px;overflow:hidden;box-shadow:0 10px 30px -18px #000}
/* 2026-11-26 顶部「公司级 · 优品3.0总览」数据块 */
.cobar{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin:0 0 26px}
.cotile{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.cotile .k{color:var(--ink3);font-size:12px;letter-spacing:.04em}
.cotile .v{font-size:26px;font-weight:600;margin-top:6px;font-variant-numeric:tabular-nums}
.cotile .v small{font-size:13px;color:var(--ink3);font-weight:400;margin-left:4px}
.cotile .s{color:var(--ink3);font-size:12px;margin-top:4px}
.cotile.hl{border-color:#2c6a4f;background:linear-gradient(180deg,#12291f,#0e1c18)}
.cotile.hl .v{color:#3ddc97}
.cotile.hl .v.neg{color:#ff6b6b}
.cosetitle{display:flex;align-items:baseline;gap:10px;margin:0 0 12px}
.cosetitle b{font-size:15px;letter-spacing:.04em}
.cosetitle span{color:var(--ink3);font-size:12px}
@media(max-width:900px){.cobar{grid-template-columns:repeat(2,1fr)}}
.scroll{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;min-width:720px}
th,td{padding:10px 12px;text-align:right;white-space:nowrap;font-size:13.5px}
th{position:sticky;top:0;background:#16273f;color:var(--ink2);font-weight:500;font-size:12px;
  letter-spacing:.06em;border-bottom:1px solid var(--line2);z-index:2}
th:first-child,td:first-child{text-align:left;position:sticky;left:0;background:var(--panel);z-index:3}
th:first-child{background:#16273f;z-index:4}
th.l,td.l{text-align:left}
tbody tr{border-bottom:1px solid #1a2a42}
tbody tr:nth-child(even) td{background:#101c2e}
tbody tr:nth-child(even) td:first-child{background:#101c2e}
tbody tr:hover td{background:#182a44}
tbody tr:hover td:first-child{background:#182a44}
.team{color:var(--ink3);font-size:12px}
.name{font-weight:500}
.dim{color:#43597a}
.num{letter-spacing:.01em}
.pct{display:inline-flex;align-items:center;gap:8px;justify-content:flex-end}
.bar{width:56px;height:5px;border-radius:3px;background:#1e2f47;overflow:hidden}
.bar i{display:block;height:100%;border-radius:3px}
.up{color:var(--green)} .down{color:var(--red)} .flat{color:var(--ink3)}
.roll{background:#0f1b2d}
.roll td{background:#0f1b2d !important;font-weight:600;border-top:1px solid var(--line2)}
.roll td:first-child{background:#0f1b2d !important}
.cap{font-size:12px;color:var(--ink3);padding:10px 14px;border-top:1px solid var(--line);background:#0d1728}
.split{height:8px}
footer{margin-top:40px;padding-top:18px;border-top:1px solid var(--line);color:var(--ink3);font-size:12px;
  display:flex;flex-wrap:wrap;gap:6px 22px}
.warn{color:var(--gold)}
@media (max-width:640px){
  h1{font-size:24px}
  .wrap{padding:0 12px}
  nav .wrap{padding:6px 12px;flex-wrap:wrap;overflow:visible;row-gap:2px}
  nav a{padding:7px 9px;font-size:12px}
  th,td{padding:9px 10px;font-size:12.5px}
  .bar{width:38px}
  .secsub{width:100%;margin-left:0}
}
/* 客户名单页筛选条 */
.filterbar{display:flex;align-items:center;gap:10px;padding:12px 14px;border-bottom:1px solid var(--line);font-size:13px;color:var(--ink2)}
.filterbar label{color:var(--ink3);font-size:12px;letter-spacing:.04em}
.filterbar select{background:var(--panel2);color:var(--ink);border:1px solid var(--line2);border-radius:8px;padding:6px 10px;font-size:13px;min-width:160px}
.filterbar select:focus{outline:none;border-color:var(--gold)}
.filterbar .fcount{color:var(--ink3);font-size:12px;margin-left:auto}
.pagebox{padding-top:8px}
.sumwrap{padding:14px 14px 2px}
.sumwrap .cobar{margin:0}
/* 上门记录（2026-12-07 用户要求：每行一个按钮，填写后邮件推送） */
.tc{text-align:center}
.vbtn{background:#16273f;color:#c7d3e4;border:1px solid #2a3d5c;border-radius:7px;padding:4px 10px;
  font-size:12px;cursor:pointer;white-space:nowrap;font-family:inherit}
.vbtn:hover{border-color:var(--gold);color:#fff}
.vbtn.done{border-color:#2c6a4f;color:#3ddc97;background:#12291f}
#vmask{position:fixed;inset:0;background:rgba(4,9,18,.74);display:none;align-items:center;
  justify-content:center;z-index:99;padding:16px}
#vmask.on{display:flex}
.vbox{width:min(540px,100%);max-height:90vh;overflow:auto;background:linear-gradient(160deg,#101a30,#0c1526);
  border:1px solid #22334f;border-radius:14px;padding:18px 18px 14px;box-shadow:0 24px 70px rgba(0,0,0,.55)}
.vbox h3{margin:0 0 2px;font-size:16px;letter-spacing:.02em}
.vbox .vsub{color:var(--ink3);font-size:12px;margin-bottom:12px}
.vrow{display:flex;justify-content:space-between;gap:14px;font-size:13px;padding:6px 0;
  border-bottom:1px dashed #1c2a42}
.vrow span{color:var(--ink3)}
.vrow b{font-weight:600;text-align:right}
.vbox textarea{width:100%;box-sizing:border-box;min-height:104px;margin-top:12px;background:#0b1422;
  color:var(--ink);border:1px solid #22334f;border-radius:10px;padding:10px 12px;font-size:13px;
  font-family:inherit;line-height:1.6;resize:vertical}
.vbox textarea:focus{outline:none;border-color:var(--gold)}
.vfoot{display:flex;justify-content:flex-end;gap:10px;margin-top:12px}
.btn2{background:#1a2b45;color:#c7d3e4;border:1px solid #2a3d5c;border-radius:8px;padding:8px 14px;
  font-size:13px;cursor:pointer;font-family:inherit}
.btn2.pri{background:var(--gold);color:#0b1422;border-color:var(--gold);font-weight:600}
.btn2:disabled{opacity:.55;cursor:default}
.vmsg{margin-top:10px;font-size:12px;color:var(--ink3);min-height:16px;line-height:1.5}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="eyebrow">PARTNER DATA BOARD</div>
    <h1>优爆品 · 首次年客户 &amp; 十大行业客户<span> 数据大屏</span></h1>
    <div class="sub">四个板块 = 优爆品/市场热卖品 × 拍档销售/拍档客服，名单与口径按业务表</div>
    <div class="meta" id="meta"></div>
  </header>
</div>
<nav><div class="wrap" id="nav"></div></nav>
<div class="wrap" id="app"></div>
<div class="wrap pagebox" id="page-firstyear" hidden></div>
<div class="wrap pagebox" id="page-top10" hidden></div>
<div class="wrap"><footer id="foot"></footer></div>

<div id="vmask" role="dialog" aria-modal="true" aria-labelledby="v-title">
  <div class="vbox">
    <h3 id="v-title">上门情况</h3>
    <div class="vsub">提交后会以邮件推送给负责人；本机同时留一条已填记录</div>
    <div id="v-fields"></div>
    <textarea id="v-note" placeholder="例：11-27 已上门，对接人张总；已确认下周上架 5 款新品，需要协助改主图"></textarea>
    <div class="vfoot">
      <button class="btn2" id="v-copy" type="button" hidden>复制内容</button>
      <button class="btn2" id="v-cancel" type="button">取消</button>
      <button class="btn2 pri" id="v-ok" type="button">提交</button>
    </div>
    <div class="vmsg" id="v-msg"></div>
  </div>
</div>

<script id="board" type="application/json">__DATA__</script>
<script>
const B = JSON.parse(document.getElementById('board').textContent);

const fmtInt = v => (v===null||v===undefined) ? '<span class="dim">--</span>'
  : Math.round(v).toLocaleString('en-US');
const fmtPct = v => (v===null||v===undefined) ? '<span class="dim">--</span>' : v.toFixed(1)+'%';
const fmtDelta = v => (v===null||v===undefined) ? '<span class="dim">--</span>'
  : (v>0? '<span class="up">+'+Math.round(v)+'</span>'
    : v<0? '<span class="down">'+Math.round(v)+'</span>'
    : '<span class="flat">0</span>');
function bar(p){
  if(p===null||p===undefined) return '';
  const w=Math.max(0,Math.min(100,p));
  const c = p>=100? 'var(--green)' : p>=70? 'var(--cyan)' : p>=40? 'var(--gold)' : 'var(--red)';
  return `<span class="bar"><i style="width:${w}%;background:${c}"></i></span>`;
}
const dshort = d => d ? d.slice(5) : '--';

/* 顶部元信息 */
document.getElementById('meta').innerHTML = [
  `<span>更新时间 <b>${B.meta.updated_at}</b></span>`,
  `<span>优爆品数据日 <b>${B.meta.you_ds||'--'}</b></span>`,
  `<span>热卖品数据日 <b>${B.meta.hot_sales_ds||'--'} / ${B.meta.hot_kefu_ds||'--'}</b></span>`,
  `<span>${B.meta.week_rule}</span>`,
].join('');

/* 导航 */
const NAVS=[['board','优爆品 · 市场热卖'],['firstyear','首次年客户'],['top10','十大行业客户']];
document.getElementById('nav').innerHTML = NAVS.map(([k,t],i)=>
  `<a href="#" data-page="${k}" class="${i===0?'on':''}">${t}</a>`).join('');
function showPage(k){
  NAVS.forEach(([id])=>{
    const el = document.getElementById(id==='board' ? 'app' : ('page-'+id));
    if(el) el.hidden = (id!==k);
  });
  [...document.querySelectorAll('#nav a')].forEach(a=>a.classList.toggle('on', a.dataset.page===k));
  window.scrollTo({top:0,behavior:'smooth'});
}
document.getElementById('nav').addEventListener('click', e=>{
  const a = e.target.closest('a[data-page]'); if(!a) return;
  e.preventDefault(); showPage(a.dataset.page);
});
showPage('board');

function colHead(kind){
  if(kind==='you-sales') return ['团队','拍档销售','优爆品目标','优爆品数','优爆品季度完成率','优爆品推P数','优爆品周增长','优爆品推P周增长'];
  if(kind==='you-kefu') return ['拍档客服','季度目标','优爆品数','季度完成率','优爆品推P数','优爆品周增长','优爆品推P周增长'];
   // 2026-11-26 修：热卖两块的表头顺序原来与取值顺序（target/count/pct/p4p/week/p4p_week）
   //   不一致 → 推P 被挤到「市场热卖品周增长」列，真正的周增长被挤到「推P」列且恒为 --。
   //   统一成与优爆品两块一致：推P → 周增长 → 推P 周增长。
   if(kind==='hot-sales') return ['拍档销售','季度目标','热卖品数','季度目标完成率','市场热卖推P','市场热卖品周增长','推P 周增长'];
   return ['拍档客服','季度目标','热卖品数','季度目标完成率','热卖推P','市场热卖品周增长','推P 周增长'];
}

function rowCells(s, r, withTeam){
  const c0 = withTeam ? `<td class="l team">${r.team||''}</td>` : '';
  const nm = `<td class="l"><span class="name">${r.name}</span>${r.missing?' <span class="dim">未取到</span>':''}</td>`;
  return `<tr>${c0}${nm}
    <td class="num">${fmtInt(r.target)}</td>
    <td class="num">${fmtInt(r.count)}</td>
    <td class="num"><span class="pct">${fmtPct(r.pct)}${bar(r.pct)}</span></td>
    <td class="num">${fmtInt(r.p4p)}</td>
    <td class="num">${fmtDelta(r.week)}</td>
    <td class="num">${fmtDelta(r.p4p_week)}</td>
  </tr>`;
}

 function rollCells(t, withTeam){
   // 带「团队」列的板块，正文行是「团队 + 拍档销售 + 6 个数值」共 8 格；
   // 合计行只写了「团队名 + 6 个数值」，少一格 → 所有数字左移一列（目标跑到「拍档销售」下面）。
   // 这里补一个空的名字格，保证与表头对齐。
   const nm = withTeam ? '<td></td>' : '';
   return `<tr class="roll"><td class="l">${t.team} · 合计</td>${nm}
    <td class="num">${fmtInt(t.target)}</td>
    <td class="num">${fmtInt(t.count)}</td>
    <td class="num"><span class="pct">${fmtPct(t.pct)}${bar(t.pct)}</span></td>
    <td class="num">${fmtInt(t.p4p)}</td>
    <td class="num">${fmtDelta(t.week)}</td>
    <td class="num">${fmtDelta(t.p4p_week)}</td></tr>`;
}

// 2026-11-26 用户要求：整个公司的优爆品数据放在四个板块最上面
function companyBlock(c){
  if(!c) return '';
  const d = c.day_add;
  const dTxt = d==null ? '--' : (d>0?'+':'') + fmtInt(d);
  return `<section id="company">
    <div class="cosetitle"><b>公司级 · 优品3.0 总览</b>
      <span>数据日期 ${c.ds||'--'}（平台 T+2）</span></div>
    <div class="cobar">
      <div class="cotile"><div class="k">当前优爆品数</div><div class="v">${fmtInt(c.current)}<small>个</small></div></div>
      <div class="cotile hl"><div class="k">每日优爆品新增</div>
        <div class="v ${d<0?'neg':''}">${dTxt}<small>个</small></div>
        <div class="s">较 ${dshort(c.day_add_base)||'--'} 的数据日</div></div>
      <div class="cotile"><div class="k">当季度累计目标</div><div class="v">${fmtInt(c.target)}<small>个</small></div></div>
      <div class="cotile"><div class="k">当季度累计目标达成率</div><div class="v">${fmtPct(c.pct)}</div></div>
      <div class="cotile"><div class="k">p4p 推广中优爆品数</div><div class="v">${fmtInt(c.p4p)}<small>个</small></div>
        <div class="s">占优爆品 ${fmtPct(c.p4p_pct)}</div></div>
    </div>
    <div class="cobar" style="grid-template-columns:repeat(4,1fr)">
      <div class="cotile"><div class="k">在线品数</div><div class="v">${fmtInt(c.online)}<small>个</small></div></div>
      <div class="cotile"><div class="k">优爆品占比</div><div class="v">${fmtPct(c.online_pct)}</div>
        <div class="s">优爆品数 ÷ 在线品数</div></div>
      <div class="cotile"><div class="k">当前有优爆品的客户</div><div class="v">${fmtInt(c.customers)}<small>家</small></div></div>
      <div class="cotile"><div class="k">占服务中客户</div><div class="v">${fmtPct(c.customers_pct)}</div>
        <div class="s">服务中客户 ${fmtInt(c.serving)} 家</div></div>
    </div>
  </section>`;
}

const app = document.getElementById('app');
app.innerHTML = companyBlock(B.company) + B.sections.map(s=>{
  const withTeam = s.id==='you-sales';
  const heads = colHead(s.id);
  const win = s.week_window || {};
  const winTxt = win.status==='ok'
    ? `周增长窗口 ${dshort(win.mon)}~${dshort(win.end)}${win.short_by?`（末端退 ${win.short_by} 天）`:''}，基线 ${dshort(win.base)}`
    : `周增长：基线不足，暂显示 --（${win.status||'待累积'}）`;
  return `<section id="${s.id}">
    <div class="sechead">
      <div class="secno">${s.no}</div>
      <div class="sectitle">${s.title}</div>
      <div class="secsub">数据日 ${s.ds||'--'} · ${winTxt}</div>
    </div>
    <div class="card"><div class="scroll"><table>
      <thead><tr>${heads.map((h,i)=>`<th class="${i===0||(withTeam&&i===1)?'l':''}">${h}</th>`).join('')}</tr></thead>
      <tbody>${s.rows.map(r=>rowCells(s,r,withTeam)).join('')}
      ${(s.teams||[]).map(t=>`<tr><td colspan="${heads.length}" style="height:8px;border:0;background:transparent"></td></tr>`).join('')}
      ${(s.teams||[]).map(t=>rollCells(t,(withTeam?1:0))).join('')}
      </tbody></table></div>
      <div class="cap">${s.note}　数据日 ${s.ds||'--'}</div>
    </div>
  </section>`;
}).join('');

/* 客户名单页（首次年 / 十大行业）：名称 + 拍档销售 + 当前优爆品数 + 本周增长 */
function custPage(key, el, cfg){
  const P = (B.customers||{})[key];
  if(!P || !P.rows){ el.innerHTML = ''; return; }
  const sales = [...new Set(P.rows.map(r=>r.sales).filter(Boolean))].sort();
  const dsTxt = P.ds || '--';
  const fbTxt = P.fallback ? ` · 其中 ${P.fallback} 家当天无记录，取上一份快照值（标 *）` : '';
  el.innerHTML = `<section>
    <div class="sechead"><div class="secno">${cfg.no}</div><div class="sectitle">${cfg.title}</div>
      <div class="secsub">客户 ${P.rows.length} 家 · 优爆品数据日 ${dsTxt} · 本周 = 周一起累计${fbTxt}</div></div>
    <div class="card">
      <div id="sum-${key}" class="sumwrap"></div>
      <div class="filterbar"><label>拍档销售</label>
        <select id="f-${key}"><option value="">全部（${P.rows.length}）</option>${sales.map(s=>`<option value="${s}">${s}</option>`).join('')}</select>
        <span class="fcount" id="fc-${key}"></span></div>
      <div class="scroll"><table>
        <thead><tr><th class="l">#</th><th class="l">客户名称</th><th class="l">拍档销售</th>
          <th>当前优爆品数</th><th>本周增长</th><th>上门记录</th></tr></thead>
        <tbody id="tb-${key}"></tbody></table></div>
      <div class="cap">${cfg.note}</div></div></section>`;
  const draw = () => {
    const v = document.getElementById('f-'+key).value;
    const rows = P.rows.filter(r => !v || r.sales === v);
    window['__vrows_'+key] = rows;   // 上报表单按行号取数
    const _lg = vlogGet();
    document.getElementById('tb-'+key).innerHTML = rows.map((r,i)=>{
      const done = _lg[vkey(key, r.name)];
      return `<tr>
      <td class="l">${i+1}</td><td class="l"><span class="name">${r.name}</span></td>
      <td class="l">${r.sales||'--'}</td>
      <td class="num">${r.count==null?'--':fmtInt(r.count)}${r.fb?'<span class="dim" title="当天无记录，取上一份快照值">*</span>':''}</td>
      <td class="num">${r.week==null?'--':fmtDelta(r.week)}</td>
      <td class="tc"><button class="vbtn${done?' done':''}" data-page-key="${key}" data-i="${i}"
        title="${done?'已于 '+done+' 记录':'填写上门情况'}">${done?'已记录':'写上门'}</button></td></tr>`;
    }).join('');
    const c = document.getElementById('fc-'+key);
    if(c) c.textContent = v ? `筛选 ${rows.length} 家` : `共 ${rows.length} 家`;
    const hit = rows.reduce((a,r)=> a + (r.count==null?0:r.count), 0);
    const wk  = rows.reduce((a,r)=> a + (r.week==null?0:r.week), 0);
    const noHit = rows.filter(r=>r.count==null).length;
    const noWk  = rows.filter(r=>r.week==null).length;
    const scope = v ? `筛选：${v}` : '全部名单';
    const box = document.getElementById('sum-'+key);
    if(box) box.innerHTML = `<div class="cobar" style="grid-template-columns:repeat(3,1fr)">
      <div class="cotile"><div class="k">客户总数</div><div class="v">${fmtInt(rows.length)}<small>家</small></div>
        <div class="s">${scope}</div></div>
      <div class="cotile"><div class="k">优爆品合计</div><div class="v">${fmtInt(hit)}<small>个</small></div>
        <div class="s">${noHit?`其中 ${noHit} 家未匹配到平台数据`:`${rows.length} 家全部匹配`}</div></div>
      <div class="cotile hl"><div class="k">本周净增合计</div>
        <div class="v ${wk<0?'neg':''}">${wk>0?'+':''}${fmtInt(wk)}<small>个</small></div>
        <div class="s">${P.ds||'--'} vs 周一 ${P.base_ds||'--'}${noWk?` · ${noWk} 家缺基线`:''}</div></div>
    </div>`;
  };
  document.getElementById('f-'+key).addEventListener('change', draw);
  draw();
}

/* ───── 上门情况：填写后邮件推送（2026-12-07） ─────
   销售端只有一个浏览器页面，不能依赖邮件客户端，所以走「浏览器直接 POST 发信服务」：
   ① 配了 RPT.emailjs（service/template/public）→ 调 EmailJS，服务端代发邮件；
   ② 配了 RPT.endpoint → 打这个自定义接口；
   ③ 都没配或发送失败 → 生成整段文字 + 复制按钮，让填写人发微信/钉钉给负责人。
   成功与否都在本机记一条已填标记（按钮变「已记录」）。 */
const RPT = B.report || {};
const VLOG_KEY = 'py_visit_log_v1';
function vlogGet(){ try{ return JSON.parse(localStorage.getItem(VLOG_KEY)||'{}'); }catch(e){ return {}; } }
function vlogSet(k, v){ try{ const o = vlogGet(); o[k] = v; localStorage.setItem(VLOG_KEY, JSON.stringify(o)); }catch(e){} }
function vkey(page, name){ return page + '|' + name; }
function todayStr(){ const d = new Date(), p = n => String(n).padStart(2,'0');
  return `${d.getFullYear()}-${p(d.getMonth()+1)}-${p(d.getDate())}`; }
function vnum(v, isDelta){
  if(v===null || v===undefined) return '--';
  if(!isDelta) return String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  return (v>0?'+':'') + Math.round(v);
}
let vcur = null;
function openVisit(p, btn){
  vcur = Object.assign({}, p, {btn:btn});
  document.getElementById('v-fields').innerHTML = [
    ['客户名称', p.name], ['拍档销售', p.sales||'--'],
    ['当前优爆品', vnum(p.count, false)], ['本周增长', vnum(p.week, true)],
    ['提交日期', todayStr()], ['所属名单', p.list],
  ].map(([k,v])=>`<div class="vrow"><span>${k}</span><b>${v}</b></div>`).join('');
  document.getElementById('v-note').value = '';
  document.getElementById('v-msg').textContent = '';
  const cp = document.getElementById('v-copy');
  cp.hidden = true; cp.dataset.text = ''; cp.textContent = '复制内容';
  const ok = document.getElementById('v-ok');
  ok.disabled = false; ok.textContent = '提交';
  document.getElementById('vmask').classList.add('on');
  setTimeout(()=>document.getElementById('v-note').focus(), 30);
}
function closeVisit(){ document.getElementById('vmask').classList.remove('on'); }
function vtext(p, note, day){
  return ['客户名称：'+p.name, '拍档销售：'+(p.sales||'--'), '当前优爆品：'+vnum(p.count,false),
    '本周增长：'+vnum(p.week,true), '提交日期：'+day, '所属名单：'+p.list, '', '上门情况：', note].join('\n');
}
function vcopyFallback(t, done){
  const ta = document.createElement('textarea');
  ta.value = t; ta.style.position = 'fixed'; ta.style.opacity = '0';
  document.body.appendChild(ta); ta.select();
  try{ document.execCommand('copy'); done(); }catch(e){}
  document.body.removeChild(ta);
}
function vcopy(){
  const cp = document.getElementById('v-copy');
  const t = cp.dataset.text || '';
  if(!t) return;
  const done = () => { cp.textContent = '已复制'; setTimeout(()=>{ cp.textContent = '复制内容'; }, 1600); };
  if(navigator.clipboard && navigator.clipboard.writeText){
    navigator.clipboard.writeText(t).then(done).catch(()=>vcopyFallback(t, done));
  } else { vcopyFallback(t, done); }
}
function vfallback(p, note, day, why){
  const cp = document.getElementById('v-copy');
  cp.hidden = false; cp.dataset.text = vtext(p, note, day);
  document.getElementById('v-msg').textContent =
    why + ' 已生成整段文字，点「复制内容」后发微信/钉钉给负责人。';
}
async function vpostEmailJS(tp){
  const E = RPT.emailjs || {};
  const r = await fetch('https://api.emailjs.com/api/v1.0/email/send', {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
      service_id: E.service, template_id: E.template,
      user_id: E.public, template_params: tp,
    }),
  });
  if(r.ok) return true;
  let t = ''; try{ t = await r.text(); }catch(e){}
  throw new Error('发信服务返回 ' + r.status + (t ? '：' + t.slice(0, 90) : ''));
}
function vdone(p, day){
  vlogSet(vkey(p.page, p.name), day);
  if(p.btn){ p.btn.classList.add('done'); p.btn.textContent = '已记录'; }
  setTimeout(closeVisit, 1400);
}
async function submitVisit(){
  if(!vcur) return;
  const note = document.getElementById('v-note').value.trim();
  const msg = document.getElementById('v-msg'), ok = document.getElementById('v-ok');
  const cp = document.getElementById('v-copy');
  if(!note){ msg.textContent = '请先填写上门情况再提交'; return; }
  const day = todayStr();
  const E = RPT.emailjs || {};
  const tp = {
    client: vcur.name, sales: vcur.sales || '--', youpin: vnum(vcur.count, false),
    week: vnum(vcur.week, true), date: day, list: vcur.list, note: note,
    subject: `[上门情况] ${vcur.name} · ${vcur.sales||'--'} · ${day}`,
    to_email: RPT.to || '',
  };
  ok.disabled = true; msg.textContent = '提交中…';
  cp.hidden = true; cp.dataset.text = '';
  try{
    if(E.service && E.template && E.public){
      await vpostEmailJS(tp);
    }else if(RPT.endpoint){
      const r = await fetch(RPT.endpoint, {method:'POST',
        headers:{'Content-Type':'application/json','Accept':'application/json'},
        body: JSON.stringify(tp)});
      if(!r.ok) throw new Error('接口返回 ' + r.status);
    }else{
      throw new Error('尚未配置发信通道');
    }
    msg.textContent = '已提交，邮件已发送给 ' + (RPT.to || '负责人');
    ok.textContent = '已提交';
    vdone(vcur, day);
  }catch(err){
    ok.disabled = false; ok.textContent = '重试';
    vfallback(vcur, note, day, (err && err.message ? err.message : '发送失败') + '；');
  }
}
document.getElementById('v-cancel').addEventListener('click', closeVisit);
document.getElementById('v-ok').addEventListener('click', submitVisit);
document.getElementById('v-copy').addEventListener('click', vcopy);
document.getElementById('vmask').addEventListener('click', e => { if(e.target.id==='vmask') closeVisit(); });
document.addEventListener('keydown', e => { if(e.key==='Escape') closeVisit(); });
document.addEventListener('click', e => {
  const b = e.target.closest('.vbtn'); if(!b) return;
  const rows = window['__vrows_'+b.dataset.pageKey] || [];
  const r = rows[+b.dataset.i]; if(!r) return;
  openVisit({name:r.name, sales:r.sales, count:r.count, week:r.week,
    page:b.dataset.pageKey, list:(b.dataset.pageKey==='firstyear' ? '首次年客户' : '十大行业客户')}, b);
});
custPage('firstyear', document.getElementById('page-firstyear'),
  {no:'①', title:'首次年客户 · 优爆品进度', note:'名单固定为 12 月重点上门名单；优爆品数取平台「客户明细」当前优爆品数；本周增长 = 当前 − 周一基线。'});
custPage('top10', document.getElementById('page-top10'),
  {no:'②', title:'十大行业潜力赛道客户 · 优爆品进度', note:'名单固定为 12 月重点上门名单；优爆品数取平台「客户明细」当前优爆品数；本周增长 = 当前 − 周一基线。'});

const w = B.meta.warnings || [];
document.getElementById('foot').innerHTML = [
  `<span>来源：${B.meta.sources.join(' · ')}</span>`,
  `<span>${B.meta.week_rule}</span>`,
  w.length? `<span class="warn">告警 ${w.length} 条：${w.slice(0,4).join('；')}${w.length>4?'…':''}</span>`:'',
  `<span>每日自动更新</span>`,
].join('');

/* 导航高亮 */
const links=[...document.querySelectorAll('nav a')];
const io=new IntersectionObserver(es=>{
  es.forEach(e=>{ if(e.isIntersecting){ links.forEach(a=>a.classList.toggle('on', a.getAttribute('href')==='#'+e.target.id)); }});
},{rootMargin:'-40% 0px -55% 0px'});
document.querySelectorAll('section').forEach(s=>io.observe(s));
</script>
</body>
</html>
"""


def render(board):
    data = json.dumps(board, ensure_ascii=False, separators=(",", ":"))
    data = data.replace("</", "<\\/")
    return TEMPLATE.replace("__DATA__", data)