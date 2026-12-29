"""
Web Demo Klasifikasi Tingkat Keparahan Diabetic Retinopathy
Model  : EfficientNetB0 dan Swin-Tiny (timm), 5 kelas
Halaman: Beranda, Klasifikasi, Edukasi Retina & DR, Tentang Model, Panduan

Jalankan: streamlit run app.py
"""
import streamlit as st

import core

st.set_page_config(page_title="Web Demo Klasifikasi DR", page_icon="👁️", layout="wide")
core.pasang_css()

if "riwayat" not in st.session_state:
    st.session_state.riwayat = []

halaman = st.navigation(
    [
        st.Page("halaman/beranda.py", title="Beranda", icon=":material/home:", default=True),
        st.Page("halaman/klasifikasi.py", title="Klasifikasi", icon=":material/biotech:"),
        st.Page("halaman/edukasi.py", title="Retina & DR", icon=":material/visibility:"),
        st.Page("halaman/model.py", title="Tentang Model", icon=":material/insights:"),
        st.Page("halaman/panduan.py", title="Panduan", icon=":material/help:"),
    ],
    position="top",
)
halaman.run()
core.kaki()
