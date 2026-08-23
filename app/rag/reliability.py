PRIORITY={"customer_agreement":4,"current_policy":3,"current_product_or_sop":2,"deprecated_policy":0,"unknown":1}

def rank_sources(results, customer=None):
    ranked=[]
    for r in results:
        applicability = r.get("applicability","general")
        score=PRIORITY.get(r.get("authority","unknown"),1)
        if applicability=="customer_specific": score+=2
        if r.get("freshness")=="current": score+=1
        r=dict(r); r["reliability_score"]=score
        ranked.append(r)
    return sorted(ranked,key=lambda x:(x["reliability_score"],x["score"]),reverse=True)

def conflict_summary(results):
    auth={r["authority"] for r in results}
    if "deprecated_policy" in auth and ("current_policy" in auth or "customer_agreement" in auth):
        return "Deprecated guidance was retrieved but is lower priority than current/contractual sources."
    if "customer_agreement" in auth and "current_policy" in auth:
        return "A customer agreement and current policy were both retrieved; the signed customer agreement has precedence when its clause applies."
    return "No material authority conflict detected in retrieved sources."
