import math, re
import streamlit as st
from PIL import Image
import pytesseract

st.set_page_config(page_title="FIFA 3x3 Bot Pro", page_icon="⚽")
st.markdown("""
<style>
.stApp {background:#0b1220; color:white;}
h1,h2,h3,p,label {color:white !important;}
.stButton>button {background:#00c853; color:white; font-weight:bold; width:100%; height:50px; border-radius:12px;}
div[data-testid="stMetric"] {background:#16213a; padding:12px; border-radius:12px;}
</style>
""", unsafe_allow_html=True)

st.title("⚽ FIFA 3x3 BOT PRO")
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

def pois(k, lam):
    return math.exp(-lam) * lam**k / math.factorial(k)

def over(ligne, lam):
    return 1 - sum(pois(k, lam) for k in range(int(ligne)+1))

def meilleurs(candidats, nombre=2):
    bons = [c for c in candidats if 0.60 <= c[1] <= 0.92]
    return sorted(bons, key=lambda c: c[1], reverse=True)[:nombre]

def afficher(titre, candidats):
    choix = meilleurs(candidats)
    if choix:
        st.subheader(titre)
        for nom, p in choix:
            st.write(f"✅ **{nom}** : {p*100:.1f}%")

if st.button("🚀 CALCULER"):
    brut = [1/v1, 1/cx, 1/v2]
    cible = [b/sum(brut) for b in brut]
    meilleur, erreur_min = None, 999
    total = 6.0
    while total <= 26:
        part = 0.30
        while part <= 0.70:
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
    a, b, t = meilleur
    a1, b1, a2, b2 = a*0.48, b*0.48, a*0.52, b*0.52

    st.subheader(f"📊 {eq1} vs {eq2}")
    m1, m2, m3 = st.columns(3)
    m1.metric("Buts 1MT", f"{a1+b1:.1f}")
    m2.metric("Buts 2MT", f"{a2+b2:.1f}")
    m3.metric("Buts Match", f"{t:.1f}")

    def totaux(nom, lam, lignes):
        liste = []
        for ligne in lignes:
            p = over(ligne, lam)
            liste.append((f"{nom} Plus de {ligne}", p))
            liste.append((f"{nom} Moins de {ligne}", 1-p))
        return liste

    categories = [
        ("⏱️ Mi-temps", totaux("1MT", a1+b1, [5.5,6.5,7.5,8.5,9.5]) + totaux("2MT", a2+b2, [5.5,6.5,7.5,8.5,9.5])),
        ("🏆 Total du match", totaux("Match", t, [12.5,13.5,14.5,15.5,16.5,17.5,18.5,19.5])),
        ("🥅 Les 2 équipes marquent", [
            ("BTTS 1MT Oui", (1-math.exp(-a1))*(1-math.exp(-b1))),
            ("BTTS 2MT Oui", (1-math.exp(-a2))*(1-math.exp(-b2))),
            ("BTTS Match Oui", (1-math.exp(-a))*(1-math.exp(-b))),
        ]),
        (f"🔵 {eq1}", totaux(eq1, a, [5.5,6.5,7.5,8.5,9.5])),
        (f"🔴 {eq2}", totaux(eq2, b, [5.5,6.5,7.5,8.5,9.5])),
    ]

    tous = []
    for titre, candidats in categories:
        tous += meilleurs(candidats)
    st.subheader("⭐ LES 3 MEILLEURS PARIS")
    for nom, p in sorted(tous, key=lambda c: c[1], reverse=True)[:3]:
        st.success(f"⭐ {nom} : {p*100:.1f}%")

    for titre, candidats in categories:
        afficher(titre, candidats)

    st.subheader("🎯 Scores exacts 1MT")
    scores = sorted([(pois(i,a1)*pois(j,b1), i, j) for i in range(12) for j in range(12)], reverse=True)
    for p, i, j in scores[:3]:
        st.write(f"✅ **{i} - {j}** : {p*100:.1f}%")
