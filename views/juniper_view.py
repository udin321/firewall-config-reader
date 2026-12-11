import streamlit as st
import pandas as pd
from parsers.juniper import parse
from parsers import juniper_inventory as inv
from views.juniper_brand import WORDMARK
from views.juniper_style import css, profile, topology
from views.workspace_nav import sidebar_menu

NAV = {"Dashboard":["Overview"],"Network":["Interfaces","Routing","Class of service"],"Security":["Security zones","Security policies","NAT","Objects & applications","VPN","Firewall filters"],"Device":["Chassis cluster","System & administration"],"Tools":["Configuration explorer"]}

MODELS = {"Security policies":inv.policies,"Interfaces":inv.interfaces,"Security zones":inv.zones,"Objects & applications":inv.applications,"NAT":inv.nat,"Chassis cluster":inv.cluster}

MENUS = {
    "Interfaces": ("interfaces",),
    "Routing": ("routing-options","routing-instances","protocols"),
    "Security zones": ("security / zones",),
    "Security policies": ("security / policies",),
    "NAT": ("security / nat",),
    "Objects & applications": ("applications","security / address-book","address-book"),
    "VPN": ("security / ike","security / ipsec"),
    "Chassis cluster": ("chassis","groups","apply-groups"),
    "Firewall filters": ("firewall",),
    "Class of service": ("class-of-service",),
    "System & administration": ("system","snmp","access","forwarding-options"),
    "Configuration explorer": (),
}

def render(raw):
    st.markdown(css(),unsafe_allow_html=True)
    rows,warnings=parse(raw)
    st.markdown("""<div style="border:1px solid #148a80;border-left:5px solid #14b8a6;border-radius:14px;padding:20px;margin:8px 0 18px;background:linear-gradient(115deg,#0f3440,#163e42);color:#e6fffb"><small>JUNOS OS / CONFIGURATION WORKSPACE</small><h2 style="margin:6px 0;color:#e6fffb">Juniper SRX</h2><span>Explore · Inspect · Understand</span></div>""",unsafe_allow_html=True)
    st.caption("J-Web-inspired offline inventory · Configured settings only · No live device status")
    st.warning("Use sanitized backups only. Credential masking is best effort; configuration details may be sensitive.")
    for warning in warnings[:10]:
        st.warning(warning)
    if not rows:
        st.info("No supported configuration statements found.")
        return
    df=pd.DataFrame(rows)
    cols=st.columns(3)
    cols[0].metric("Statements",len(df))
    cols[1].metric("Top-level sections",df.Section.nunique())
    cols[2].metric("Inactive statements",int((df.State=="Inactive").sum()))
    with st.sidebar:
        st.markdown(WORDMARK,unsafe_allow_html=True)
        st.caption("JUNOS CONFIGURATION")
        group=sidebar_menu(list(NAV),"juniper_group")
        st.caption(group.upper())
        menu=sidebar_menu(NAV[group],"juniper_menu_"+group,indent=True)
    st.caption("Juniper SRX / "+group+" / "+menu)
    if menu=="Overview":
        st.subheader("Overview")
        profile(rows)
        cards=st.columns(4)
        for card,label,fn in zip(cards,["Policies","Interfaces","Zones","Applications"],[inv.policies,inv.interfaces,inv.zones,inv.applications]):
            card.metric(label,len(fn(rows)))
        st.caption("Counts reflect explicitly configured hierarchical objects, not inherited or live state.")
        topology(rows,inv.interfaces(rows))
        st.bar_chart(df.Section.value_counts())
        st.dataframe(df.groupby("Section",sort=False).size().rename("Statements"),use_container_width=True)
        return
    st.subheader(menu)
    if menu=="Chassis cluster": topology(rows,inv.interfaces(rows))
    if menu=="Security policies":
        policies=inv.policies(rows)
        c1,c2=st.columns(2)
        c1.metric("Policies",len(policies))
        c2.metric("Zone pairs",len({(p["From zone"],p["To zone"]) for p in policies}))
    if menu in MODELS:
        records=MODELS[menu](rows)
        if records:
            st.markdown("#### Configuration summary")
            summary=pd.DataFrame(records)
            if menu=="Security policies":
                c1,c2=st.columns(2)
                src=c1.selectbox("From zone",["All",*summary["From zone"].unique().tolist()])
                dst=c2.selectbox("To zone",["All",*summary["To zone"].unique().tolist()])
                if src!="All": summary=summary[summary["From zone"]==src]
                if dst!="All": summary=summary[summary["To zone"]==dst]
            term=st.text_input("Search summary",key="juniper_summary_"+menu)
            if term: summary=summary[summary.astype(str).apply(lambda c:c.str.contains(term,case=False,regex=False)).any(axis=1)]
            st.dataframe(summary,hide_index=True,use_container_width=True)
            if not summary.empty:
                selected=st.selectbox("Inspect record",summary.index.tolist(),format_func=lambda i: " · ".join(str(summary.loc[i,c]) for c in summary.columns[:3]),key="juniper_record_"+menu)
                with st.expander("Selected configuration record",expanded=True):
                    record=summary.loc[selected].to_dict()
                    st.dataframe(pd.DataFrame({"Property":list(record),"Value":[str(x) for x in record.values()]}),hide_index=True,use_container_width=True)
                    if menu=="Security policies":
                        st.caption("Configured match and action; not a live traffic decision.")
            st.markdown("#### Configuration statements")
    prefixes=MENUS[menu]
    if prefixes:
        mask=df.apply(lambda row:any(row.Path==p or row.Path.startswith(p+" / ") or row.Section==p or (p=="address-book" and " / address-book" in row.Path) for p in prefixes),axis=1)
        df=df[mask]
    if menu=="Configuration explorer":
        section=st.selectbox("Configuration section",["All",*sorted(df.Section.unique())])
        if section!="All": df=df[df.Section==section]
    q=st.text_input("Search configuration",key="juniper_search_"+menu)
    if q:
        df=df[df.astype(str).apply(lambda c:c.str.contains(q,case=False,regex=False)).any(axis=1)]
    st.caption(f"{len(df):,} matching statements · original order")
    if df.empty:
        st.info("No matching configuration statements.")
        return
    max_page=max(1,(len(df)+199)//200)
    page=st.number_input("Page",min_value=1,max_value=max_page,step=1,key="juniper_page_"+menu+"_"+str(max_page))
    st.dataframe(df.iloc[(page-1)*200:page*200],hide_index=True,use_container_width=True)
    st.caption("Use the configuration explorer for sections not represented in dedicated menus.")
