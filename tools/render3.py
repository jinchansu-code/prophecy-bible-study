import sys, json, html
esc=lambda s: html.escape(s, quote=True)
BASE='https://jinchansu-code.github.io/prophecy-bible-study'
data=json.load(open(sys.argv[1])); n=int(sys.argv[2]); m=data['meta']
titles=json.load(open('s3/titles.json')); N=len(titles)
r=open('render.py').read()
css=r[r.index('<style>')+7:r.index('</style>')].replace('{{','{').replace('}}','}')
svg=r[r.index('<svg'):r.index('</svg>')+6]
r2=open('render2.py').read(); c2=r2[r2.index("css+='''")+8:r2.index("'''\nnav=")]
css+=c2+'''
:root{--deep:#1f3a5f;--tint:light-dark(#e9eff6,#16202d);--line:light-dark(#d5dfeb,#2a3747);--acc:#c4553b;--accs:light-dark(#f6eedf,#2b2219);--bg:light-dark(#ffffff,#0f151d)}
h3{color:var(--deep)}:root[data-theme=dark] h3{color:#a9c4e6}@media(prefers-color-scheme:dark){:root:not([data-theme=light]) h3{color:#a9c4e6}}
:root[data-theme=dark] .plan span{color:#a9c4e6}@media(prefers-color-scheme:dark){:root:not([data-theme=light]) .plan span{color:#a9c4e6}}
.plan{flex-wrap:wrap}.plan li{flex:1 1 90px!important}
.goals{background:var(--tint);border-radius:14px;padding:14px 18px;margin:14px 0}
.goals ul{margin:6px 0 0;padding-left:1.2em}.goals li{margin-bottom:4px}
.leadp{font-size:17px}
.obs{background:var(--accs);border-radius:14px;padding:14px 18px;margin:16px 0}
.obs .sub{font-weight:700;margin:2px 0 6px}.obs ol{margin:0 0 6px;padding-left:1.3em}.obs li{margin-bottom:6px}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.note.hist{background:var(--tint)}.note p{font-size:15.5px}
.qa{border-top:1px solid var(--line);padding:14px 0}
.qa p{position:relative;padding-left:34px;margin:0 0 8px}.qa b:first-child{position:absolute;left:0;top:0;width:24px;height:24px;border-radius:6px;text-align:center;font:800 14px/24px "Noto Sans KR";color:#fff;background:var(--deep)}
.qa .q{font-weight:700}.qa .a b:first-child{background:var(--acc)}
.bul{padding-left:1.2em}
.tl{margin:14px 0 22px}.tl figcaption{font-size:15px;margin-bottom:8px;color:var(--soft)}.tl figcaption b{color:var(--acc)}
.tl ol{list-style:none;padding:0;margin:0;display:flex;gap:3px}
.tl li{min-width:70px;display:grid}
.seg{color:#fff;border-radius:8px;padding:8px 10px;display:grid;font-size:13.5px;line-height:1.4}.seg b{font-size:15px}
.dt{display:flex;justify-content:space-between;font-size:13px;font-weight:700;color:var(--soft);padding:0 2px 4px;border-left:2px solid var(--line)}
@media(max-width:520px){.tl ol{flex-direction:column;gap:6px}.tl li{flex:none!important}.dt{border-left:0;justify-content:flex-start;gap:6px}.dt span+span::before{content:'– '}}
'''
nav=''.join(f'<a href="#{i}">{esc(t)}</a>' for i,t in m['sections'])
plan=''.join(f'<li><b>{esc(a)}</b><span>{esc(b)}</span></li>' for a,b in m.get('steps',[]))
goals=''.join(f'<li>{esc(g)}</li>' for g in m.get('goals',[]))
pv=f'<a href="lesson{n-1:02d}.html"><small>← 이전</small>{n-1}과 {esc(titles[n-2])}</a>' if n>1 else ''
nx=f'<a class="r" href="lesson{n+1:02d}.html"><small>다음 →</small>{n+1}과 {esc(titles[n])}</a>' if n<N else '<a class="r" href="index.html"><small>마침</small>전체 목차로</a>'
page=f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>미래 예언과 세 천사의 기별 {n}과</title>
<meta name="claude:search" content="휴대폰으로 함께 읽는 예언 연구 심화 성경공부 한 과입니다. 지난 공부와 잇기, 여는 이야기, 번호 문단으로 읽는 말씀 탐구와 본문 관찰, 연대표, 자주 받는 질문, 내 말로 설명하기, 적용과 기도로 이어집니다. 짙은 남색 표지의 온라인 교재입니다.">
<meta property="og:image" content="{BASE}/og.jpg"><meta property="og:url" content="{BASE}/lesson{n:02d}.html"><meta property="og:type" content="website">
<meta property="og:title" content="{n}과 {esc(m['title'])}">
<meta property="og:description" content="{esc(m['sub'])}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&family=Noto+Sans+KR:wght@400;500;700;800&display=swap" rel="stylesheet">
<style>{css}</style></head><body>
<header class="band"><div class="wrap">
<a class="home" href="index.html">← 전체 목차</a>
<p class="kick">{esc(m['kicker'])}</p>
<span class="no">{n}과</span>
<h1>{esc(m['title'])}</h1>
<p class="lead">{esc(m['sub'])}</p>
<div class="key">{m.get('verse','')}</div>
</div></header>
<nav aria-label="순서"><div class="wrap">{nav}</div></nav>
<main class="band"><div class="wrap">
<p class="leadp">{m.get('lead','')}</p>{m.get('lead_fn','')}
<ol class="plan">{plan}</ol>
<div class="goals"><b class="lab">이 과를 마치면</b><ul>{goals}</ul></div>
<p class="note2 saved">{esc(m.get('fnnote',''))} 숫자 표시를 누르면 각주가 펼쳐집니다. 답을 적는 칸에 쓴 내용은 이 휴대폰에만 저장됩니다.</p>
{data['body']}
<div class="tools"><button type="button" id="clr">이 과에 적은 내용 지우기</button></div>
</div></main>
<div class="band"><div class="wrap pn">{pv}{nx}</div></div>
<footer class="band"><div class="wrap">미래 예언과 세 천사의 기별 · 심화 과정 12과 · 성경은 개역개정판</div></footer>
<script>{{
for(const c of document.querySelectorAll('.stack td')){{let i=0,p=c;while(p=p.previousElementSibling)i++;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}
const K='s3-l{n}-';
try{{const v=JSON.parse(localStorage.getItem('s3-visited')||'[]');if(!v.includes({n}))v.push({n});localStorage.setItem('s3-visited',JSON.stringify(v))}}catch(e){{}}
const fs=[...document.querySelectorAll('textarea')];
for(const t of fs){{try{{t.value=localStorage.getItem(K+t.id)||''}}catch(e){{}}
t.addEventListener('input',()=>{{try{{localStorage.setItem(K+t.id,t.value)}}catch(e){{}}}})}}
for(const b of document.querySelectorAll('.fn')){{b.addEventListener('click',()=>{{const f=document.getElementById('fn'+b.dataset.fn);if(!f)return;f.hidden=!f.hidden;b.setAttribute('aria-expanded',String(!f.hidden))}})}}
const clr=document.getElementById('clr');let armed=false;
clr.addEventListener('click',()=>{{if(!armed){{armed=true;clr.textContent='한 번 더 누르면 지워집니다';setTimeout(()=>{{armed=false;clr.textContent='이 과에 적은 내용 지우기'}},4000);return}}
for(const t of fs){{t.value='';try{{localStorage.removeItem(K+t.id)}}catch(e){{}}}}armed=false;clr.textContent='지웠습니다'}});
const links=[...document.querySelectorAll('nav a')];
const io=new IntersectionObserver(es=>{{for(const e of es)if(e.isIntersecting)for(const a of links)a.classList.toggle('on',a.getAttribute('href')==='#'+e.target.id)}},{{rootMargin:'-40% 0px -55% 0px'}});
for(const s of document.querySelectorAll('section[id]'))io.observe(s);
}}</script>
</body></html>'''
open(sys.argv[3],'w').write(page)
