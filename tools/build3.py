# 미래 예언과 세 천사 기별(심화) 교재: docx -> json
import sys, re, html, json, docx
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.table import Table, _Cell
from lxml import etree
esc=lambda s: html.escape(s, quote=True)
def fill(tc):
    s=tc.find('./'+qn('w:tcPr')+'/'+qn('w:shd'))
    return (s.get(qn('w:fill')) or '').upper() if s is not None else ''
def allbold(p):
    rs=[r for r in p.runs if r.text.strip()]; return bool(rs) and all(r.bold for r in rs)
def paras(c): return [p for p in c.paragraphs if p.text.strip()]
class S: used=[]; fns={}; q=0
def runs(p, bold=True, strip_lead=None):
    parts=[]
    for r in p._p.iter(qn('w:r')):
        ref=r.find(qn('w:footnoteReference'))
        if ref is not None:
            i=ref.get(qn('w:id'))
            if i in S.fns:
                S.used.append(i); k=len(S.used)
                parts.append(f'<button class="fn" data-fn="{i}" aria-expanded="false" aria-label="각주 {k}">{k}</button>')
            continue
        t=''.join(x.text or '' for x in r.iter(qn('w:t'))).replace('\t',' ')
        if not t: continue
        rp=r.find(qn('w:rPr')); b=rp is not None and rp.find(qn('w:b')) is not None and rp.find(qn('w:b')).get(qn('w:val')) not in ('0','false')
        parts.append(f'<strong>{esc(t)}</strong>' if bold and b and t.strip() else esc(t))
    s=''.join(parts).replace('</strong><strong>','')
    return s
def fnblock(start):
    ids=S.used[start:]
    return ''.join(f'<p class="fnt" id="fn{i}" hidden><b>{start+k+1}</b> {esc(S.fns[i])}</p>' for k,i in enumerate(ids))
def ta(ph='나의 생각', rows=2):
    S.q+=1; return f'<textarea id="a{S.q}" rows="{rows}" placeholder="{ph}"></textarea>'
def labsplit(text):
    m=re.match(r'^(\S+(?: \S+)?)\s{2,}(.*)$',text,re.S); return (m.group(1),m.group(2)) if m else (None,text)
def build(path):
    d=docx.Document(path); S.used=[]; S.q=0; S.fns={}
    for rel in d.part.rels.values():
        if rel.reltype.endswith('/footnotes'):
            root=etree.fromstring(rel.target_part.blob)
            for fn in root.iter(qn('w:footnote')):
                t=''.join(x.text or '' for x in fn.iter(qn('w:t'))).strip()
                if t: S.fns[fn.get(qn('w:id'))]=t
    meta={'sections':[]}; out=[]; head=[]; mode=None; pend=None
    for el in d.element.body.iterchildren():
        tag=el.tag.split('}')[1]
        st=len(S.used)
        if tag=='tbl':
            if mode=='ul': out.append('</ul>'); mode=None
            t=Table(el,d); rows=t.rows; tcs=list(rows[0]._tr.iter(qn('w:tc'))); cells=[_Cell(tc,t) for tc in tcs]
            f0=fill(tcs[0]); first=cells[0].text.strip()
            if len(rows)==1 and len(cells)>=4 and f0=='E8EEF5':
                steps=[]
                for c in cells:
                    ps=paras(c); 
                    if ps: steps.append((ps[0].text.strip(), ps[1].text.strip() if len(ps)>1 else ''))
                meta['steps']=steps; continue
            if len(rows)==1 and len(cells)==1:
                ps=paras(cells[0])
                if first.startswith('이 과를 마치면'):
                    meta['goals']=[re.sub(r'^•\s*','',p.text.strip()) for p in ps[1:]]; continue
                if f0=='F3F6FA':
                    h='';
                    for p in ps:
                        if allbold(p) and len(p.text)<60: h+=f'<cite>{esc(p.text.strip())}</cite>'
                        else: h+=f'<p>{runs(p,False)}</p>'
                    if 'verse' not in meta and not out: meta['verse']=h; continue
                    out.append(f'<blockquote>{h}</blockquote>{fnblock(st)}'); continue
                lab,rest=labsplit(ps[0].text.strip())
                if lab=='오늘의 한 줄':
                    out.append(f'<div class="one"><small>오늘의 한 줄</small><p>{esc(rest)}</p></div>'); continue
                if lab=='본문 관찰':
                    items=''.join(f'<li>{esc(re.sub(r"^\d+\.\s*","",p.text.strip()))}</li>' for p in ps[1:] if re.match(r'\d+\.',p.text.strip()))
                    other=''.join(f'<p>{runs(p)}</p>' for p in ps[1:] if not re.match(r'\d+\.',p.text.strip()))
                    out.append(f'<div class="obs"><b class="lab">본문 관찰</b><p class="sub">{esc(rest)}</p><ol>{items}</ol>{other}<label class="sr" for="a{S.q+1}">본문에서 찾은 답</label>{ta("본문에서 찾은 답을 적어 보세요",3)}</div>{fnblock(st)}'); continue
                h=''
                for p in ps:
                    l,r=labsplit(p.text.strip())
                    if l and p.runs and p.runs[0].bold: h+=f'<p><b class="lab">{esc(l)}</b> {esc(r)}</p>'
                    else: h+=f'<p>{runs(p)}</p>'
                out.append(f'<div class="note{" hist" if f0=="F2F2F0" else ""}">{h}</div>{fnblock(st)}'); continue
            # timeline: 2 rows, second row unshaded short dates
            if len(rows)==2 and all(not fill(tc) for tc in rows[1]._tr.iter(qn('w:tc'))):
                widths=[]
                for tc in tcs:
                    w=tc.find('./'+qn('w:tcPr')+'/'+qn('w:tcW')); widths.append(int(w.get(qn('w:w'))) if w is not None else 1)
                dates=[_Cell(tc,t).text.strip().split('\t') for tc in rows[1]._tr.iter(qn('w:tc'))]
                segs=''
                for c,w,dt in zip(cells,widths,dates):
                    ps=paras(c); col=fill(c._tc) or '1F3A5F'
                    segs+=f'<li style="flex:{w}"><div class="dt"><span>{esc(dt[0])}</span>{f"<span>{esc(dt[-1])}</span>" if len(dt)>1 else ""}</div><div class="seg" style="background:#{col}"><b>{esc(ps[0].text.strip())}</b>{"".join(f"<span>{esc(p.text.strip())}</span>" for p in ps[1:])}</div></li>'
                lab=pend or '연대표'; pend=None
                out.append(f'<figure class="tl"><figcaption>{lab}</figcaption><ol>{segs}</ol></figure>'); continue
            hdr=rows[0].cells; ncol=len(hdr)
            cell=lambda c: '<br>'.join(runs(p) for p in paras(c))
            th=''.join(f'<th>{esc(c.text.strip())}</th>' for c in hdr)
            tb=''.join('<tr>'+''.join(f'<td>{cell(c)}</td>' for c in r.cells)+'</tr>' for r in rows[1:])
            out.append(f'<div class="tw"><table class="{"stack" if ncol>3 else "plain"}"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>{fnblock(st)}'); continue
        if tag!='p': continue
        p=Paragraph(el,d); text=p.text.strip()
        if not text: continue
        if len(head)<3 and not meta['sections']:
            if len(head)==1: head.append(re.sub(r'^\d+과\s+','',text))
            else: head.append(text)
            continue
        if not meta['sections'] and 'lead' not in meta and not text.startswith('각주는'):
            meta['lead']=runs(p); meta['lead_fn']=fnblock(st); continue
        if text.startswith('각주는'): meta['fnnote']=text; continue
        bullet=text.startswith('•')
        if mode=='ul' and not bullet: out.append('</ul>'); mode=None
        m=re.match(r'^(.*?)\s{3}(\d+분)$',text)
        if m and allbold(p):
            name=m.group(1); sid=f's{len(meta["sections"])+1}'
            short=name.split('—')[0].strip()
            if meta['sections']: out.append('</section>')
            meta['sections'].append((sid,short))
            out.append(f'<section id="{sid}"><h2>{esc(name)} <span>{m.group(2)}</span></h2>'); mode=None; continue
        if text.startswith('■'):
            t=text.lstrip('■ ').strip()
            if t=='스스로 답해 보기': mode='self'; out.append(f'<h3>{esc(t)}</h3>'); continue
            if t=='함께 드리는 기도': mode='pray'; continue
            out.append(f'<h3>{esc(t)}</h3>'); continue
        if mode=='pray':
            out.append(f'<div class="pray"><small>함께 드리는 기도</small><p>{runs(p)}</p></div>{fnblock(st)}'); mode=None; continue
        if bullet:
            body=re.sub(r'^(<strong>)?•\s*(</strong>)?','',runs(p)).strip()
            if mode=='self' or mode=='selfin':
                mode='selfin'; out.append(f'<div class="think"><label for="a{S.q+1}">{body}</label>{ta()}</div>{fnblock(st)}'); continue
            if mode!='ul': out.append('<ul class="bul">'); mode='ul'
            out.append(f'<li>{body}</li>{fnblock(st)}'); continue
        if mode=='selfin': mode=None
        if text.startswith('연대표') and allbold(p):
            l,r=labsplit(text); pend=f'<b>연대표</b> {esc(r)}'; continue
        nm=re.match(r'^(\d+)\t',p.text)
        if nm:
            body=re.sub(r'^(<strong>)?\d+\s*(</strong>)?\s*','',runs(p),count=1)
            out.append(f'<p class="np"><span class="n">{nm.group(1)}</span>{body}</p>{fnblock(st)}'); continue
        if re.match(r'^Q\s{2}',text):
            out.append(f'<div class="qa"><p class="q"><b>Q</b>{esc(re.sub(r"^Q\s+","",text))}</p>'); mode='qa'; continue
        if mode=='qa' and re.match(r'^A\t',p.text):
            body=re.sub(r'^(<strong>)?A\s*(</strong>)?\s*','',runs(p),count=1)
            out.append(f'<p class="a"><b>A</b>{body}</p></div>{fnblock(st)}'); mode=None; continue
        for key in ('잠깐 나누기:','잠깐 생각해 보기:'):
            if text.startswith(key):
                out.append(f'<div class="think"><label for="a{S.q+1}"><b>{key[:-1]}</b>{esc(text[len(key):].strip())}</label>{ta("생각을 적어 보세요")}</div>{fnblock(st)}'); break
        else:
            if text.startswith('내가 설명하고 싶은 말'):
                out.append(f'<div class="mine"><label for="a{S.q+1}">{esc(text)}</label>{ta("내 말로 적어 보세요",4)}</div>'); continue
            if text.startswith('이번 주 함께 해 보기'):
                out.append(f'<div class="hw">{runs(p)}</div>{fnblock(st)}'); continue
            if text.startswith('다음 과 예고'):
                out.append(f'</section><aside class="next">{runs(p)}</aside>{fnblock(st)}'); meta['closed']=True; continue
            out.append(f'<p>{runs(p)}</p>{fnblock(st)}')
    if mode=='ul': out.append('</ul>')
    if not meta.pop('closed',False): out.append('</section>')
    meta['kicker'],meta['title'],meta['sub']=(head+['','',''])[:3]
    meta['qcount']=S.q; meta['fncount']=len(S.used)
    return meta,'\n'.join(out)
if __name__=='__main__':
    m,b=build(sys.argv[1]); json.dump({'meta':m,'body':b},open(sys.argv[2],'w'),ensure_ascii=False)
    print(m['kicker'],'|',m['title'],'|',m['sub'],'| sec',[s[1] for s in m['sections']],'| steps',len(m.get('steps',[])),'goals',len(m.get('goals',[])),'q',m['qcount'],'fn',m['fncount'],'verse' if 'verse' in m else 'NOVERSE')
