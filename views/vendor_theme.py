"""Accessible vendor accents and explicit paired row colours."""
import streamlit as st

def dark_mode():
    return getattr(getattr(st.context,"theme",None),"type","dark")!="light"

def vendor():
    if st.session_state.get("workspace_mode_segmented","Configuration Reader / TSF")!="Configuration Reader / TSF":
        return None
    return st.session_state.get("vendor") if "parsed_data" in st.session_state else None

def accents():
    palettes={"Palo Alto":("#c65c19","#ffb477","#a4430d","#893807"),"FortiGate":("#c83949","#ff9ca5","#b42335","#991b2e"),"Juniper SRX":("#168575","#56dfbb","#087565","#075c4d")}
    p=palettes.get(vendor())
    return (p[:2] if dark_mode() else p[2:]) if p else None

def row_style(kind):
    dark={"highlight":("#44351e","#ffe5a3"),"zone":("#303d46","#e5edf2"),"disabled":("#40262e","#ffb9c0"),"switch":("#203c4a","#d4efff"),"child":("#202b34","#e5edf2"),"panorama":("#39304a","#eadcff")}
    light={"highlight":("#fff3cd","#533b0b"),"zone":("#dfe6e9","#263746"),"disabled":("#fdecea","#842a35"),"switch":("#eaf4fb","#174b69"),"child":("#f0f4f6","#243746"),"panorama":("#f3e5f5","#56336a")}
    bg,fg=(dark if dark_mode() else light)[kind]
    return f"background-color:{bg};color:{fg}"
