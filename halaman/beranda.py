import streamlit as st

import core

core.hero(
    "Klasifikasi Tingkat Keparahan Diabetic Retinopathy",
    "Purwarupa aplikasi untuk memprediksi tingkat keparahan <i>diabetic retinopathy</i> (DR) dari "
    "citra fundus menggunakan dua model <i>deep learning</i>, yaitu <b>EfficientNetB0</b> dan "
    "<b>Swin-Tiny</b>, lengkap dengan tingkat keyakinan dan <i>heatmap</i> Grad-CAM.",
    chips=["5 tingkat keparahan", "2 model dibandingkan", "Interpretasi Grad-CAM"],
)

c1, c2 = st.columns([1, 1])
with c1:
    if st.button("Mulai klasifikasi citra", type="primary", icon=":material/biotech:",
                 width="stretch"):
        st.switch_page("halaman/klasifikasi.py")
with c2:
    if st.button("Pelajari retina & DR", icon=":material/visibility:", width="stretch"):
        st.switch_page("halaman/edukasi.py")

st.write("")
k = st.columns(4)
with k[0]:
    core.statistik("5.226", "citra fundus (APTOS 2019 + Messidor-2, tanpa duplikat)")
with k[1]:
    core.statistik("5 kelas", "dari No DR hingga Proliferative DR")
with k[2]:
    core.statistik(core.angka(core.MODEL["Swin-Tiny"]["qwk"]), "QWK terbaik pada data uji (Swin-Tiny)")
with k[3]:
    core.statistik(core.persen(core.MODEL["Swin-Tiny"]["akurasi"]), "akurasi terbaik pada data uji")

st.subheader("Apa itu diabetic retinopathy?")
kiri, kanan = st.columns([1.3, 1], gap="large")
with kiri:
    st.markdown(
        "*Diabetic retinopathy* (DR) adalah komplikasi diabetes yang merusak pembuluh darah kecil "
        "di **retina**, yaitu lapisan peka cahaya di bagian belakang mata. Kadar gula darah yang "
        "tinggi dalam waktu lama membuat dinding pembuluh darah melemah, bocor, atau tersumbat.\n\n"
        "Pada tahap awal, DR sering **tidak menimbulkan gejala**, sehingga banyak penderita baru "
        "menyadarinya ketika penglihatan sudah terganggu. Karena itu, pemeriksaan citra fundus "
        "secara rutin penting untuk deteksi dini.\n\n"
        "Aplikasi ini membantu mendemonstrasikan bagaimana model *deep learning* dapat "
        "mengelompokkan citra fundus ke dalam lima tingkat keparahan.")
    if st.button("Baca selengkapnya", icon=":material/arrow_forward:"):
        st.switch_page("halaman/edukasi.py")
with kanan:
    st.image(core.aset("anatomi_retina.png"), caption="Citra fundus retina normal (kelas 0 · No DR) "
             "beserta struktur utamanya", width="stretch")
    core.sumber(f"{core.APTOS}, citra {core.FILE_KELAS[0]}.png; label struktur ditambahkan penulis.")

st.subheader("Cara kerja aplikasi")
st.markdown(
    '<div class="langkah">'
    '<div><b>1. Unggah</b>Pengguna mengunggah citra fundus berformat PNG, JPG, atau JPEG.</div>'
    '<div><b>2. Periksa</b>Sistem memeriksa format berkas dan kualitas dasar citra.</div>'
    '<div><b>3. Praproses</b>Citra diubah ke 224×224 piksel dan dinormalisasi.</div>'
    '<div><b>4. Prediksi</b>EfficientNetB0 dan Swin-Tiny memprediksi tingkat keparahan.</div>'
    '<div><b>5. Interpretasi</b>Hasil, keyakinan, dan <i>heatmap</i> Grad-CAM ditampilkan.</div>'
    '</div>', unsafe_allow_html=True)

st.subheader("Lima tingkat keparahan")
kol = st.columns(5)
for i, c in enumerate(kol):
    with c:
        st.image(core.aset(f"kelas_{i}.jpg"), width="stretch",
                 caption=f"Citra kelas {i} ({core.KELAS[i][0]})")
        st.markdown(core.badge(i), unsafe_allow_html=True)
        st.caption(core.KELAS[i][2])
core.sumber(f"{core.APTOS}.")

st.subheader("Dua model yang dibandingkan")
m1, m2 = st.columns(2, gap="large")
for kol, nama, teks in [
    (m1, "EfficientNetB0", "Arsitektur CNN yang menyeimbangkan kedalaman, lebar, dan resolusi "
     "jaringan (<i>compound scaling</i>) sehingga ringan dan efisien."),
    (m2, "Swin-Tiny", "Vision Transformer hierarkis yang menerapkan <i>self-attention</i> pada "
     "jendela yang bergeser (<i>shifted window</i>) untuk menangkap hubungan antarbagian citra."),
]:
    info = core.MODEL[nama]
    with kol:
        core.kartu(
            f'<h3><span class="titik" style="background:{info["warna"]}"></span>{nama}</h3>'
            f'<div class="sub">{info["jenis"]} · {info["param"]} parameter · {info["ukuran"]}</div>'
            f'<p>{teks}</p>'
            f'<p><b>Akurasi</b> {core.persen(info["akurasi"])} &nbsp;·&nbsp; '
            f'<b>F1 (macro)</b> {core.angka(info["f1"])} &nbsp;·&nbsp; '
            f'<b>QWK</b> {core.angka(info["qwk"])}</p>')

st.warning("Aplikasi ini merupakan purwarupa untuk demonstrasi akademik dan **bukan alat diagnosis "
           "medis**. Hasil prediksi tidak dapat menggantikan pemeriksaan oleh dokter spesialis mata.",
           icon=":material/info:")
