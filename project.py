import re
from lxml import html
from common import download,save,load

SAMPLE='apple supply manufacturing'
SOURCES={
'apple':'https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/aapl-20240928.htm',
'msft':'https://www.sec.gov/Archives/edgar/data/789019/000095017024087843/msft-20240630.htm',
'goog':'https://www.sec.gov/Archives/edgar/data/1652044/000165204425000014/goog-20241231.htm'}
START=re.compile(r'^ITEM\s+1A\s*\.?\s*RISK\s+FACTORS$',re.I)
STOP=re.compile(r'^ITEM\s+1B\s*\.?\s*UNRESOLVED\s+STAFF\s+COMMENTS$',re.I)
THEMES={'cybersecurity':r'cyber|ransomware|data breach','regulatory':r'regulat|antitrust|litigation','supply':r'supply chain|supplier|manufactur','competition':r'competit|market share','macro':r'inflat|exchange rate|economic condition','environment':r'climate|environmental'}

def normal(t): return ' '.join(t.text_content().split())

def section(tree):
    blocks=[]
    for b in tree.xpath('//p|//div'):
        if not any(getattr(x,'tag',None) in ('p','div','table') for x in b):
            t=normal(b)
            if t: blocks.append((t,b))
    starts=[i for i,(t,b) in enumerate(blocks) if START.fullmatch(t) and not b.xpath('ancestor::table')]
    stops=[i for i,(t,b) in enumerate(blocks) if STOP.fullmatch(t) and not b.xpath('ancestor::table')]
    if len(starts)!=1 or not any(j>starts[0] for j in stops):
        raise ValueError(f'Unexpected filings layout; start={starts} stop={stops}')
    i=starts[0]
    j=min(k for k in stops if k>i)
    id_=blocks[i][1].get('id')
    if not id_:
        for el in [blocks[i][1]]+list(blocks[i][1].iterancestors())[:1]:
            p=el.getprevious()
            if p is not None and p.get('id'):
                id_=p.get('id'); break
            if el.get('id'):
                id_=el.get('id'); break
    return id_,[t for t,_ in blocks[i+1:j] if len(t)>75]

def train():
    state={}
    results={}
    for key,url in SOURCES.items():
        tree=html.parse(str(download(url,key+'.html')))
        anchor,paras=section(tree)
        source=url+(f'#{anchor}' if anchor else '')
        hits={name:[p for p in paras if re.search(rx,p,re.I)] for name,rx in THEMES.items()}
        # The literal baseline can latch onto an earlier contents-table mention.
        whole=' '.join(normal(tree.getroot()).split())
        start=re.search(r'\bItem\s+1A\b',whole,re.I)
        stop=re.search(r'\bItem\s+1B\b',whole[start.end():],re.I)
        baseline=whole[start.end():start.end()+stop.start()] if stop else ''
        state[key]={'source':source,'themes':hits,'section_overview':paras[:3]}
        results[key]=dict(section_words=sum(len(p.split()) for p in paras),literal_baseline_words=len(baseline.split()),paragraphs=len(paras),anchor_found=bool(anchor),theme_counts={k:len(x) for k,x in hits.items()})
        assert len(paras)>10
    save(state)
    return {'filings':results,'scope':'section extraction with keyword triage; no clause-level gold set'}

def predict(text):
    state=load()
    name,*rest=text.lower().split()
    if name not in state: return {'filers':list(state)}
    record=state[name]
    theme=next((key for key in record['themes'] if key in rest),'')
    selected=record['themes'].get(theme,record['section_overview'])
    return dict(issuer=name,theme=theme or 'section-opening excerpts',source=record['source'],count=len(selected),extracts=selected[:3])
