import streamlit as st
import pandas as pd

st.set_page_config(page_title="Rechnungswesen Übung 3", layout="wide")

st.title("📊 Rechnungswesen Übung 3: Prozesskostenrechnung")

# Global container for calculated rates
if 'abc_rates' not in st.session_state:
    st.session_state['abc_rates'] = {}

# --------------------------------------------------------------------------------
# PART A: RATES
# --------------------------------------------------------------------------------
st.header("Aufgabe 5a: Ermittlung der Prozesskostensätze")

st.markdown("##### 1. Dateneingabe (Prozessdaten)")

# Defaults from Original Table (Image/PDF)
# Note: Process 3 Quantity corrected to 600 (was 60 in previous typo)
data_procs = {
    "Nr.": [1, 2, 3, 4, 5, 6, 7, 8, 9],
    "Hierarchieebene": [
        "stückbezogene Prozesse", "stückbezogene Prozesse",
        "losgrößenbezogene Prozesse", "losgrößenbezogene Prozesse", "losgrößenbezogene Prozesse",
        "produktbezogene Prozesse", "produktbezogene Prozesse",
        "unternehmensbezogene Prozesse", "unternehmensbezogene Prozesse"
    ],
    "Prozessbezeichnung": [
        "Fertigungsprozess", "Montageprozess",
        "Material beschaffen", "Fertigungsauftrag planen", "Fertigungsauftrag abwickeln",
        "konstruktive Änderungen durchführen", "Grundvarianten verwalten",
        "Kunden betreuen", "Personal betreuen"
    ],
    "Menge Plan": [20000.0, 7500.0, 600.0, 75.0, 55.0, 75.0, 10.0, 60.0, 100.0],
    "Bezugsgrößen-Bezeichnung": [
        "Maschinenzeit in Minuten", "Arbeitszeit in Minuten",
        "Anzahl Bestellungen", "Anzahl Fertigungslose", "Anzahl Fertigungsaufträge",
        "Konstruktionszeit in Stunden", "Anzahl Grundvarianten",
        "Anzahl Kunden", "Anzahl Mitarbeiter"
    ],
    "Kostenpool (€)": [49000.0, 26250.0, 8400.0, 14250.0, 8250.0, 5250.0, 4600.0, 6000.0, 8500.0]
}

df_procs = pd.DataFrame(data_procs)

# Configure Column Config for better display
force_order = ["Nr.", "Hierarchieebene", "Prozessbezeichnung", "Menge Plan", "Bezugsgrößen-Bezeichnung", "Kostenpool (€)"]
df_input = st.data_editor(
    df_procs[force_order], 
    height=400, 
    column_config={
        "Menge Plan": st.column_config.NumberColumn("Menge", format="%.0f"),
        "Kostenpool (€)": st.column_config.NumberColumn("Prozesskosten (€)", format="%.2f"),
        "Bezugsgrößen-Bezeichnung": st.column_config.TextColumn("Bez. Bezugsgröße"),
        "Prozessbezeichnung": st.column_config.TextColumn("Bezeichnung (Prozess)")
    },
    use_container_width=True
)

# Calculate Rates
df_calc = df_input.copy()
df_calc["Prozesskostensatz (€)"] = df_calc["Kostenpool (€)"] / df_calc["Menge Plan"]

# Store rates for Part B logic
rates_dict = dict(zip(df_calc["Nr."], df_calc["Prozesskostensatz (€)"]))

# Calculate Company Overhead Rate Base
base_company = df_calc[df_calc["Nr."].isin(range(1, 8))]["Kostenpool (€)"].sum()
cost_company = df_calc[df_calc["Nr."].isin([8, 9])]["Kostenpool (€)"].sum()
company_rate_pct = (cost_company / base_company) if base_company > 0 else 0
rates_dict["U_Rate_Pct"] = company_rate_pct


# --- VISUALIZATION 5a ---
st.markdown("### Ergebnistabelle (Vorlage zu Aufgabe 5 a):")

# Explanation / Formula 5a
with st.expander("ℹ️ Formeln & Erklärungen (5a) anzeigen"):
    st.markdown(r"""
    **Allgemeine Formel für den Prozesskostensatz:**
    $$
    PKS_{i} = \frac{\text{Prozesskosten}_{i}}{\text{Prozessmenge}_{i}}
    $$
    
    **Beispiel (Prozess 1 - Fertigung):**
    $$
    PKS_{1} = \frac{49.000 \, €}{20.000 \, \text{min}} = 2,45 \, €/\text{min}
    $$
    
    **Zuschlagssatz für Unternehmensprozesse (Nr. 8 & 9):**
    Da diese Prozesse keine direkte Bezugsgröße am Produkt haben, werden sie als Zuschlag auf die Summe der Kosten der Prozesse 1-7 verrechnet.
    $$
    Zuschlagssatz = \frac{\sum \text{Kosten}_{Unternehmen} \text{ (Nr. 8+9)}}{\sum \text{Kosten}_{Prozesse 1-7}}
    $$
    $$
    Zuschlagssatz = \frac{6.000 + 8.500}{49.000 + 26.250 + 8.400 + 14.250 + 8.250 + 5.250 + 4.600} = \frac{14.500}{116.000} = 12,50 \%
    $$
    """)

# Create Display DF strictly formatted as strings
display_rows = []

# Helper to format rows
def add_row(nr, name, qty, cost, rate):
    return {
        "Nr.": str(nr),
        "Prozessbezeichnung": str(name),
        "Prozessbezugsgrößenmenge": f"{qty:,.0f}" if isinstance(qty, (int, float)) else str(qty),
        "Prozesskosten (Kostenpool)": f"{cost:,.0f}" if isinstance(cost, (int, float)) else str(cost),
        "Prozesskostensatz": f"{rate:,.2f}" if isinstance(rate, (int, float)) else str(rate)
    }
    
def add_header(text):
    return {
        "Nr.": "",
        "Prozessbezeichnung": f"**{text}**",
        "Prozessbezugsgrößenmenge": "",
        "Prozesskosten (Kostenpool)": "",
        "Prozesskostensatz": ""
    }

# Ebene 1
display_rows.append(add_header("Ebene 1: stückbezogene Prozesse:"))
for i in [0, 1]:
    row = df_calc.iloc[i]
    display_rows.append(add_row(row["Nr."], row["Prozessbezeichnung"], row["Menge Plan"], row["Kostenpool (€)"], row["Prozesskostensatz (€)"]))
    
# Ebene 2
display_rows.append(add_header("Ebene 2: losgrößenbezogene Prozesse:"))
for i in [2, 3, 4]:
    row = df_calc.iloc[i]
    display_rows.append(add_row(row["Nr."], row["Prozessbezeichnung"], row["Menge Plan"], row["Kostenpool (€)"], row["Prozesskostensatz (€)"]))

# Ebene 3
display_rows.append(add_header("Ebene 3: produktbezogene Prozesse:"))
for i in [5, 6]:
    row = df_calc.iloc[i]
    display_rows.append(add_row(row["Nr."], row["Prozessbezeichnung"], row["Menge Plan"], row["Kostenpool (€)"], row["Prozesskostensatz (€)"]))

# Ebene 4
display_rows.append(add_header("Ebene 4: unternehmensbezogene Prozesse:"))
for i in [7, 8]:
    # Special case handling for 8+9 usually implies no Rate shown in main table or standard rate? 
    # PDF Template shows column "Prozesskostensatz" blank for 8 and 9? Let's check user specific input.
    # The user template (screenshot) shows empty cells for 8/9 rate.
    # But calculation requires them. We calculated them as costs. 
    # For display, we might leave rate empty if it's treated as surcharge.
    # We'll show the cost, but rate empty to match "blank" space in template if needed.
    # Though logically they define the surcharge base. We will just show cost.
    row = df_calc.iloc[i]
    display_rows.append(add_row(row["Nr."], row["Prozessbezeichnung"], row["Menge Plan"], row["Kostenpool (€)"], ""))

df_display_a = pd.DataFrame(display_rows)
st.dataframe(df_display_a, hide_index=True)

st.success(f"**Berechneter Verrechnungssatz für Unternehmensprozesse**: {company_rate_pct * 100:.2f} % (Basis: Summe Kosten 1-7)")


# --------------------------------------------------------------------------------
# PART B: ORDER CALCULATION
# --------------------------------------------------------------------------------
st.markdown("---")
st.header("Aufgabe 5b: Kalkulation eines Auftrags (50 Stück)")

col1, col2 = st.columns(2)
with col1:
    order_qty = st.number_input("Auftragsmenge (Stück)", 50)
    mek_per_unit = st.number_input("Materialeinzelkosten (€/Stück)", 90.0)
    
    # Unit drivers
    t_mach_unit = st.number_input("Maschinenzeit (min/Stück)", 15.0) # Process 1
    t_work_unit = st.number_input("Montagezeit (min/Stück)", 5.0)    # Process 2

with col2:
    # Batch drivers
    n_orders_m1 = st.number_input("Anzahl Bestellungen M1", 4)
    n_orders_m2 = st.number_input("Anzahl Bestellungen M2", 5)
    orders_total = n_orders_m1 + n_orders_m2
    
    n_batches = st.number_input("Anzahl Fertigungslose (Planen)", 5) # Process 4
    n_fa_abwickeln = st.number_input("Anzahl Fertigungsaufträge (Abwickeln)", 1)
    
    # Product drivers
    t_konst = st.number_input("Konstruktionszeit (h) für Auftrag", 10.0)
    n_var = st.number_input("Anzahl Grundvarianten für Auftrag", 2)


# Calc Logic
# 0. MEK
cost_mek_stk = mek_per_unit
cost_mek_tot = mek_per_unit * order_qty

# 1. Unit Level (Fertiung, Montage)
rate_1 = rates_dict.get(1, 0)
cost_1_stk = rate_1 * t_mach_unit
cost_1_tot = cost_1_stk * order_qty

rate_2 = rates_dict.get(2, 0)
cost_2_stk = rate_2 * t_work_unit
cost_2_tot = cost_2_stk * order_qty

# 2. Batch Level (Allocated to 50 units)
rate_3 = rates_dict.get(3, 0)
cost_3_tot = rate_3 * orders_total
cost_3_stk = cost_3_tot / order_qty

rate_4 = rates_dict.get(4, 0)
cost_4_tot = rate_4 * n_batches
cost_4_stk = cost_4_tot / order_qty

rate_5 = rates_dict.get(5, 0)
cost_5_tot = rate_5 * n_fa_abwickeln
cost_5_stk = cost_5_tot / order_qty

# 3. Product Level
rate_6 = rates_dict.get(6, 0)
cost_6_tot = rate_6 * t_konst
cost_6_stk = cost_6_tot / order_qty

rate_7 = rates_dict.get(7, 0)
cost_7_tot = rate_7 * n_var
cost_7_stk = cost_7_tot / order_qty

# Intermediate Sum (Direct Process Costs + MEK)
sum_costs_tot = cost_mek_tot + cost_1_tot + cost_2_tot + cost_3_tot + cost_4_tot + cost_5_tot + cost_6_tot + cost_7_tot
sum_proc_only_tot = cost_1_tot + cost_2_tot + cost_3_tot + cost_4_tot + cost_5_tot + cost_6_tot + cost_7_tot
sum_proc_only_stk = sum_proc_only_tot / order_qty

# 4. Company Level (Surcharge)
c_rate = rates_dict.get("U_Rate_Pct", 0)
cost_company_tot = sum_proc_only_tot * c_rate
cost_company_stk = cost_company_tot / order_qty

total_cost_tot = cost_mek_tot + sum_proc_only_tot + cost_company_tot
total_cost_stk = total_cost_tot / order_qty

st.markdown("### Ergebnistabelle (Vorlage zu Aufgabe 5 b):")

# Explanation / Formula 5b
with st.expander("ℹ️ Formeln & Erklärungen (5b) anzeigen"):
    st.markdown(r"""
    **Allgemeine Logik:**
    Die Prozesskosten werden basierend auf der Inanspruchnahme durch den Auftrag verrechnet.
    
    **1. Stückbezogene Prozesse (lmi):**
    $$
    K_{Position} = PKS \cdot t_{Stück} \cdot \text{Auftragsmenge}
    $$
    *Beispiel Fertigung:* $2,45 \, €/\text{min} \cdot 15 \, \text{min/Stk} \cdot 50 \, \text{Stk} = 1.837,50 \, €$
    
    **2. Losgrößenbezogene Prozesse (lmi):**
    Die Kosten fallen pro Los/Bestellung an und werden auf die 50 Stück verteilt.
    $$
    K_{Position} = PKS \cdot \text{Anzahl Vorgänge (Auftrag)}
    $$
    *Beispiel Material:* $14,00 \, €/\text{Best.} \cdot (4+5) \, \text{Best.} = 126,00 \, €$
    
    **3. Produktbezogene Prozesse (lmi):**
    Kosten fallen für das Produkt allgemein an (einmalig für den Auftrag).
    
    **4. Unternehmensbezogene Prozesse (lmn):**
    Hier wird der Zuschlagssatz (aus 5a) auf die Zwischensumme der Prozesskosten (1-7) angewendet.
    $$
    K_{Unternehmen} = \text{Summe Prozesskosten (1-7)} \cdot 12,5 \%
    $$
    """)

# Build Table Display (Strict String Format)
# Using specific labels from template screenshot

def fmt(val):
    return f"{val:,.2f}" if val is not None else ""
    
res_data = [
    {"Type": "Data", "Label": "MEK", "Stk": cost_mek_stk, "Tot": cost_mek_tot},
    {"Type": "Header", "Label": "**Kosten stückbezogener Prozesse**", "Stk": None, "Tot": None},
    {"Type": "Data", "Label": "(1) Fertigung", "Stk": cost_1_stk, "Tot": cost_1_tot},
    {"Type": "Data", "Label": "(2) Montage", "Stk": cost_2_stk, "Tot": cost_2_tot},
    {"Type": "Header", "Label": "**Kosten losgrößenbezogener Prozesse**", "Stk": None, "Tot": None},
    {"Type": "Data", "Label": "(3) Material beschaffen", "Stk": cost_3_stk, "Tot": cost_3_tot},
    {"Type": "Data", "Label": "(4) Fertigungsauftrag planen", "Stk": cost_4_stk, "Tot": cost_4_tot},
    {"Type": "Data", "Label": "(5) Fertigungsauftrag abwickeln", "Stk": cost_5_stk, "Tot": cost_5_tot},
    {"Type": "Header", "Label": "**Kosten produktbezogener Prozesse**", "Stk": None, "Tot": None},
    {"Type": "Data", "Label": "(6) konstruktive Änderungen durchführen", "Stk": cost_6_stk, "Tot": cost_6_tot},
    {"Type": "Data", "Label": "(7) Grundvarianten verwalten", "Stk": cost_7_stk, "Tot": cost_7_tot},
    {"Type": "Sum", "Label": "**Summe bisherige Prozesskosten**", "Stk": sum_proc_only_stk, "Tot": sum_proc_only_tot},
    {"Type": "Header", "Label": "**Kosten unternehmensbezogener Prozesse**", "Stk": None, "Tot": None},
    {"Type": "Data", "Label": "(8) Kunden betreuen und", "Stk": None, "Tot": None}, # Split label line
    {"Type": "Data", "Label": "(9) Personal betreuen", "Stk": cost_company_stk, "Tot": cost_company_tot}, # Combined value
    {"Type": "Sum", "Label": "**Summe aller Kosten**", "Stk": total_cost_stk, "Tot": total_cost_tot}
]

display_rows_b = []
# Columns matches Template: " " (Label), "pro Stück (€/ME)", "Gesamtauftrag (€)"

for row in res_data:
    # Empty cells for headers
    s_val = fmt(row["Stk"]) if row["Stk"] is not None else ""
    t_val = fmt(row["Tot"]) if row["Tot"] is not None else ""
    
    display_rows_b.append({
        " ": row["Label"], # Empty header key for cleanliness
        "pro Stück (€/ME)": s_val,
        "Gesamtauftrag (€)": t_val
    })
    
df_display_b = pd.DataFrame(display_rows_b)
st.dataframe(df_display_b, hide_index=True)


# --------------------------------------------------------------------------------
# PART C: THEORY
# --------------------------------------------------------------------------------
st.markdown("---")
st.header("Aufgabe 5c: Theorie (Horváth)")
st.markdown("""
**Frage**: Welche zusätzlichen Informationen sind notwendig, um eine Prozesskostenrechnung nach HORVÁTH durchzuführen?

**Antwort**:
Die aktuelle Kalkulation (Activity-Based Costing nach Cooper/Kaplan) nutzt eine flache Hierarchie von Aktivitäten.
Der Ansatz von **Horváth & Mayer** (Prozesskostenrechnung im deutschsprachigen Raum) fordert zusätzlich:

1.  **Unterscheidung in Haupt- und Teilprozesse**:
    *   Die gegebenen Prozesse (1-9) müssten als *Teilprozesse* definiert werden.
    *   Diese müssten zu übergeordneten *Hauptprozessen* verdichtet werden (z.B. "Auftragsabwicklung", "Produktentwicklung").
2.  **lmi / Imn - Unterscheidung**:
    *   Aufspaltung der Kosten in **leistungsmengeninduzierte (lmi)** (vom Output abhängig, variabel) und **leistungsmengenneutrale (lmn)** (fixe) Kosten.
    *   Die lmn-Kosten werden per Umlage auf die lmi-Kosten aufgeschlagen, anstatt pauschal verrechnet zu werden.
""")
