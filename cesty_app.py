import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Evidence jízd", page_icon="🚐", layout="centered")

# --- VLASTNÍ CSS ANIMACE A MODERNÍ DESIGN ---
st.markdown("""
<style>
    @keyframes fadeSlideUp {
        0% {
            opacity: 0;
            transform: translateY(18px);
        }
        100% {
            opacity: 1;
            transform: translateY(0);
        }
    }

    @keyframes pulseGlow {
        0% { box-shadow: 0 4px 15px rgba(0, 132, 255, 0.15); }
        50% { box-shadow: 0 6px 25px rgba(0, 132, 255, 0.35); }
        100% { box-shadow: 0 4px 15px rgba(0, 132, 255, 0.15); }
    }

    .block-container {
        animation: fadeSlideUp 0.55s cubic-bezier(0.22, 1, 0.36, 1);
    }

    div.stButton > button {
        border-radius: 12px !important;
        font-weight: 600 !important;
        transition: all 0.25s cubic-bezier(0.25, 0.8, 0.25, 1) !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.12) !important;
    }

    div.stButton > button:hover {
        transform: translateY(-2px) scale(1.01) !important;
        box-shadow: 0 8px 20px rgba(0, 132, 255, 0.28) !important;
        border-color: #0084ff !important;
    }

    div.stButton > button:active {
        transform: translateY(1px) scale(0.98) !important;
    }

    .price-card {
        background: linear-gradient(135deg, rgba(0, 132, 255, 0.14), rgba(0, 212, 255, 0.06));
        border-left: 5px solid #0084ff;
        padding: 16px 20px;
        border-radius: 14px;
        margin: 12px 0 18px 0;
        animation: fadeSlideUp 0.4s ease-out, pulseGlow 3s infinite ease-in-out;
        transition: transform 0.3s ease;
    }

    .price-card:hover {
        transform: scale(1.01);
    }

    .price-title {
        font-size: 0.9rem;
        opacity: 0.8;
        margin-bottom: 4px;
    }

    .price-value {
        font-size: 1.65rem;
        font-weight: 800;
        color: #0084ff;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 10px 10px 0 0;
        padding: 10px 18px;
        transition: all 0.25s ease;
    }

    .stTabs [data-baseweb="tab"]:hover {
        background-color: rgba(0, 132, 255, 0.08);
        transform: translateY(-1px);
    }

    [data-testid="stDataFrame"], [data-testid="stTable"], [data-testid="stDataEditor"] {
        animation: fadeSlideUp 0.5s cubic-bezier(0.22, 1, 0.36, 1);
        border-radius: 12px;
        overflow: hidden;
    }

    [data-testid="stSidebar"] .stCheckbox {
        transition: transform 0.18s ease, padding-left 0.18s ease;
    }

    [data-testid="stSidebar"] .stCheckbox:hover {
        transform: translateX(4px);
    }
</style>
""", unsafe_allow_html=True)

# Propojení s Google Sheets
conn = st.connection("gsheets", type=GSheetsConnection)

# --- NAČÍTÁNÍ DAT ---
def nacti_data():
    try:
        df = conn.read(ttl=0)
        return df.dropna(how="all").reset_index(drop=True)
    except:
        return pd.DataFrame(columns=["Datum", "Auto", "Celkova_Cena", "Pocet_Lidi", "Cena_na_osobu", "Jmena"])

# --- SEZNAM LIDÍ ---
SEZNAM_LIDI = ["Ondra", "Jonáš", "Vojta", "Míček", "Pinďa", "Kevin", "Lucka", "Marie"]

st.title("🚐 Evidence jízd")

# --- BOČNÍ PANEL ---
with st.sidebar:
    st.header("Nová jízda")
    auto = st.selectbox("Auto:", ["Auto Ondra", "Auto Jonáš"])
    datum = st.date_input("Datum:", datetime.now())
    cena_celkem = st.number_input("Cena celkem (Kč):", min_value=0, value=2500)
    
    st.write("**Kdo jel?**")
    vybrani_lidi = [osoba for osoba in SEZNAM_LIDI if st.checkbox(osoba, key=f"n_{osoba}")]

# --- HLAVNÍ ČÁST - ZÁPIS ---
if vybrani_lidi:
    pocet = len(vybrani_lidi)
    cena_os = round(cena_celkem / pocet, 2)
    
    st.markdown(f"""
    <div class="price-card">
        <div class="price-title">🚗 {auto} • {pocet} os. ({", ".join(vybrani_lidi)})</div>
        <div class="price-value">{cena_os} Kč / osoba</div>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("✅ ULOŽIT JÍZDU DO TABULKY", use_container_width=True):
        df_stare = nacti_data()
        novy_radek = pd.DataFrame([{
            "Datum": str(datum),
            "Auto": auto,
            "Celkova_Cena": cena_celkem,
            "Pocet_Lidi": pocet,
            "Cena_na_osobu": cena_os,
            "Jmena": ", ".join(vybrani_lidi)
        }])
        df_vse = pd.concat([df_stare, novy_radek], ignore_index=True)
        conn.update(data=df_vse)
        st.toast("Jízda úspěšně zapsána do tabulky!", icon="✅")
        st.balloons()
        st.rerun()

# --- HISTORIE A VYÚČTOVÁNÍ ---
st.divider()
hist = nacti_data()

if not hist.empty:
    tab1, tab2 = st.tabs(["📋 Seznam jízd", "💰 Vyúčtování"])
    
    with tab1:
        st.dataframe(hist, use_container_width=True)
        
        st.write("### 🗑️ Smazání konkrétní jízdy")
        # Vytvoříme přehledný popis pro každou jízdu, aby bylo hned jasné, co mažete
        moznosti_smazani = {
            idx: f"#{idx} | {row['Datum']} | {row['Auto']} | {row['Celkova_Cena']} Kč ({row['Jmena']})"
            for idx, row in hist.iterrows()
        }
        
        vybrany_index = st.selectbox(
            "Vyber jízdu ke smazání:",
            options=list(moznosti_smazani.keys()),
            format_func=lambda x: moznosti_smazani[x],
            index=len(moznosti_smazani) - 1  # Výchozí je nejnovější jízda
        )
        
        if st.button("🗑️ Smazat vybranou jízdu", use_container_width=True):
            upravena_hist = hist.drop(index=vybrany_index).reset_index(drop=True)
            conn.update(data=upravena_hist)
            st.toast(f"Jízda #{vybrany_index} byla smazána.", icon="🗑️")
            st.rerun()
            
    with tab2:
        st.subheader("Vyber jízdy k proplacení")
        hist['Datum'] = pd.to_datetime(hist['Datum']).dt.date
        
        col_d1, col_d2 = st.columns(2)
        with col_d1:
            d_od = st.date_input("Od:", hist['Datum'].min())
        with col_d2:
            d_do = st.date_input("Do:", hist['Datum'].max())
        
        mask = (hist['Datum'] >= d_od) & (hist['Datum'] <= d_do)
        filtrovana_data = hist.loc[mask].copy()
        
        if "vybrat_vse_stav" not in st.session_state:
            st.session_state.vybrat_vse_stav = True
        if "editor_verze" not in st.session_state:
            st.session_state.editor_verze = 0
            
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("☑️ Vybrat vše", use_container_width=True):
                st.session_state.vybrat_vse_stav = True
                st.session_state.editor_verze += 1
                st.rerun()
        with col_btn2:
            if st.button("⬜ Zrušit výběr", use_container_width=True):
                st.session_state.vybrat_vse_stav = False
                st.session_state.editor_verze += 1
                st.rerun()
        
        filtrovana_data.insert(0, "Vybrat", st.session_state.vybrat_vse_stav)
        
        editovana_data = st.data_editor(
            filtrovana_data,
            hide_index=True,
            use_container_width=True,
            disabled=["Datum", "Auto", "Celkova_Cena", "Pocet_Lidi", "Cena_na_osobu", "Jmena"],
            key=f"editor_{st.session_state.editor_verze}"
        )
        vyber = editovana_data[editovana_data["Vybrat"] == True]
        
        if not vyber.empty:
            seznam = []
            for _, r in vyber.iterrows():
                for clovek in str(r["Jmena"]).split(", "):
                    if clovek:
                        seznam.append({"Jméno": clovek, "Částka": r["Cena_na_osobu"]})
            
            st.write("### Celkem k vybrání:")
            souhrn = pd.DataFrame(seznam).groupby("Jméno")["Částka"].sum().reset_index()
            souhrn = souhrn.sort_values(by="Částka", ascending=False)
            st.table(souhrn.style.format({"Částka": "{:.2f} Kč"}))
        else:
            st.info("Žádná jízda není vybrána.")