import math, re
import streamlit as st
from PIL import Image
import pytesseract

st.set_page_config(page_title="KEVINE PRONO", page_icon="⚽")
st.markdown("""
<style>
.stApp {background:#05080f; color:white;}
h1,h2,h3,p,label {color:white !important;}
.stButton>button {background:#1e7bff; color:white; font-weight:bold; width:100%; height:50px; border-radius:30px; border:none;}
div[data-baseweb="tab-list"] {background:#0d1526; border-radius:14px; padding:6px;}
.carte {background:#0d1526; border:1px solid #1c2a47; border-radius:18px; padding:16px; margin:10px 0;}
.prono {background:#0a1120; border:1px solid #1e7bff; border-radius:14px; padding:12px;}
.pct {color:#00e676; font-weight:bold; font-size:20px;}
.bleu {color:#3d9bff; font-weight:bold;}
.gris {color:#9aa7bd; font-size:13px;}
</style>
""", unsafe_allow_html=True)

if "historique" not in st.session_state: st.session_state.historique = []
if "dernier" not in st.session_state: st.session_state.dernier = None
if "capital" not in st.session_state: st.session_state.capital = 7000
if "palier" not in st.session_state: st.session_state.palier = 1

st.markdown("<h2 style='text-align:center;color:#3d9bff;'>KEVINE ⚽ PRONO</h2>", unsafe_allow_html=True)

onglet1, onglet2, onglet3, onglet4, onglet5 = st.tabs(["🏆 Sports", "📈 Montante", "🛍️ Boutique", "🎟️ Coupon", "🕐 Historique"])

def pois(k, lam):
    return math.exp(-lam) * lam**k / math.factorial(k)

def over(ligne, lam):
    return 1 - sum(pois(k, lam) for k in range(int(ligne)+1))

def calculer(v1, cx, v2):
    brut = [1/v1, 1/cx, 1/v2]
    cible = [b/sum(brut) for b in brut]
    meilleur, erreur_min = None, 999
    total = 4.0
    while total <= 26:
        part = 0.25
        while part <= 0.75:
            a, b = total*part, total*(1-part)
            p1 = px = p2 = 0
            for i in range(25):
                for j in range(25):
                    p = pois(i,a)*pois(j,b)
                    if i > j: p1 += p
                    elif i == j: px += p
                    else: p2 += p
            err = (p1-cible[0])**2 + (px-cible[1])**2 + (p2-cible[2])**2
            if err < erreur_min:
                erreur_min, meilleur = err, (a, b, total)
            part += 0.01
        total += 0.25
    return meilleur

with onglet1:
    st.title("JEUX VIRTUELS · FIFA")
    st.write("Tous les championnats disponibles, mis à jour en direct.")
    championnat = st.selectbox("Championnat", [
        "🌍 FC 26. 5x5 Rush. Superligue",
        "🏴󠁧󠁢󠁥󠁮󠁧󠁿 FC 24. 4x4. Championnat d'Angleterre",
        "🇪🇺 FC 25. 3x3. Ligue de conférence",
        "🏴󠁧󠁢󠁥󠁮󠁧󠁿 FC 26. Championship d'Angleterre",
        "🇪🇺 FC 26. Ligue des champions",
        "🇩🇪 FC 26. Championnat d'Allemagne",
        "🇪🇸 FC 26. Championnat d'Espagne",
        "🇮🇹 FC 26. Championnat d'Italie",
        "🇪🇺 FC 26. Ligue Europa",
        "🌍 FC24. Penalty",
        "🌍 FC25. Penalty",
        "🌍 FC26. Penalty",
    ])
    photo = st.file_uploader("📸 Envoie la capture du match", type=["jpg","jpeg","png"])
    v1_def, x_def, v2_def = 1.616, 8.53, 2.888
    if photo:
        img = Image.open(photo)
        st.image(img, use_container_width=True)
        texte = pytesseract.image_to_string(img)
        cotes = [float(c) for c in re.findall(r"\d+\.\d{2,3}", texte)]
        cotes = [c for c in cotes if 1.01 < c < 30]
        if len(cotes) >= 3:
            v1_def, x_def, v2_def = cotes[-3], cotes[-2], cotes[-1]
            st.success(f"✅ Cotes lues : {v1_def} | {x_def} | {v2_def}")
    eq1 = st.text_input("Équipe 1", "Borussia Monchengladbach")
    eq2 = st.text_input("Équipe 2", "Bâle")
    c1, c2, c3 = st.columns(3)
    v1 = c1.number_input("V1", 1.01, 30.0, float(v1_def))
    cx = c2.number_input("X", 1.01, 30.0, float(x_def))
    v2 = c3.number_input("V2", 1.01, 30.0, float(v2_def))

    if st.button("🚀 VOIR LES PRONOSTICS"):
        a, b, t = calculer(v1, cx, v2)
        candidats = []
        for ligne in [3.5,4.5,5.5,6.5,7.5,8.5,9.5,10.5,12.5,13.5,14.5,15.5,16.5,17.5]:
            p = over(ligne, t)
            candidats.append((f"Plus de {ligne} buts", p))
            candidats.append((f"Moins de {ligne} buts", 1-p))
        for nom, lam in [(eq1, a), (eq2, b)]:
            for ligne in [1.5,2.5,3.5,4.5,5.5,6.5,7.5]:
                p = over(ligne, lam)
                candidats.append((f"{nom} : plus de {ligne} buts", p))
                candidats.append((f"{nom} : moins de {ligne} buts", 1-p))
        bons = sorted([c for c in candidats if 0.55 <= c[1] <= 0.90], key=lambda c: c[1], reverse=True)
        p1, p2 = bons[0], bons[1]
        st.session_state.dernier = (championnat, eq1, eq2, v1, cx, v2, p1, p2, a, b)
        st.session_state.historique.append(f"{eq1} vs {eq2} : {p1[0]} ({p1[1]*100:.0f}%)")

    if st.session_state.dernier:
        champ, e1, e2, o1, ox, o2, p1, p2, a, b = st.session_state.dernier
        st.markdown(f"""
        <div class="carte">
        <div class="gris">{champ}</div>
        <h3 style="text-align:center;">{e1} &nbsp; VS &nbsp; {e2}</h3>
        <p style="text-align:center;">V1 <b>{o1}</b> &nbsp;|&nbsp; X <b>{ox}</b> &nbsp;|&nbsp; V2 <b>{o2}</b></p>
        </div>
        """, unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f'<div class="prono"><span class="bleu">Pronostic 1</span><br>{p1[0]}<br><span class="pct">{p1[1]*100:.0f}%</span><br><span class="gris">Cote estimée {1/p1[1]:.2f}</span></div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div class="prono"><span class="bleu">Pronostic 2</span><br>{p2[0]}<br><span class="pct">{p2[1]*100:.0f}%</span><br><span class="gris">Cote estimée {1/p2[1]:.2f}</span></div>', unsafe_allow_html=True)
        st.write(f"{e1} : {a:.2f} buts attendus · {e2} : {b:.2f} buts attendus.")

with onglet2:
    st.title("MONTANTE")
    st.write(f"Palier {st.session_state.palier}/5 · Capital : **{st.session_state.capital} F**")
    if st.session_state.dernier:
        champ, e1, e2, o1, ox, o2, p1, p2, a, b = st.session_state.dernier
        st.success(f"{p1[0]} · Probabilité estimée {p1[1]*100:.0f}% · mise {st.session_state.capital} F · cote {1/p1[1]:.2f}")
    else:
        st.write("Fais d'abord un pronostic dans l'onglet Sports.")
    g, p = st.columns(2)
    if g.button("✅ Gagné"):
        if st.session_state.dernier:
            st.session_state.capital = int(st.session_state.capital / st.session_state.dernier[6][1])
            st.session_state.palier += 1
            st.rerun()
    if p.button("❌ Perdu"):
        st.session_state.capital = 7000
        st.session_state.palier = 1
        st.rerun()
    if st.button("Ré
initialiser la montante"):
        st.session_state.capital = 7000
        st.session_state.palier = 1
        st.rerun()

with onglet3:
    st.title("BOUTIQUE")
    st.write("Abonnements VIP · tous les pronostics débloqués")
    for nom, duree, prix in [("Pass 2 semaines", "14 jours", "10 000 F"), ("Pass 1 mois", "1 mois calendaire", "15 000 F"), ("Pass 1 an", "1 an calendaire", "50 000 F")]:
        st.markdown(f'<div class="carte"><h3>{nom}</h3><div class="gris">{duree}</div>✅ Tous les pronostics et championnats<br>✅ Montante illimitée<br>✅ Coupons du jour<br><h2>{prix}</h2></div>', unsafe_allow_html=True)
        st.button("CHOISIR", key=nom)

with onglet4:
    st.title("CENTRE DE COUPON")
    if st.session_state.dernier:
        champ, e1, e2, o1, ox, o2, p1, p2, a, b = st.session_state.dernier
        st.markdown(f'<div class="carte"><span class="bleu">SÉLECTION KEVINE PRONO</span><h3>{e1} vs {e2}</h3>{p1[0]} · <span class="pct">{p1[1]*100:.0f}%</span></div>', unsafe_allow_html=True)
    else:
        st.write("Aucun coupon pour le moment. Fais un pronostic dans Sports.")

with onglet5:
    st.title("HISTORIQUE")
    if st.session_state.historique:
        for ligne in reversed(st.session_state.historique):
            st.markdown(f'<div class="carte">{ligne}</div>', unsafe_allow_html=True)
    else:
        st.write("Aucun pronostic pour le moment.")

st.caption("18+ · Les pronostics sont des estimations statistiques. Aucun gain n'est garanti. Jouez avec modération.")
