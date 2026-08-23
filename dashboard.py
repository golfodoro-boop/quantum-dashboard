cat << 'EOF' > dashboard.py
import streamlit as st
import json
import os

# Configurazione della pagina
st.set_page_config(
    page_title="Quantum Betting Suite - Control Center",
    page_icon="🛡️",
    layout="wide"
)

CONFIG_FILE = "cassa_centrale.json"

def load_state():
    if not os.path.exists(CONFIG_FILE):
        # Stato iniziale di default se il file non esiste
        default_data = {
            "bankroll_attuale": 500.0,
            "picco_massimo": 500.0,
            "panic_switch_attivo": False,
            "rischio_kelly_multiplier": 0.5,
            "operazioni_aperte": {}
        }
        with open(CONFIG_FILE, "w") as f:
            json.dump(default_data, f, indent=4)
        return default_data
    
    try:
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return {}

def save_state(data):
    with open(CONFIG_FILE, "w") as f:
        json.dump(data, f, indent=4)

state = load_state()

# --- INTESTAZIONE PLANCIA ---
st.title("🛡️ Quantum Betting Suite — Control Center")
st.markdown("Pannello di controllo unificato per la gestione dei bot (Banco & Cecchino Gol) su VPS.")
st.divider()

# --- METRICHE PRINCIPALI ---
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="💰 Bankroll Condiviso", 
        value=f"{state.get('bankroll_attuale', 500.0):.2f} €",
        delta=f"{state.get('bankroll_attuale', 500.0) - 500.0:.2f} € vs Inizio"
    )

with col2:
    st.metric(
        label="📈 Peak Massimo Cassa", 
        value=f"{state.get('picco_massimo', 500.0):.2f} €"
    )

with col3:
    status_panic = "🔴 ATTIVO (Bloccato)" if state.get('panic_switch_attivo', False) else "🟢 SICURO (Operativo)"
    st.metric(label="🚨 Stato Panic Switch", value=status_panic)

with col4:
    st.metric(label="🤖 Moduli Collegati", value="2 / 2 Attivi")

st.divider()

# --- PANNELLO DI CONTROLLO ESTERNO (COMANDI RAPIDI) ---
st.subheader("🎛️ Pannello di Controllo Esterno")
col_cmd1, col_cmd2 = st.columns(2)

with col_cmd1:
    st.markdown("### ⚙️ Gestione Rischio & Capitale")
    nuovo_bankroll = st.number_input(
        "Forza / Modifica Bankroll Totale (€)", 
        min_value=0.0, 
        max_value=50000.0, 
        value=float(state.get('bankroll_attuale', 500.0)),
        step=10.0
    )
    if st.button("Aggiorna Bankroll sul Server"):
        state['bankroll_attuale'] = nuovo_bankroll
        if nuovo_bankroll > state['picco_massimo']:
            state['picco_massimo'] = nuovo_bankroll
        save_state(state)
        st.success("Bankroll aggiornato con successo per entrambi i bot!")
        st.rerun()

with col_cmd2:
    st.markdown("### 🛑 Interruttori di Emergenza")
    current_panic = state.get('panic_switch_attivo', False)
    
    if current_panic:
        if st.button("🔓 Sblocca e Riattiva i Bot (Disattiva Panic Switch)", type="primary"):
            state['panic_switch_attivo'] = False
            save_state(state)
            st.success("Sblocco effettuato. I bot possono riprendere a operare.")
            st.rerun()
    else:
        if st.button("🚨 ATTIVA EMERGENZA (Spegni Subito i Bot)", type="secondary"):
            state['panic_switch_attivo'] = True
            save_state(state)
            st.error("Panic Switch attivato manualmente dall'esterno! I bot si fermeranno.")
            st.rerun()

st.divider()

# --- STATO OPERAZIONI IN CORSO ---
st.subheader("📊 Operazioni e Match in Corso (Sincronizzati)")
operazioni = state.get("operazioni_aperte", {})

if not operazioni:
    st.info("Nessuna operazione attiva al momento. I bot stanno scandagliando il mercato in attesa di valore.")
else:
    # Mostriamo i dati in tabella
    table_data = []
    for match_id, info in operazioni.items():
        table_data.append({
            "Match": match_id,
            "Bot Assegnato": info.get("bot", "N/D"),
            "Mercato": info.get("mercato", "N/D"),
            "Esposizione / Fiches": f"{info.get('esposizione', 0.0)} €"
        })
    st.table(table_data)

# Aggiornamento automatico della pagina per visualizzare i dati live
if st.button("🔄 Aggiorna Dati da VPS"):
    st.rerun()
EOF
