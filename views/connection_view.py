"""Render passive evidence diagrams without external services."""
import streamlit as st
from html import escape
from tsf.connection_view import conversations
from tsf.connection_assessment import report
from tsf.connection_correlation import trace_index, candidates
from tsf.log_groups import trace_groups
from views.tsf_review import csv_bytes

def render_connections(rows):
    st.subheader("Traffic connection investigation")
    st.caption("IPv4 and selected IPv6 TCP, UDP and ICMP text captures. Grouped by endpoint pair and file; repeated observations, reused ports and NAT can prevent reliable session reconstruction.")
    groups=conversations(rows)
    if groups:
        protocol=st.selectbox("Protocol",["All","TCP","UDP","ICMP"],key="connection_protocol")
        query=st.text_input("Filter endpoint or filename",key="connection_query").strip().lower()
        groups=[g for g in groups if (protocol=="All" or g["Protocol"]==protocol) and (not query or query in " ".join([g["Endpoint A"],g["Endpoint B"],g["File"]]).lower())]
        if not groups:
            st.info("No conversations match these filters.")
            return
        summary=[{k:v for k,v in g.items() if k!="Events"} for g in groups]
        a,b,c=st.columns(3)
        a.metric("Conversations",len(groups))
        b.metric("TCP",sum(g["Protocol"]=="TCP" for g in groups))
        c.metric("UDP",sum(g["Protocol"]=="UDP" for g in groups))
        st.dataframe(summary,hide_index=True)
        i=st.selectbox("Observed conversation",range(len(groups)),format_func=lambda i:f'{groups[i]["Endpoint A"]} ↔ {groups[i]["Endpoint B"]} | {groups[i]["File"]}')
        g=groups[i]
        c1,c2=st.columns(2)
        c1.metric("Observed state",g["State"])
        c2.metric("Captured lines",g["Observed lines"])
        c3,c4=st.columns(2)
        c3.metric("A → B observations",g["Forward observations"])
        c4.metric("B → A observations",g["Reverse observations"])
        st.caption("Sequence of observed lines; not proof of delivery or application success.")
        page=st.number_input("Timeline page",min_value=1,max_value=max(1,(len(g["Events"])+49)//50),step=1,key="conn_page_"+str(i)+"_"+str(len(g["Events"])))
        visible=g["Events"][(page-1)*50:page*50]
        with st.container(border=True):
            left,firewall,right=st.columns(3)
            firewall.markdown("**FortiGate**")
            firewall.caption("Capture observations")
            left.markdown("**Endpoint A**")
            left.code(g["Endpoint A"],language=None)
            right.markdown("**Endpoint B**")
            right.code(g["Endpoint B"],language=None)
            for event in visible:
                forward=event["Source"]==g["Endpoint A"]
                arrow="→" if forward else "←"
                flags=escape(event["Flags"])
                line=escape(str(event["Line"]))
                interface=escape(event.get("Interface","") or "Unknown interface")
                direction=escape(event.get("Direction",""))
                seq=escape(str(event["Sequence"])) if event["Sequence"] is not None else "—"
                ack=escape(str(event["Acknowledgment"])) if event["Acknowledgment"] is not None else "—"
                color="#b45309" if "rst" in event["Flags"] or "fin" in event["Flags"] else "#168575"
                x1,x2=(12,288) if forward else (288,12)
                tip=f"{x2},18 {x2+(10 if not forward else -10)},12 {x2+(10 if not forward else -10)},24"
                st.markdown(f'<div style="display:grid;grid-template-columns:1fr 2fr 1fr;align-items:center;gap:8px;padding:8px 0;border-bottom:1px solid #64748b44"><span style="text-align:center">A</span><span style="text-align:center"><strong>{flags}</strong><svg viewBox="0 0 300 36" width="100%" height="36" aria-label="{arrow}"><line x1="{x1}" y1="18" x2="{x2}" y2="18" stroke="{color}" stroke-width="2"/><polygon points="{tip}" fill="{color}"/></svg><small>Line {line} · {interface} {direction} · Seq {seq} · Ack {ack}</small></span><span style="text-align:center">B</span></div>',unsafe_allow_html=True)
        st.caption(g["Sequence validation"])
        st.metric("Repeated control-packet signatures",g["Repeated signatures"])
        st.dataframe(g["Events"],hide_index=True)
        st.subheader("Related debug evidence")
        matches=candidates(g,trace_index(rows))
        st.caption("Candidate matches ranked by nearest comparable timestamp when available; clock alignment, NAT and session identity are not verified.")
        if matches:
            st.dataframe(matches[:100],hide_index=True)
            st.download_button("Export candidate references",csv_bytes(matches),"candidate-references.csv","text/csv",on_click="ignore")
        else:
            st.info("No matching endpoint and protocol evidence found.")
        st.download_button("Download investigation report",report(g),"connection-investigation.txt","text/plain",on_click="ignore")
        st.download_button("Export conversation evidence",csv_bytes(g["Events"]),"conversation.csv","text/csv",on_click="ignore")
    else: st.info("No supported capture lines found.")
    st.subheader("Debug flow evidence sequence")
    traces=trace_groups(rows)
    if traces:
        i=st.selectbox("Select trace",range(len(traces)),format_func=lambda i:f'{traces[i]["File"]} | {traces[i]["Trace"]}',key="visual_trace")
        g=traces[i]
        events=[r for r in rows if r["File"]==g["File"] and r["Trace"]==g["Trace"]]
        for event in events[:100]:
            st.write(f'↓ Line {event["Line"]}: {event["Event"]}')
        st.download_button("Export trace evidence",csv_bytes(events),"trace.csv","text/csv",on_click="ignore")
    else: st.info("No trace groups found.")
    st.caption("Candidate references do not establish session identity.")
