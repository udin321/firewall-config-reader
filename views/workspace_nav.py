"""Native icon navigation with persistent selection."""
import streamlit as st

ICONS={"Dashboard":"dashboard","Overview":"dashboard","Network":"lan","Security":"shield","Device":"dns","Tools":"build","Interfaces":"settings_ethernet","Routing":"route","Class of service":"speed","Security zones":"shield","Security policies":"policy","NAT":"swap_horiz","Objects & applications":"category","VPN":"lock","Firewall filters":"filter_alt","Chassis cluster":"storage","System & administration":"settings","Configuration explorer":"code","Configuration Reader / TSF":"folder_open","Configuration Comparison":"compare_arrows","Log Analyzer":"monitoring"}

def sidebar_menu(options,key,indent=False):
    if st.session_state.get(key) not in options:
        st.session_state[key]=options[0]
    for i,option in enumerate(options):
        if st.button(("    " if indent else "")+option,icon=":material/"+ICONS.get(option,"chevron_right")+":",key=key+"_button_"+str(i),type="primary" if st.session_state[key]==option else "secondary",use_container_width=True):
            st.session_state[key]=option
            st.rerun()
    return st.session_state[key]

DARK_CSS="""<style>
[data-testid="stSidebar"] [data-testid="stButton"] button {justify-content:flex-start;border-radius:8px;min-height:36px;border:1px solid transparent;}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] {background:#164e4b!important;color:#a7f3d0!important;border-color:#28796d!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="secondary"] {background:transparent!important;color:#c5d7dc!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button:hover {border-color:#39bfa8!important;}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {color:#56dfbb!important;border-bottom:2px solid #56dfbb!important;}
</style>"""


def CSS():
    from views.vendor_theme import accents, vendor
    colors=accents()
    if colors and vendor() in ("Palo Alto","FortiGate"):
        return DARK_CSS.replace("#56dfbb",colors[1]).replace("#39bfa8",colors[0])
    if getattr(getattr(st.context,"theme",None),"type","dark")=="light":
        return DARK_CSS.replace("#164e4b","#d5eee5").replace("#a7f3d0","#075c4d").replace("#28796d","#168575").replace("#c5d7dc","#314c50").replace("#56dfbb","#087565")
    return DARK_CSS
