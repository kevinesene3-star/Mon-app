import math
import streamlit as st

st.set_page_config(page_title="FIFA 3x3 Bot Pro", page_icon="⚽", layout="centered")
st.markdown("""
<style>
.stApp {background:#0b1220; color:white;}
h1,h2,h3,p,label {color:white !important;}
.stButton>button {background:#00c853; color:white; font-weight:bold; width:100%; height:50px; border-radius:12px;}
div[data-testid="stMetric"] {background:#16213a; padding:12px; border-radius:12px;}
</style>
""", unsafe_allow_html=True)

st.title("⚽ FIFA 3x3 BOT PRO")
st.caption("Calculateur professionnel - Totaux, BTTS, Scores exacts")

eq1 = st.text_input("Équipe 1", "Real Madrid")
eq2 = st.text_input("Équipe 2", "Manchester City")

st.subheader("1️⃣ Cotes 1ère mi-temps")
c1, c2 = st.columns(2)
plus1 = c1.number_input("(7.5) Plus 1MT", 1.01, 20.0, 2.09)
moins1 = c2.number_input("(7.5) Moins 1MT", 1.01, 20.0, 1.74)
v1 = c1.number_input("Cote V1 1MT", 1.01, 20.0, 2.50)
v2 = c2.number_input("Cote V2 1MT", 1.01, 20.0, 2.50)

st.subheader("2️⃣ Cotes 2ème mi-temps")
c3, c4 = st.columns(2)
plus2 = c3.number_input("(7.5) Plus 2MT", 1.01, 20.0, 2.09)
moins2 = c4.number_input("(7.5) Moins 2MT", 1.01, 20.0, 1.74)

def prob(a, b):
    x, y = 1/a, 1/b
    return x/(x+y)

def pois(k, lam):
    return math.exp(-lam) * lam**k / math.factorial(k)

def over(ligne, lam):
    n = int(ligne) + 1
    return 1 - sum(pois(k, lam) for k in range(n))

def total_moyen(p_plus):
    bas, haut = 1.0, 20.0
    for _ in range(50):
        m = (bas+haut)/2
        if over(7.5, m) < p_plus:
            bas = m
        else:
            haut = m
    return (bas+haut)/2

if st.button("🚀 CALCULER"):
    p_plus1 = prob(plus1, moins1)
    p_plus2 = prob(plus2, moins2)
    p_v1 = prob(v1, v2)
    t1 = total_moyen(p_plus1)
    t2 = total_moyen(p_plus2)
    part = 0.5 + (p_v1-0.5)*0.6
    a1, b1 = t1*part, t1*(1-part)
    a2, b2 = t2*part, t2*(1-part)
    a, b, t = a1+a2, b1+b2, t1+t2

    st.subheader(f"📊 {eq1} vs {eq2}")
    m1, m2, m3 = st.columns(3)
    m1.metric("Buts 1MT", f"{t1:.1f}")
    m2.metric("Buts 2MT", f"{t2:.1f}")
    m3.metric("Buts Match", f"{t:.1f}")

    st.subheader("⏱️ Totaux par mi-temps")
    for nom, lam in [("1MT", t1), ("2MT", t2)]:
        for ligne in [5.5, 6.5, 7.5, 8.5, 9.5]:
            p = over(ligne, lam)*100
            st.write(f"**{nom} ({ligne})** Plus : {p:.1f}% | Moins : {100-p:.1f}%")

    st.subheader("🏆 Total du match")
    for ligne in [12.5, 13.5, 14.5, 15.5, 16.5, 17.5, 18.5, 19.5]:
        p = over(ligne, t)*100
        st.write(f"**({ligne})** Plus : {p:.1f}% | Moins : {100-p:.1f}%")

    st.subheader("🥅 Les 2 équipes marquent")
    for nom, x, y in [("1MT", a1, b1), ("2MT", a2, b2), ("Match", a, b)]:
        p = (1-math.exp(-x))*(1-math.exp(-y))*100
        st.write(f"**BTTS {nom}** Oui : {p:.1f}% | Non : {100-p:.1f}%")

    st.subheader(f"🔵 Total {eq1}")
    for ligne in [5.5, 6.5, 7.5, 8.5, 9.5]:
        p = over(ligne, a)*100
        st.write(f"**({ligne})** Plus : {p:.1f}% | Moins : {100-p:.1f}%")

    st.subheader(f"🔴 Total {eq2}")
    for ligne in [5.5, 6.5, 7.5, 8.5, 9.5]:
        p = over(ligne, b)*100
        st.write(f"**({ligne})** Plus : {p:.1f}% | Moins : {100-p:.1f}%")

    st.subheader("🎯 Scores exacts 1MT")
    scores = sorted([(pois(i,a1)*pois(j,b1), i, j) for i in range(11) for j in range(11)], reverse=True)
    for p, i, j in scores[:5]:
        st.write(f"**{i} - {j}** : {p*100:.1f}%")
