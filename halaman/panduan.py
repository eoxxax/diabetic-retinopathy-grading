import streamlit as st

import core

core.hero("Panduan Penggunaan",
          "Langkah menggunakan aplikasi, cara membaca hasil, dan pertanyaan yang sering diajukan.",
          kecil=True)

st.markdown("#### Langkah penggunaan")
st.markdown(
    '<div class="langkah">'
    '<div><b>1. Buka Klasifikasi</b>Pilih menu <i>Klasifikasi</i> di bagian atas halaman.</div>'
    '<div><b>2. Pilih model</b>EfficientNetB0 saja, Swin-Tiny (ViT) saja, atau keduanya.</div>'
    '<div><b>3. Unggah citra</b>Klik <i>Browse files</i> atau seret citra fundus ke area unggah.</div>'
    '<div><b>4. Tunggu proses</b>Model yang dipilih memproses citra dalam beberapa detik.</div>'
    '<div><b>5. Baca hasil</b>Lihat tab Hasil, <i>Heatmap</i>, Probabilitas, dan Detail Citra.</div>'
    '</div>', unsafe_allow_html=True)
if st.button("Buka halaman Klasifikasi", type="primary", icon=":material/biotech:"):
    st.switch_page("halaman/klasifikasi.py")

st.markdown("#### Cara membaca hasil")
a, b = st.columns(2, gap="large")
with a:
    core.kartu("<h4>Kelas dan tingkat keyakinan</h4>"
               "<p>Label berwarna menunjukkan tingkat keparahan yang diprediksi, dari hijau (No DR) "
               "hingga merah (Proliferative DR). Tingkat keyakinan adalah probabilitas "
               "<i>softmax</i> untuk kelas tersebut. Nilai rendah berarti model ragu, biasanya "
               "karena ciri citra mirip dengan kelas tetangga.</p>")
    core.kartu("<h4>Sepakat atau berbeda pendapat</h4>"
               "<p>Jika memilih kedua model, kotak hijau berarti keduanya memprediksi kelas yang "
               "sama dan kotak kuning berarti hasilnya berbeda. Berdasarkan evaluasi, Swin-Tiny lebih akurat, tetapi "
               "keduanya tetap dapat salah.</p>")
with b:
    core.kartu("<h4><i>Heatmap</i> Grad-CAM</h4>"
               "<p>Merah menunjukkan area yang paling memengaruhi keputusan model, biru kurang "
               "berpengaruh. Gunakan penggeser transparansi untuk membandingkan <i>heatmap</i> "
               "dengan citra asli.</p>")
    core.kartu("<h4>Detail citra</h4>"
               "<p>Menampilkan resolusi, ukuran berkas, dan kecerahan. Sistem memberi peringatan jika "
               "citra terlalu gelap atau terlalu kecil karena dapat menurunkan akurasi.</p>")

st.markdown("#### Pertanyaan yang sering diajukan")
faq = [
    ("Format berkas apa saja yang didukung?",
     "PNG, JPG, dan JPEG. Sistem memeriksa ekstensi berkas dan memastikan isinya benar-benar citra. "
     "Berkas lain atau berkas rusak akan ditolak dengan pesan kesalahan."),
    ("Apakah citra yang diunggah disimpan?",
     "Tidak. Citra hanya diproses di perangkat yang menjalankan aplikasi selama sesi berlangsung. "
     "Riwayat prediksi hilang ketika halaman ditutup atau dimuat ulang."),
    ("Bagaimana jika yang diunggah bukan citra fundus?",
     "Model tetap akan memilih salah satu dari lima kelas karena hanya dilatih untuk lima kelas "
     "tersebut. Hasilnya tidak bermakna, jadi pastikan citra yang diunggah adalah citra fundus."),
    ("Mengapa tingkat keyakinan kadang hanya sekitar 50%?",
     "Untuk lima kelas, tebakan acak hanya 20%. Keyakinan rendah biasanya muncul pada citra yang "
     "cirinya berada di antara dua kelas, misalnya Mild dan Moderate NPDR. Keyakinan tinggi juga "
     "tidak selalu berarti prediksi benar."),
    ("Seberapa akurat aplikasi ini?",
     "Pada 784 citra data uji, Swin-Tiny mencapai akurasi 73,7% dan QWK 0,874, sedangkan "
     "EfficientNetB0 mencapai akurasi 68,2% dan QWK 0,791. Akurasi dapat lebih rendah pada citra "
     "dari kamera atau rumah sakit yang berbeda dengan data pelatihan."),
    ("Apakah hasil aplikasi dapat dijadikan diagnosis?",
     "Tidak. Aplikasi ini adalah purwarupa untuk demonstrasi akademik. Diagnosis tetap harus "
     "dilakukan oleh dokter spesialis mata."),
]
for q, a in faq:
    with st.expander(q):
        st.markdown(a)

st.markdown("#### Tentang aplikasi")
core.kartu("<p>Web demo ini dikembangkan sebagai bagian dari skripsi <b>perbandingan EfficientNetB0 "
           "dan Vision Transformer (Swin-Tiny) untuk klasifikasi tingkat keparahan <i>diabetic "
           "retinopathy</i></b> dengan interpretasi Grad-CAM.</p>"
           "<p>Penulis: <b>Siti Nailah Eko Putri Alawiyah</b> · NPM 140810230059</p>"
           "<p>Dibangun dengan Python, PyTorch, timm, pytorch-grad-cam, dan Streamlit. Dataset: "
           "APTOS 2019 Blindness Detection dan Messidor-2.</p>")
