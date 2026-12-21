import math
import streamlit as st

st.set_page_config(
    page_title="JEUX VIRTUELS · FIFA 3x3 Bot",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ==========================================
# STYLE SOMBRE INSPIRÉ DE LA CAPTURE D'ÉCRAN
# ==========================================
st.markdown(
    """
    <style>
        .stApp {
            background-color: #090d16;
            color: #f1f5f9;
            font-family: 'Inter', system-ui, -apple-system, sans-serif;
        }
        .top-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 12px 16px;
            background: #0f172a;
            border-bottom: 1px solid #1e293b;
            border-radius: 12px;
            margin-bottom: 18px;
        }
        .brand-title {
            font-weight: 800;
            letter-spacing: 0.5px;
            color: #38bdf8;
            font-size: 1.05rem;
        }
        .hero-box {
            padding: 6px 4px 14px 4px;
        }
        .hero-title {
            font-size: 1.55rem;
            font-weight: 900;
            letter-spacing: 0.4px;
            color: #ffffff;
            margin: 0;
        }
        .hero-sub {
            color: #94a3b8;
            font-size: 0.9rem;
            margin-top: 4px;
        }
        .pill-btn {
            display: inline-block;
            background: #131c2e;
            border: 1px solid #25334d;
            color: #e2e8f0;
            padding: 8px 18px;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 600;
            margin: 8px 0 14px 0;
        }
        .meta-count {
            color: #64748b;
            font-size: 0.82rem;
            margin-bottom: 10px;
        }
        .league-card {
            background: #131b2b;
            border: 1px solid #1f2b42;
            border-radius: 14px;
            padding: 14px 16px;
            margin-bottom: 10px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .league-name {
            font-weight: 700;
            font-size: 0.98rem;
            color: #f8fafc;
        }
        .league-sub {
            font-size: 0.78rem;
            color: #94a3b8;
            margin-top: 3px;
        }
        .badge-num {
            background: #172554;
            color: #60a5fa;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 8px;
            font-size: 0.85rem;
            margin-right: 10px;
        }
        .arrow-icon {
            color: #94a3b8;
            font-size: 1rem;
            font-weight: bold;
        }
        .bottom-nav {
            margin-top: 28px;
            background: #0d1424;
            border-top: 1px solid #1e293b;
            border-radius: 14px;
            padding: 10px 8px;
            display: flex;
            justify-content: space-around;
            font-size: 0.75rem;
            color: #94a3b8;
        }
        .nav-active {
            color: #38bdf8;
            font-weight: 700;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# DONNÉES DE RÉFÉRENCE DES CAPTURES (1MT & 2MT)
# ==========================================
ODDS_1MT_BTTS = {
    2: (1.125, 4.59),
    3: (1.775, 2.025),
    4: (3.51, 1.27),
}

ODDS_1MT_TOTAL = {
    5.5: (1.23, 3.74),
    6.5: (1.544, 2.405),
    7.5: (2.088, 1.744),
    8.5: (2.992, 1.37),
    9.5: (4.64, 1.155),
}

ODDS_2MT_TOTAL = {
    5.5: (1.20, 4.06),
    6.5: (1.485, 2.565),
    7.5: (1.99, 1.855),
    8.5: (2.775, 1.42),
    9.5: (4.22, 1.184),
}


def poisson_pmf(k: int, lam: float) -> float:
    return (math.exp(-lam) * (lam ** k)) / math.factorial(k)


def implied_prob_pair(odd_a: float, odd_b: float) -> tuple[float, float]:
    raw_a = 1.0 / odd_a
    raw_b = 1.0 / odd_b
    total = raw_a + raw_b
    return raw_a / total, raw_b / total


def compute_1mt_metrics(force_1: float, force_2: float, pace_factor: float = 1.0) -> dict:
    """
    Calcule les métriques de 1ère période (1MT) pour un match FIFA 3x3 :
    - Probabilité principale (%)
    - V1 (%)
    - Score exact 1MT
    - Marge -0,1 et +0,1
    - (7.5) Plus 1MT et (7.5) Moins 1MT
    """
    _, p_over_75_1mt = implied_prob_pair(ODDS_1MT_TOTAL[7.5][1], ODDS_1MT_TOTAL[7.5][0])
    p_over_75_1mt, _ = implied_prob_pair(*ODDS_1MT_TOTAL[7.5])
    p_over_75_2mt, _ = implied_prob_pair(*ODDS_2MT_TOTAL[7.5])

    # Rythme global ajusté par la 2MT et la force des deux équipes
    rythme_ajustement = 0.88 + 0.12 * (p_over_75_2mt / 0.5)
    base_total_1mt = (6.6 + 1.4 * (p_over_75_1mt - 0.5)) * rythme_ajustement * pace_factor

    ratio_1 = force_1 / (force_1 + force_2)
    lam1 = max(1.2, min(6.5, base_total_1mt * ratio_1))
    lam2 = max(1.2, min(6.5, base_total_1mt * (1.0 - ratio_1)))

    max_goals = 9
    probs_1 = [poisson_pmf(i, lam1) for i in range(max_goals + 1)]
    probs_2 = [poisson_pmf(j, lam2) for j in range(max_goals + 1)]

    prob_v1 = 0.0
    prob_over_75 = 0.0
    best_score = (3, 3)
    best_score_prob = -1.0

    for i in range(max_goals + 1):
        for j in range(max_goals + 1):
            p_ij = probs_1[i] * probs_2[j]
            if i > j:
                prob_v1 += p_ij
            if (i + j) > 7.5:
                prob_over_75 += p_ij
            if p_ij > best_score_prob:
                best_score_prob = p_ij
                best_score = (i, j)

    prob_under_75 = max(0.0, 1.0 - prob_over_75)
    prob_principale = max(prob_v1, prob_over_75, prob_under_75)

    marge_moins_01 = max(0.05, round(prob_principale - 0.10, 3))
    marge_plus_01 = min(0.99, round(prob_principale + 0.10, 3))

    return {
        "probabilite_pct": round(prob_principale * 100, 1),
        "v1_pct": round(prob_v1 * 100, 1),
        "score_exact_1mt": f"{best_score[0]}-{best_score[1]}",
        "marge_moins_01": f"{marge_moins_01 * 100:.1f}% (-0,1)",
        "marge_plus_01": f"{marge_plus_01 * 100:.1f}% (+0,1)",
        "plus_75_1mt_pct": round(prob_over_75 * 100, 1),
        "moins_75_1mt_pct": round(prob_under_75 * 100, 1),
        "lam_1mt": round(lam1 + lam2, 2),
    }


DEFAULT_MATCHES_3X3 = [
    ("Real Madrid (3x3)", "Manchester City (3x3)", 1.14, 1.02, 1.03),
    ("PSG (3x3)", "Bayern Munich (3x3)", 1.08, 1.05, 1.00),
    ("Liverpool (3x3)", "Inter Milan (3x3)", 1.03, 1.07, 0.98),
    ("Arsenal (3x3)", "FC Barcelone (3x3)", 1.11, 1.04, 1.02),
    ("Atletico Madrid (3x3)", "Dortmund (3x3)", 0.98, 1.06, 0.96),
]

PROMPT_TEMPLATE = """Tu es un expert en analyse statistique FIFA 3x3.
À partir des cotes de 1ère mi-temps (Chaque équipe marque 2+/3+/4+, Total 1MT 5.5 à 9.5) et du rythme Total 2MT (5.5 à 9.5), génère une liste de matchs FIFA 3x3 et calcule UNIQUEMENT les résultats de la 1ÈRE PÉRIODE :
- Match FIFA 3x3
- Probabilité (%)
- V1 (%)
- Score exact (1MT)
- Marge -0,1 et Marge +0,1
- (7.5) Plus (1MT) (%)
- (7.5) Moins (1MT) (%)
Présente les résultats dans un tableau clair suivi d'une courte synthèse actionnable."""

# ==========================================
# INTERFACE D'ACCUEIL (STYLE CAPTURE)
# ==========================================
st.markdown(
    """
    <div class="top-header">
        <div>☰ &nbsp;&nbsp; <span class="brand-title">⚽ TAVO PRONOS · 3x3 BOT</span></div>
        <div>🛡️ &nbsp; 🌙</div>
    </div>
    <div class="hero-box">
        <p class="hero-title">JEUX VIRTUELS · FIFA</p>
        <p class="hero-sub">Tous les championnats disponibles, mis à jour en direct · Focus 1ère période.</p>
        <div class="pill-btn">⚽ Football réel · Mode 3x3 Actif</div>
        <div class="meta-count">20 championnats · 101 matchs · Analyse 1ère mi-temps (1MT)</div>
    </div>
    """,
    unsafe_allow_html=True,
)

leagues = [
    ("FC 25. 3x3. Ligue de conférence", "FIFA · 1 en direct (Cible principale)", "5", "↗"),
    ("FC 26. 5x5 Rush. Superligue", "FIFA · 2 en direct (Référence rythme)", "4", "↗"),
    ("FC 24. 4x4. Championnat d'Angleterre", "FIFA · 1 en direct (Comparatif)", "4", "↗"),
    ("FC 26. Championship d'Angleterre", "FIFA · En direct", "5", "↗"),
]

for title, sub, badge, arrow in leagues:
    st.markdown(
        f"""
        <div class="league-card">
            <div>
                <div class="league-name">{title}</div>
                <div class="league-sub">{sub}</div>
            </div>
            <div style="display:flex;align-items:center;">
                <span class="badge-num">{badge}</span>
                <span class="arrow-icon">{arrow}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("---")
st.subheader("📊 Liste des matchs FIFA 3x3 — Résultats 1ère période (1MT)")

col_btn1, col_btn2 = st.columns([1, 2])
with col_btn1:
    pace_multiplier = st.slider("Ajustement rythme 1MT", 0.85, 1.15, 1.00, 0.01)

rows = []
for eq1, eq2, f1, f2, pace in DEFAULT_MATCHES_3X3:
    res = compute_1mt_metrics(f1, f2, pace_factor=pace * pace_multiplier)
    rows.append(
        {
            "Match FIFA 3x3": f"{eq1} vs {eq2}",
            "Probabilité (%)": f"{res['probabilite_pct']}%",
            "V1": f"{res['v1_pct']}%",
            "Score exact (1MT)": res["score_exact_1mt"],
            "Marge -0,1": res["marge_moins_01"],
            "Marge +0,1": res["marge_plus_01"],
            "(7.5) Plus (1MT)": f"{res['plus_75_1mt_pct']}%",
            "(7.5) Moins (1MT)": f"{res['moins_75_1mt_pct']}%",
        }
    )

st.dataframe(rows, use_container_width=True, hide_index=True)

with st.expander("📋 Voir le prompt intégré au bot"):
    st.code(PROMPT_TEMPLATE, language="text")

st.markdown(
    """
    <div class="bottom-nav">
        <span class="nav-active">🏆 Sports</span>
        <span>⚽ Football</span>
        <span>📈 Montante</span>
        <span>🛍️ Boutique</span>
        <span>🎟️ Coupon</span>
        <span>🕒 Historique</span>
        <span>🧭 Menu</span>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("---")
st.subheader("🧮 Calcule ton match")
eq1 = st.text_input("Équipe 1", "Real Madrid (3x3)")
eq2 = st.text_input("Équipe 2", "Manchester City (3x3)")
if st.button("Calculer"):
    res = compute_1mt_metrics(1.0, 1.0)
    st.write(f"**{eq1} vs {eq2}**")
    st.write(f"Probabilité : {res['probabilite_pct']}%")
    st.write(f"V1 : {res['v1_pct']}%")
    st.write(f"Score exact 1MT : {res['score_exact_1mt']}")
    st.write(f"(7.5) Plus 1MT : {res['plus_75_1mt_pct']}%")
    st.write(f"(7.5) Moins 1MT : {res['moins_75_1mt_pct']}%")
