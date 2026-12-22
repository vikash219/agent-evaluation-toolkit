"""Actual LangGraph execution; no external account actions or LLM calls."""
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from model import predict,route
class State(TypedDict,total=False):
    query:str
    prediction:dict
    decision:str
    answer:str
    source:str|None
    trace:list
def make_agent(model, policy, threshold, margin):
    def classify(s):
        p=predict(s['query'],model)
        return {'prediction':p,'trace':[{'node':'classify','detail':f"{p['intent']} • similarity {p['score']:.3f} • margin {p['margin']:.3f}"}]}
    def gate(s):
        decision=route(s['prediction'],policy,threshold,margin)
        return {'decision':decision,'trace':s['trace']+[{'node':'policy_gate','detail':decision}]}
    def information(s):
        i=s['prediction']['intent']; return {'answer':policy[i][1],'source':f'demo-policy/{i}','trace':s['trace']+[{'node':'lookup_policy','detail':'Read approved demo knowledge article'}]}
    def handoff(s):
        i=s['prediction']['intent']; return {'answer':policy[i][1]+' This demo has not accessed your account or created a ticket.','source':f'demo-policy/{i}','trace':s['trace']+[{'node':'preview_handoff','detail':'Preview only; no external action or account access'}]}
    def abstain(s):
        return {'answer':'I cannot confidently route this request within the supported demo services. Please clarify or contact verified support.','source':None,'trace':s['trace']+[{'node':'abstain','detail':'No tool called; no unsupported answer'}]}
    def verify(s):
        ok=(s['decision']=='abstain' and s['source'] is None) or (s['source']==f"demo-policy/{s['prediction']['intent']}" and s['prediction']['intent'] in policy)
        if not ok: raise RuntimeError('Policy provenance mismatch')
        return {'trace':s['trace']+[{'node':'verify','detail':'Policy provenance and action boundary verified'}]}
    g=StateGraph(State)
    for n,f in [('classify',classify),('policy_gate',gate),('lookup_policy',information),('preview_handoff',handoff),('abstain',abstain),('verify',verify)]:g.add_node(n,f)
    g.add_edge(START,'classify');g.add_edge('classify','policy_gate')
    g.add_conditional_edges('policy_gate',lambda s:s['decision'],{'information':'lookup_policy','secure_handoff':'preview_handoff','urgent_handoff':'preview_handoff','abstain':'abstain'})
    for n in ['lookup_policy','preview_handoff','abstain']:g.add_edge(n,'verify')
    g.add_edge('verify',END)
    return g.compile()
