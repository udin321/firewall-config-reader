from html import escape
import re
import streamlit as st

DARK_CSS = """<style>
.stApp {background:#101820!important;color:#e5edf2!important;}
[data-testid="stSidebar"] {background:#111c23!important;border-right:1px solid #293c43;}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {color:#c5d7dc;}
[data-testid="stSidebar"] [role="radiogroup"] label {border-radius:8px;padding:8px 10px;margin:2px 0;}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {background:#164e4b!important;color:#72ead1!important;}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {background:#20383c;}
[data-testid="stMetric"] {background:#1c2b35!important;border:1px solid #2a4148!important;border-radius:12px;padding:15px;}
[data-testid="stMetricValue"] {color:#56dfbb!important;}
[data-testid="stMetricLabel"] {color:#c4d5db!important;}
[data-testid="stMainBlockContainer"] h1,[data-testid="stMainBlockContainer"] h2,[data-testid="stMainBlockContainer"] h3 {color:#e5edf2!important;}
[data-testid="stCaptionContainer"] {color:#a8bec5!important;}
.jn-profile {background:#172831;border:1px solid #29454a;border-radius:12px;padding:18px;margin:10px 0 16px;color:#dce9ec;}
.jn-profile strong {color:#56dfbb;font-size:24px;}
.jn-kicker {font-size:11px;letter-spacing:1.5px;color:#a9c3c7;}
.jn-topology {background:#172831;border:1px solid #29454a;border-radius:12px;padding:16px;color:#e5edf2;}
.jn-nodes {display:flex;flex-wrap:wrap;gap:12px;justify-content:center;margin:18px 0;}
.jn-node {background:#203b43;border:1px solid #39bfa8;border-radius:10px;padding:14px;min-width:110px;text-align:center;}
.jn-node small {display:block;color:#a9c3c7;margin-top:4px;}
.jn-reth {background:#164e4b;color:#a7f3d0;border-radius:8px;padding:12px;text-align:center;margin:12px auto;max-width:440px;}
</style>"""

def css():
    theme=getattr(getattr(st.context,"theme",None),"type","dark")
    if theme!="light":
        return DARK_CSS
    palette={"#101820":"#f5f8f7","#e5edf2":"#18343a","#111c23":"#edf5f2","#293c43":"#c5d9d4","#c5d7dc":"#314c50","#164e4b":"#d5eee5","#72ead1":"#075c4d","#20383c":"#e1f0eb","#1c2b35":"#ffffff","#2a4148":"#c5d9d4","#56dfbb":"#087565","#c4d5db":"#314c50","#a8bec5":"#526b70","#172831":"#ffffff","#29454a":"#c5d9d4","#dce9ec":"#18343a","#a9c3c7":"#526b70","#203b43":"#e1f0eb","#39bfa8":"#168575","#a7f3d0":"#075c4d"}
    return re.sub("|".join(map(re.escape,palette)),lambda m:palette[m.group()],DARK_CSS)

def profile(rows):
    version=next((r["Statement"].partition(" ")[2] for r in rows if r["Section"]=="version"),"Not found")
    names=[r["Statement"].partition(" ")[2] for r in rows if r["Statement"].startswith("host-name ") and r["State"]!="Inactive"]
    st.markdown('<div class="jn-profile"><div class="jn-kicker">CONFIGURATION PROFILE</div><strong>Juniper SRX</strong><div>Junos OS '+escape(version)+'</div><div>'+escape(" · ".join(dict.fromkeys(names)) or "Hostname not found")+'</div></div>',unsafe_allow_html=True)

def topology(rows, interfaces):
    groups=set()
    for r in rows:
        if r["State"]=="Inactive": continue
        m=re.match(r"groups / (node[01])(?: / |$)",r["Path"])
        if m: groups.add(m.group(1))
    reths=[i["Interface"] for i in interfaces if re.fullmatch(r"reth\d+",i["Interface"]) and i["State"]!="Inactive"]
    if not groups and not reths:
        st.info("No node groups or redundant Ethernet interfaces identified.")
        return
    nodes="".join('<div class="jn-node">SRX · '+escape(n)+'<small>Configured group</small></div>' for n in sorted(groups))
    reth='<div class="jn-reth">'+escape(" · ".join(reths))+'</div>' if reths else ""
    st.markdown('<div class="jn-topology"><b>Configured cluster structure</b><div class="jn-nodes">'+nodes+'</div>'+reth+'</div>',unsafe_allow_html=True)
    st.caption("Configuration inventory only. Node roles, physical links and HA health are not inferred.")
