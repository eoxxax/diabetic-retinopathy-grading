import streamlit as st

import core

core.hero("Retina dan Diabetic Retinopathy",
          "Kenali struktur retina, bagaimana diabetes merusaknya, tanda-tanda yang terlihat pada "
          "citra fundus, serta lima tingkat keparahan <i>diabetic retinopathy</i>.", kecil=True)

t1, t2, t3, t4, t5 = st.tabs([":material/visibility: Anatomi Retina", ":material/water_drop: Tentang DR",
                              ":material/search: Lesi pada Fundus", ":material/stairs: Tingkat Keparahan",
                              ":material/health_and_safety: Pencegahan"])

# ---------------- Anatomi ----------------
with t1:
    kiri, kanan = st.columns([1, 1.1], gap="large")
    with kiri:
        st.image(core.aset("anatomi_retina.png"), caption="Citra fundus retina normal (kelas 0 · No DR) "
                 "beserta struktur utamanya. Garis putus-putus menandai perkiraan batas area pusat "
                 "retina; area di luarnya adalah retina perifer.", width="stretch")
        core.sumber(f"{core.APTOS}, citra {core.FILE_KELAS[0]}.png; label dan garis ditambahkan "
                    "penulis.")
    with kanan:
        st.markdown(
            "**Retina** adalah lapisan tipis jaringan saraf di bagian belakang bola mata yang "
            "mengubah cahaya menjadi sinyal saraf untuk dikirim ke otak. **Citra fundus** adalah "
            "foto bagian dalam belakang mata yang diambil dengan kamera fundus melalui pupil, "
            "sehingga retina dan pembuluh darahnya dapat diamati tanpa tindakan bedah.")
        for judul, isi in [
            ("Optic disc (diskus optikus)",
             "Area bulat terang tempat serabut saraf keluar dari mata menuju otak dan tempat "
             "pembuluh darah utama masuk ke retina. Area ini tidak memiliki sel fotoreseptor, "
             "sehingga disebut juga titik buta."),
            ("Makula dan fovea",
             "Makula adalah area agak gelap di tengah retina yang bertanggung jawab atas penglihatan "
             "tajam dan warna. Fovea adalah cekungan kecil di pusat makula dengan ketajaman "
             "penglihatan tertinggi. Kerusakan di area ini paling berdampak pada penglihatan."),
            ("Pembuluh darah retina",
             "Arteri dan vena yang bercabang dari optic disc untuk menyuplai oksigen dan nutrisi ke "
             "retina. Pembuluh darah kecil inilah yang rusak pada <i>diabetic retinopathy</i>."),
            ("Retina perifer",
             "Bagian tepi retina di luar area pusat (di luar garis putus-putus pada gambar). "
             "Berperan pada penglihatan samping. Pada DR lanjut, area ini sering menjadi lokasi "
             "terapi laser."),
        ]:
            core.kartu(f"<h4>{judul}</h4><p>{isi}</p>")

# ---------------- Tentang DR ----------------
with t2:
    kiri, kanan = st.columns([1.2, 1], gap="large")
    with kiri:
        st.markdown("#### Apa itu diabetic retinopathy?")
        st.markdown(
            "*Diabetic retinopathy* (DR) adalah komplikasi mikrovaskular diabetes melitus pada "
            "retina. Kadar gula darah yang tinggi dalam jangka panjang merusak dinding pembuluh "
            "darah kecil retina. Akibatnya, pembuluh darah dapat membentuk tonjolan kecil, bocor, "
            "atau tersumbat sehingga sebagian retina kekurangan oksigen. Kerusakan ini tampak "
            "pada citra fundus sebagai mikroaneurisma, perdarahan, eksudat keras, *cotton wool "
            "spot*, hingga neovaskularisasi pada tahap lanjut (Cabrera et al., 2020).\n\n"
            "Sebagai respons terhadap kekurangan oksigen tersebut, retina dapat menumbuhkan "
            "pembuluh darah baru yang rapuh. Pembuluh darah baru ini mudah pecah dan dapat "
            "menyebabkan perdarahan atau jaringan parut yang menarik retina.\n\n"
            "Tingkat keparahan DR dinilai dengan skala *International Clinical Diabetic "
            "Retinopathy* (ICDR) yang terdiri atas lima tingkat (Wilkinson et al., 2003).")
        st.markdown("#### Dua tahap utama")
        a, b = st.columns(2)
        with a:
            core.kartu("<h4>Non-proliferatif (NPDR)</h4><p>Tahap awal hingga berat. Terjadi "
                       "kerusakan dan kebocoran pembuluh darah, tetapi belum ada pembuluh darah "
                       "baru. Dibagi menjadi ringan, sedang, dan berat.</p>")
        with b:
            core.kartu("<h4>Proliferatif (PDR)</h4><p>Tahap lanjut. Muncul pembuluh darah baru "
                       "yang rapuh (neovaskularisasi) dan berisiko menimbulkan perdarahan serta "
                       "ablasio retina.</p>")
        core.catatan("Pada tahap mana pun, cairan dapat bocor ke makula dan menyebabkan "
                     "<b>edema makula diabetik</b> yang mengganggu penglihatan sentral. Kondisi ini "
                     "dinilai terpisah dan tidak termasuk dalam lima kelas pada aplikasi ini.")
    with kanan:
        st.markdown("#### Faktor risiko")
        core.kartu("<ul>"
                   "<li>Lama menderita diabetes</li>"
                   "<li>Kadar gula darah yang tidak terkontrol</li>"
                   "<li>Tekanan darah tinggi</li>"
                   "<li>Kadar kolesterol tinggi</li>"
                   "<li>Kehamilan pada penderita diabetes</li>"
                   "<li>Merokok</li></ul>")
        st.markdown("#### Gejala")
        core.kartu("<p>Pada tahap awal sering <b>tanpa gejala</b>. Pada tahap lanjut dapat "
                   "muncul:</p><ul>"
                   "<li>Penglihatan kabur atau berubah-ubah</li>"
                   "<li>Bintik atau garis gelap yang melayang (<i>floaters</i>)</li>"
                   "<li>Area gelap atau kosong pada lapang pandang</li>"
                   "<li>Kesulitan membedakan warna</li>"
                   "<li>Penurunan penglihatan mendadak</li></ul>")
        st.markdown("#### Besarnya masalah")
        core.kartu("<p>Meta-analisis Teo et al. (2021) memperkirakan sekitar <b>22,27%</b> "
                   "penyandang diabetes di dunia mengalami DR, atau sekitar <b>103 juta</b> orang "
                   "pada tahun 2020, dan jumlahnya diproyeksikan mencapai sekitar <b>160 juta</b> "
                   "pada tahun 2045.</p>"
                   "<p>Di Indonesia, prevalensi DR mencapai <b>43,1%</b>, termasuk yang tertinggi "
                   "di kawasan Asia Pasifik (Chua et al., 2018). Studi kohort di Indonesia juga "
                   "mencatat insidensi DR sebesar <b>34,6 per 1.000 orang-tahun</b> pada penderita "
                   "diabetes tipe 2 (Sasongko et al., 2025).</p>")

# ---------------- Lesi ----------------
with t3:
    st.markdown("Tanda-tanda DR pada citra fundus disebut **lesi**. Jenis dan jumlah lesi inilah "
                "yang menentukan tingkat keparahan.")
    # (judul, berkas gambar, keterangan kelas asal, penjelasan)
    lesi = [
        ("Mikroaneurisma", "lesi_mikroaneurisma.jpg",
         "Potongan citra kelas 1 (Mild NPDR), titik dilingkari",
         "Tonjolan kecil pada dinding kapiler yang tampak sebagai titik merah sangat kecil dan "
         "berbatas tegas. Merupakan tanda paling awal DR dan satu-satunya kelainan pada kelas 1."),
        ("Perdarahan intraretina", "lesi_perdarahan.jpg",
         "Potongan citra kelas 4 (Proliferative DR)",
         "Darah yang keluar dari pembuluh yang rusak, tampak sebagai titik atau bercak merah gelap "
         "(<i>dot and blot hemorrhage</i>) atau berbentuk lidah api."),
        ("Eksudat keras", "lesi_eksudat.jpg",
         "Potongan citra kelas 3 (Severe NPDR)",
         "Endapan lemak dan protein dari pembuluh yang bocor, tampak sebagai bercak kuning terang "
         "berbatas tegas, sering berkelompok di sekitar makula."),
        ("Cotton wool spot", "lesi_cotton_wool.jpg",
         "Potongan citra kelas 4 (Proliferative DR), bercak putih di tengah",
         "Bercak putih keabu-abuan dengan tepi kabur akibat sumbatan pembuluh darah kecil yang "
         "membuat serabut saraf retina kekurangan oksigen."),
        ("Neovaskularisasi", "lesi_neovaskular.jpg",
         "Potongan citra kelas 4 (Proliferative DR), jaringan fibrovaskular berbentuk lengkung",
         "Pembuluh darah baru yang tipis dan rapuh, tumbuh pada optic disc atau permukaan retina. "
         "Pada tahap lanjut disertai jaringan ikat (fibrovaskular) yang tampak sebagai membran "
         "keputihan. Menandakan DR proliferatif."),
        ("Bekas laser fotokoagulasi", "lesi_bekas_laser.jpg",
         "Potongan citra kelas 4 (Proliferative DR)",
         "Bukan lesi penyakit, melainkan bekas terapi laser berupa bercak bulat berpigmen di retina "
         "perifer. Menandakan pasien pernah ditangani untuk DR lanjut."),
    ]
    for i in range(0, len(lesi), 3):
        for c, (judul, gambar, asal, isi) in zip(st.columns(3, gap="medium"), lesi[i:i + 3]):
            with c:
                st.image(core.aset(gambar), width="stretch", caption=asal)
                core.kartu(f"<h4>{judul}</h4><p>{isi}</p>")
    core.sumber(f"potongan citra dari {core.APTOS}: 36677b70b1ef.png (mikroaneurisma), "
                "3ccf96c1dd6d.png (perdarahan dan bekas laser), 0f96c358a250.png (eksudat keras), "
                "3ca637fddd56.png (cotton wool spot), dan 408ea9d5e082.png (neovaskularisasi).")
    core.catatan("Keterangan pada potongan citra di atas diberikan berdasarkan pengamatan visual "
                 "penulis, bukan anotasi dokter.")

# ---------------- Tingkat keparahan ----------------
with t4:
    st.markdown("Aplikasi ini menggunakan skala **International Clinical Diabetic Retinopathy "
                "(ICDR)** yang membagi DR menjadi lima tingkat. Label pada dataset APTOS 2019 dan "
                "Messidor-2 mengikuti skala yang sama.")
    for i, (nama, indo, ringkas, warna, latar) in enumerate(core.KELAS):
        d = core.DETAIL_KELAS[i]
        a, b = st.columns([1, 3], gap="medium")
        with a:
            st.image(core.aset(f"kelas_{i}.jpg"), width="stretch",
                     caption=f"Contoh citra kelas {i} ({nama})")
            core.sumber(f"APTOS 2019, {core.FILE_KELAS[i]}.png")
        with b:
            core.kartu(f'{core.badge(i)}<span style="color:#64748B;font-size:.9rem">&nbsp; {indo}</span>'
                       f'<p style="margin-top:.6rem"><b>Ciri:</b> {d["ciri"]}</p>'
                       f'<p><b>Artinya:</b> {d["arti"]}</p>'
                       f'<p><b>Tindak lanjut umum:</b> {d["saran"]}</p>')
    with st.expander("Apa itu aturan 4-2-1?"):
        st.markdown(
            "Aturan 4-2-1 dipakai untuk menentukan **Severe NPDR**. Citra tergolong berat jika "
            "memenuhi **salah satu** kondisi berikut dan belum ada tanda proliferatif:\n"
            "- **4** kuadran retina masing-masing memiliki lebih dari 20 perdarahan intraretina,\n"
            "- **2** kuadran atau lebih menunjukkan *venous beading* (vena berbentuk seperti manik-manik),\n"
            "- **1** kuadran atau lebih menunjukkan *intraretinal microvascular abnormalities* (IRMA) "
            "yang jelas.\n\n"
            "Sumber: Wilkinson et al. (2003).")

# ---------------- Pencegahan ----------------
with t5:
    a, b = st.columns(2, gap="large")
    with a:
        st.markdown("#### Pencegahan dan deteksi dini")
        core.kartu("<ul>"
                   "<li>Menjaga kadar gula darah tetap terkontrol.</li>"
                   "<li>Mengendalikan tekanan darah dan kadar kolesterol.</li>"
                   "<li>Menerapkan pola makan sehat, aktif bergerak, dan tidak merokok.</li>"
                   "<li>Menjalani <b>pemeriksaan mata secara rutin</b>, umumnya dianjurkan minimal "
                   "setahun sekali bagi penyandang diabetes, atau sesuai anjuran dokter.</li>"
                   "</ul>")
        core.catatan("Skrining dengan citra fundus memungkinkan DR terdeteksi sebelum gejala muncul. "
                     "Di sinilah sistem bantu berbasis <i>deep learning</i> berpotensi membantu, "
                     "terutama di daerah dengan jumlah dokter spesialis mata yang terbatas.")
    with b:
        st.markdown("#### Penanganan oleh dokter")
        core.kartu("<p>Penanganan ditentukan oleh dokter spesialis mata sesuai tingkat keparahan, "
                   "antara lain:</p><ul>"
                   "<li><b>Pemantauan berkala</b> pada tahap ringan.</li>"
                   "<li><b>Laser fotokoagulasi</b> untuk menghentikan pertumbuhan pembuluh darah "
                   "baru.</li>"
                   "<li><b>Injeksi anti-VEGF</b> ke dalam bola mata untuk menekan neovaskularisasi "
                   "dan edema makula.</li>"
                   "<li><b>Vitrektomi</b> pada perdarahan vitreus atau tarikan jaringan parut.</li>"
                   "</ul>")
    st.warning("Informasi pada halaman ini bersifat edukasi umum dan tidak menggantikan konsultasi "
               "dengan tenaga kesehatan.", icon=":material/info:")

with st.expander("Referensi", icon=":material/menu_book:"):
    st.markdown(
        "- Cabrera, A. P., Mankad, R. N., Marek, L., Das, R., Rangasamy, S., Monickaraj, F., & Das, A. "
        "(2020). Genotypes and phenotypes: A search for influential genes in diabetic retinopathy. "
        "*International Journal of Molecular Sciences, 21*(8). https://doi.org/10.3390/ijms21082712\n"
        "- Chua, J., Lim, C. X. Y., Wong, T. Y., & Sabanayagam, C. (2018). Diabetic retinopathy in the "
        "Asia-Pacific. *Asia-Pacific Journal of Ophthalmology, 7*(1), 3–16. "
        "https://doi.org/10.22608/APO.2017511\n"
        "- Sasongko, M. B., Febryanto, G. A., Haryanto, S., Wardhana, F. S., Lestari, Y. D., Puspita, "
        "A., & Widyaputri, F. (2025). Incidence and progression of diabetic retinopathy and blindness "
        "in Indonesian adults with type 2 diabetes. *PLOS ONE, 20*(8). "
        "https://doi.org/10.1371/journal.pone.0322093\n"
        "- Teo, Z. L., Tham, Y. C., Yu, M., et al. (2021). Global prevalence of diabetic retinopathy "
        "and projection of burden through 2045: Systematic review and meta-analysis. *Ophthalmology, "
        "128*(11), 1580–1591. https://doi.org/10.1016/j.ophtha.2021.04.027\n"
        "- Wilkinson, C. P., Ferris, F. L., Klein, R. E., et al. (2003). Proposed international "
        "clinical diabetic retinopathy and diabetic macular edema disease severity scales. "
        "*Ophthalmology, 110*(9), 1677–1682. https://doi.org/10.1016/S0161-6420(03)00475-5\n"
        "- Sumber citra: APTOS 2019 Blindness Detection, Asia Pacific Tele-Ophthalmology Society, "
        "Kaggle. https://www.kaggle.com/competitions/aptos2019-blindness-detection")
