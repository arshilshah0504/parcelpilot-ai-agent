import streamlit as st, requests, os
st.set_page_config(page_title="ParcelPilot AI",page_icon="📦",layout="wide")
BACKEND=os.getenv("BACKEND_URL","http://localhost:8000")

roles={
"Support Agent":("support_agent",["ACCT-001"]),
"Support Manager":("support_manager",[]),
"Operations Manager":("operations_manager",[]),
"Admin":("admin",[])
}
with st.sidebar:
    st.title("ParcelPilot AI")
    name=st.text_input("User","demo-user")
    label=st.selectbox("Role",list(roles))
    role,scope=roles[label]
    st.caption(f"Role: {role}")
    try:
        h=requests.get(f"{BACKEND}/api/health",timeout=3).json()
        st.success("Backend online")
        st.caption(f"Dataset snapshot: {h['dataset_snapshot']}")
    except Exception:
        st.error("Backend offline")
    st.divider()
    st.write("Permissions are enforced by backend tools.")

st.title("Support & Operations Agent")
st.caption("Grounded investigation over policies, agreements, product documentation, and operational data.")

if "messages" not in st.session_state: st.session_state.messages=[]
for m in st.session_state.messages:
    with st.chat_message(m["role"]): st.markdown(m["content"])

q=st.chat_input("Ask about an order, ticket, policy, SLA, or issue")
if q:
    user={"user_id":name,"role":role,"account_scope":scope}
    st.session_state.messages.append({"role":"user","content":q})
    with st.chat_message("assistant"):
        with st.spinner("Investigating..."):
            try:
                r=requests.post(f"{BACKEND}/api/chat",json={"message":q,"user":user},timeout=60)
                r.raise_for_status(); data=r.json()
                st.markdown("### Answer")
                st.write(data["answer"])
                st.metric("Confidence",data["confidence"])
                with st.expander("Tool activity",expanded=False):
                    for x in data["tool_activity"]: st.write(x)
                with st.expander("Sources",expanded=False):
                    for s in data["sources"]:
                        st.write(f"**{s['document_name']}** — page {s['page_number']} · {s['authority']} · {s['applicability']}")
                if data.get("action_proposal"):
                    st.warning("A state-changing action has been prepared. Explicit confirmation is required.")
                    st.json(data["action_proposal"])
                    if st.button("Confirm Action",key=data["action_proposal"]["proposal_id"]):
                        ex=requests.post(f"{BACKEND}/api/actions/execute",json={"user":user,"proposal_id":data["action_proposal"]["proposal_id"],"confirm":True},timeout=10)
                        st.success(ex.json())
            except Exception as e:
                st.error(f"Request failed safely: {e}")
    st.session_state.messages.append({"role":"assistant","content":data["answer"] if 'data' in locals() else "Request failed."})

st.divider()
st.subheader("Issue Intelligence")
if role in {"operations_manager","admin","support_manager"}:
    try:
        issues=requests.get(f"{BACKEND}/api/issues",params={"user_id":name,"role":role},timeout=10).json()
        st.dataframe(issues,use_container_width=True)
    except Exception as e: st.info(f"Issue Intelligence unavailable: {e}")
else:
    st.info("Issue Intelligence is restricted to management/operations roles.")
