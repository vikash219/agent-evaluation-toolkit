"""Portable cosine-centroid model with exact Python/JS feature parity."""
from __future__ import annotations
import json, math, re, collections, pathlib
ROOT=pathlib.Path(__file__).resolve().parent
def features(q):
    w=re.findall(r"[a-z0-9]+",q.lower())
    return collections.Counter(['w:'+x for x in w]+['b:'+a+' '+b for a,b in zip(w,w[1:])]+['c:'+x[i:i+3] for x in w for i in range(len(x)-2)])
def train(rows):
    df=collections.Counter()
    for q,y in rows: df.update(features(q).keys())
    idf={k:math.log((1+len(rows))/(1+n))+1 for k,n in df.items() if n>=2}
    labels=sorted({y for q,y in rows}); sums={y:collections.Counter() for y in labels}
    for q,y in rows:
        v={k:n*idf[k] for k,n in features(q).items() if k in idf}; norm=math.sqrt(sum(x*x for x in v.values())) or 1
        sums[y].update({k:x/norm for k,x in v.items()})
    index={k:[] for k in idf}
    for i,y in enumerate(labels):
        norm=math.sqrt(sum(x*x for x in sums[y].values())) or 1
        for k,x in sums[y].items():index[k].extend([i,round(x/norm,8)])
    return {'labels':labels,'features':{k:[round(idf[k],8),v] for k,v in index.items()}}
def predict(q,model):
    scores=[0.0]*len(model['labels']); norm=0.0
    for k,n in features(q).items():
        row=model['features'].get(k)
        if row is None:continue
        idf,weights=row; x=n*idf; norm+=x*x
        for j in range(0,len(weights),2): scores[weights[j]]+=x*weights[j+1]
    norm=math.sqrt(norm) or 1
    ordered=sorted(range(len(scores)),key=lambda i:(-scores[i],i))[:3]
    top=[{'intent':model['labels'][i],'score':round(scores[i]/norm,8)} for i in ordered]
    return {'intent':top[0]['intent'],'score':top[0]['score'],'margin':round(top[0]['score']-top[1]['score'],8),'top':top}
def route(p,policy,threshold,margin):
    if p['intent'] not in policy or p['score']<threshold or p['margin']<margin:return 'abstain'
    return policy[p['intent']][0]
