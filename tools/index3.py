import json, html, re, sys, docx
esc=lambda s: html.escape(s, quote=True)
d=docx.Document(sys.argv[1]); ps=[p.text.strip() for p in d.paragraphs if p.text.strip()][:30]
parts=[];cur=None
for t in ps[7:]:
    if t=='서론': parts.append(('서론','',[])); continue
    m=re.match(r'(\d부)\s+(.+?)\s+—\s+(.+)',t)
    if m: parts.append((m.group(1)+' · '+m.group(2),m.group(3),[])); continue
    m=re.match(r'(\d+)과\s+(.+?)\t',t)
    if m: parts[-1][2].append(int(m.group(1)))
    if t.startswith('미래 예언 ·'): break
ms={n:json.load(open(f's3/l{n}.json'))['meta'] for n in range(1,13)}
r=open('render3.py').read(); exec(r[r.index('BASE='):r.index('\ndata=')])
rr=open('render.py').read(); css=rr[rr.index('<style>')+7:rr.index('</style>')].replace('{{','{').replace('}}','}')
svg=rr[rr.index('<svg'):rr.index('</svg>')+6]
r2=open('render2.py').read(); c2=r2[r2.index("css+='''")+8:r2.index("'''\nnav=")]
c3=r[r.index("css+=c2+'''")+11:r.index("'''\nnav=")]
items=''
for pt,sub,ns in parts:
    items+=f'<h2>{esc(pt.split(" · ")[-1] if "·" in pt else pt)} <span>{esc(pt.split(" · ")[0]) if "·" in pt else ""}{" · " if "·" in pt else ""}{ns[0]}{"–"+str(ns[-1]) if len(ns)>1 else ""}과</span></h2>'
    if sub: items+=f'<p class="psub">{esc(sub)}</p>'
    items+='<ol class="ls">'+''.join(f'<li><a href="lesson{n:02d}.html" data-n="{n}"><span class="ln">{n}</span><span class="lt"><b>{esc(ms[n]["title"])}</b><small>{esc(ms[n]["sub"])}</small></span></a></li>' for n in ns)+'</ol>'
page=f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>미래 예언과 세 천사의 기별</title>
<meta name="claude:search" content="다니엘과 요한계시록으로 읽는 12과 심화 성경공부 온라인 교재의 목차입니다. 서론과 세 부분으로 나뉜 과 목록에서 한 과를 눌러 휴대폰으로 공부하고, 읽은 과에는 표시가 붙습니다. 짙은 남색 표지의 예언 연구 교재입니다.">
<meta property="og:image" content="{BASE}/og.jpg"><meta property="og:url" content="{BASE}/index.html"><meta property="og:type" content="website">
<meta property="og:title" content="미래 예언과 세 천사의 기별 · 12과">
<meta property="og:description" content="{esc(ps[3])}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&family=Noto+Sans+KR:wght@400;500;700;800&display=swap" rel="stylesheet">
<style>{css}{c2}{c3}
.ls{{list-style:none;padding:0;margin:0 0 8px}}
.ls a{{display:flex;gap:14px;align-items:flex-start;padding:14px 4px;border-bottom:1px solid var(--line);color:var(--ink);text-decoration:none;min-height:44px}}
.ln{{flex:none;width:36px;height:36px;border-radius:50%;background:var(--deep);color:#fff;font:800 15px/36px "Noto Sans KR";text-align:center}}
.ls a.seen .ln{{background:var(--acc)}}
.lt b{{display:block;font:700 19px/1.4 "Gowun Batang",serif}}
.lt small{{display:block;color:var(--soft);font-size:14px;line-height:1.55;margin-top:2px}}
.ls a.seen .lt b::after{{content:" · 읽음";font:500 13px "Noto Sans KR";color:var(--acc)}}
.psub{{color:var(--soft);margin:-4px 0 4px}}
</style></head><body>
<header class="band"><div class="wrap">
<p class="kick">{esc(ps[0])}</p>
<h1>미래 예언과<br>세 천사의 기별</h1>
<p class="lead">{esc(ps[3])}</p>
{svg}
<div class="key"><p>{esc(ps[4])}</p><cite>{esc(ps[5])}</cite></div>
</div></header>
<main class="band"><div class="wrap">
<p class="saved">로그인 없이 볼 수 있습니다. 각 과에서 답을 적는 칸에 쓴 내용은 이 휴대폰에만 저장됩니다.</p>
{items}
</div></main>
<footer class="band"><div class="wrap">미래 예언과 세 천사의 기별 · 성경은 개역개정판</div></footer>
<script>{{
let v=[];try{{v=JSON.parse(localStorage.getItem('s3-visited')||'[]')}}catch(e){{}}
for(const a of document.querySelectorAll('.ls a'))if(v.includes(+a.dataset.n))a.classList.add('seen');
}}</script>
</body></html>'''
open(sys.argv[2],'w').write(page); print([(a,b,c) for a,b,c in parts])
