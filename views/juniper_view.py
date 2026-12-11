import streamlit as st
import pandas as pd
from parsers.juniper import parse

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
    rows,warnings=parse(raw)
    st.title("Juniper SRX · Configuration workspace")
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
    menu=st.sidebar.radio("Juniper navigation",["Overview",*MENUS],key="juniper_navigation")
    if menu=="Overview":
        st.subheader("Configuration inventory")
        st.bar_chart(df.Section.value_counts())
        st.dataframe(df.groupby("Section",sort=False).size().rename("Statements"),use_container_width=True)
        return
    st.subheader(menu)
    prefixes=MENUS[menu]
    if prefixes:
        mask=df.apply(lambda row:any(row.Path==p or row.Path.startswith(p+" / ") or row.Section==p or (p=="address-book" and " / address-book" in row.Path) for p in prefixes),axis=1)
        df=df[mask]
    q=st.text_input("Search configuration",key="juniper_search_"+menu)
    if q:
        df=df[df.astype(str).apply(lambda c:c.str.contains(q,case=False,regex=False)).any(axis=1)]
    st.caption(f"{len(df):,} matching statements · original order")
    if df.empty:
        st.info("No matching configuration statements.")
        return
    page=st.number_input("Page",min_value=1,max_value=max(1,(len(df)+199)//200),step=1,key="juniper_page_"+menu)
    st.dataframe(df.iloc[(page-1)*200:page*200],hide_index=True,use_container_width=True)
    st.caption("Use the configuration explorer for sections not represented in dedicated menus.")
