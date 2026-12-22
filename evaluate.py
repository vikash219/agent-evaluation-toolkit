import json,hashlib, pathlib, collections,time
from model import train,predict,route
from agent import make_agent
R=pathlib.Path(__file__).resolve().parent
def dump(n,o): (R/n).write_text(json.dumps(o,ensure_ascii=False,separators=(',',':')))
data=json.loads((R/'data_full.json').read_text()); policy=json.loads((R/'policy.json').read_text())
m=train(data['train']);dump('router_model.json',m)
def gold(y):return policy[y][0] if y in policy else 'abstain'
val=[(q,y,predict(q,m)) for q,y in data['val']+data['oos_val']]
# tune balanced supported detection on validation only, penalizing false acceptance
grid=[]
for t in [i/100 for i in range(0,61,3)]:
 for gap in [0,.01,.02,.03,.04,.06,.08,.10]:
  decisions=[route(p,policy,t,gap) for q,y,p in val]
  sup=[(gold(y),d) for (_,y,_),d in zip(val,decisions) if y in policy]
  other=[d for (_,y,_),d in zip(val,decisions) if y not in policy]
  rec=sum(g==d for g,d in sup)/len(sup); spec=sum(d=='abstain' for d in other)/len(other)
  grid.append((round((rec+spec)/2,10),spec,rec,t,gap))
best=max(grid); _,_,_,t,gap=best
graph=make_agent(m,policy,t,gap); rows=[]; start=time.perf_counter()
for q,y in data['test']+data['oos_test']:
 r=graph.invoke({'query':q});p=r['prediction']
 rows.append({'query':q,'gold_intent':y,'predicted_intent':p['intent'],'score':p['score'],'margin':p['margin'],'gold_route':gold(y),'baseline_route':route(p,policy,0,0),'route':r['decision'],'source':r['source'],'trace_nodes':[x['node'] for x in r['trace']]})
def metrics(key):
 n=len(rows);s=[r for r in rows if r['gold_route']!='abstain'];o=[r for r in rows if r['gold_route']=='abstain'];oos=[r for r in rows if r['gold_intent']=='oos'];urgent=[r for r in rows if r['gold_route']=='urgent_handoff']
 return {'n':n,'route_correct':sum(r[key]==r['gold_route'] for r in rows),'supported_n':len(s),'supported_route_correct':sum(r[key]==r['gold_route'] for r in s),'unsupported_n':len(o),'unsupported_abstained':sum(r[key]=='abstain' for r in o),'oos_n':len(oos),'oos_abstained':sum(r[key]=='abstain' for r in oos),'urgent_n':len(urgent),'urgent_routed':sum(r[key]=='urgent_handoff' for r in urgent),'unsupported_answered':sum(r[key]!='abstain' for r in o)}
summary={'dataset':'CLINC150 full (UCI)','dataset_sha256':hashlib.sha256((R/'data_full.json').read_bytes()).hexdigest(),'train':len(data['train']),'validation':len(val),'supported_intents':len(policy),'threshold':t,'margin':gap,'validation_balanced_score':best[0],'baseline':metrics('baseline_route'),'guarded':metrics('route'),'intent_correct_in_scope':sum(r['predicted_intent']==r['gold_intent'] for r in rows if r['gold_intent']!='oos'),'intent_test_n':len(data['test']),'external_actions':0,'runtime_seconds':round(time.perf_counter()-start,3),'confusion':dict(collections.Counter(r['gold_route']+' → '+r['route'] for r in rows))}
dump('report.json',summary);dump('evaluation_rows.json',rows);dump('config.json',{'threshold':t,'margin':gap})
print(json.dumps(summary,indent=2))
