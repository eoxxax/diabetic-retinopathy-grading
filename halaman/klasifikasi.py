import datetime
import os

import altair as alt
import pandas as pd
import streamlit as st

import core

core.hero("Klasifikasi Citra Fundus",
          "Unggah citra fundus untuk membandingkan prediksi tingkat keparahan dari EfficientNetB0 "
          "dan Swin-Tiny beserta tingkat keyakinan dan <i>heatmap</i> Grad-CAM.", kecil=True)

tersedia = core.model_tersedia()
hilang = [n for n in core.MODEL if n not in tersedia]


PILIHAN = {"Keduanya (perbandingan)": ["EfficientNetB0", "Swin-Tiny"],
           "EfficientNetB0 saja": ["EfficientNetB0"],
           "Swin-Tiny (ViT) saja": ["Swin-Tiny"]}


def tampil_unggah():
    kiri, kanan = st.columns([1.15, 1], gap="large")
    with kiri:
        opsi = [k for k, v in PILIHAN.items() if all(n in tersedia for n in v)]
        pilih = st.radio("Model yang digunakan", opsi, horizontal=True, key="pilihan_model")
        # Jenis berkas tidak dibatasi di sini agar sistem sendiri yang memeriksa format
        # dan menampilkan pesan kesalahan yang jelas (sesuai activity diagram).
        berkas = st.file_uploader("Unggah citra fundus (PNG/JPG/JPEG, maks. 200 MB)")
    with kanan:
        core.kartu(
            "<h4>Syarat citra yang baik</h4><ul>"
            "<li>Citra fundus berwarna dengan retina terlihat utuh.</li>"
            "<li>Format PNG, JPG, atau JPEG.</li>"
            "<li>Tidak terlalu gelap dan tidak buram.</li>"
            "<li>Satu citra untuk satu mata.</li></ul>")
    return berkas, PILIHAN[pilih]


def periksa(berkas):
    """Pemeriksaan format berkas: ekstensi lalu isi berkas."""
    ekstensi = os.path.splitext(berkas.name)[1].lower().lstrip(".")
    if ekstensi not in core.FORMAT_DIIZINKAN:
        st.error(f"Format berkas **.{ekstensi or '?'}** tidak didukung. Silakan unggah ulang citra "
                 "fundus dengan format PNG, JPG, atau JPEG.", icon=":material/error:")
        return None, None
    data = berkas.getvalue()
    img = core.buka_citra(data)
    if img is None:
        st.error("Berkas tidak dapat dibaca sebagai citra (isi berkas bukan gambar atau berkas "
                 "rusak). Silakan unggah ulang citra fundus dengan format PNG, JPG, atau JPEG.",
                 icon=":material/error:")
        return None, None
    return img, data


def ringkasan(hasil):
    if len(hasil) < 2:
        nama = next(iter(hasil))
        k = hasil[nama][1]
        st.markdown(f'<div class="ringkas" style="background:#F0FDFA;border-color:#99F6E4;'
                    f'color:#115E59;">Citra diprediksi oleh <b>{nama}</b> sebagai '
                    f'<b>kelas {k} ({core.KELAS[k][0]})</b>.</div>', unsafe_allow_html=True)
        return
    k_eff, k_swin = hasil["EfficientNetB0"][1], hasil["Swin-Tiny"][1]
    if k_eff == k_swin:
        st.markdown(f'<div class="ringkas" style="background:#F0FDF4;border-color:#BBF7D0;'
                    f'color:#166534;">✅ Kedua model <b>sepakat</b>: citra diprediksi sebagai '
                    f'<b>kelas {k_eff} ({core.KELAS[k_eff][0]})</b>.</div>', unsafe_allow_html=True)
    else:
        selisih = abs(k_eff - k_swin)
        st.markdown(f'<div class="ringkas" style="background:#FFFBEB;border-color:#FDE68A;'
                    f'color:#92400E;">⚠️ Kedua model <b>berbeda pendapat</b> ({selisih} tingkat): '
                    f'EfficientNetB0 memprediksi kelas {k_eff} ({core.KELAS[k_eff][0]}), sedangkan '
                    f'Swin-Tiny memprediksi kelas {k_swin} ({core.KELAS[k_swin][0]}). Berdasarkan '
                    f'hasil evaluasi, Swin-Tiny memiliki performa lebih tinggi.</div>',
                    unsafe_allow_html=True)


def kartu_model(nama, prob, kelas):
    info = core.MODEL[nama]
    core.kartu(
        f'<h3><span class="titik" style="background:{info["warna"]}"></span>{nama}</h3>'
        f'<div class="sub">{info["jenis"]} · QWK data uji {core.angka(info["qwk"])}</div>'
        f'{core.badge(kelas)}'
        f'<div class="yakin">{core.persen(prob[kelas])}<span>tingkat keyakinan '
        f'(<i>confidence</i>)</span></div>')
    st.markdown(core.bar_probabilitas(prob, kelas), unsafe_allow_html=True)


def tab_hasil(img, info, hasil):
    kol = st.columns([1] + [1] * len(hasil), gap="medium")
    with kol[0]:
        core.kartu(f'<h3>Citra Asli</h3><div class="sub">{info["nama"]}<br>{info["resolusi"]}</div>')
        st.image(img, width="stretch")
    for k, nama in zip(kol[1:], hasil):
        with k:
            kartu_model(nama, hasil[nama][0], hasil[nama][1])

    # Penjelasan kelas yang diprediksi
    kelas_unik = sorted({h[1] for h in hasil.values()})
    st.markdown("#### Arti hasil prediksi")
    for k in kelas_unik:
        d = core.DETAIL_KELAS[k]
        oleh = " dan ".join(n for n in hasil if hasil[n][1] == k)
        core.kartu(f'{core.badge(k)} <span style="color:#64748B;font-size:.85rem">&nbsp;diprediksi '
                   f'oleh {oleh}</span>'
                   f'<p style="margin-top:.6rem"><b>Ciri pada retina:</b> {d["ciri"]}</p>'
                   f'<p><b>Artinya:</b> {d["arti"]}</p><p><b>Tindak lanjut umum:</b> {d["saran"]}</p>')


def tab_gradcam(img, hasil):
    st.markdown("*Heatmap* Grad-CAM menunjukkan area citra yang paling memengaruhi keputusan "
                "setiap model untuk kelas yang diprediksinya.")
    bobot = st.slider("Transparansi *heatmap* (semakin ke kanan, citra asli semakin terlihat)",
                      0.2, 0.8, 0.5, 0.05)
    kol = st.columns([1] + [1] * len(hasil), gap="medium")
    with kol[0]:
        st.image(img.resize((core.IMG_SIZE, core.IMG_SIZE)), caption="Citra setelah praproses "
                 "(224×224)", width="stretch")
    for k, nama in zip(kol[1:], hasil):
        prob, kelas, peta = hasil[nama]
        with k:
            st.image(core.overlay(img, peta, bobot), width="stretch",
                     caption=f"{nama}: kelas {kelas} ({core.KELAS[kelas][0]})")
    st.markdown('<div class="legenda">rendah<div class="grad"></div>tinggi</div>',
                unsafe_allow_html=True)
    core.catatan("Merah berarti area yang paling berpengaruh terhadap prediksi, biru kurang "
                 "berpengaruh. <i>Heatmap</i> Swin-Tiny tampak lebih kotak-kotak karena berasal dari "
                 "peta token berukuran 7×7. Grad-CAM menunjukkan area yang memengaruhi model, bukan "
                 "lokasi lesi yang pasti.")


def tab_probabilitas(hasil):
    baris = []
    for nama, (prob, _, _) in hasil.items():
        for i, (n, *_r) in enumerate(core.KELAS):
            baris.append({"Model": nama, "Kelas": f"{i} · {n}", "Probabilitas": float(prob[i])})
    df = pd.DataFrame(baris)
    urut = [f"{i} · {k[0]}" for i, k in enumerate(core.KELAS)]
    nama_model = list(hasil)
    grafik = (
        alt.Chart(df)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, stroke="white", strokeWidth=2)
        .encode(
            x=alt.X("Kelas:N", sort=urut, title=None, axis=alt.Axis(labelAngle=0)),
            xOffset=alt.XOffset("Model:N", sort=nama_model),
            y=alt.Y("Probabilitas:Q", title="Probabilitas", axis=alt.Axis(format="%", grid=True),
                    scale=alt.Scale(domain=[0, 1])),
            color=alt.Color("Model:N", sort=nama_model,
                            scale=alt.Scale(domain=nama_model,
                                            range=[core.MODEL[n]["warna"] for n in nama_model]),
                            legend=alt.Legend(orient="top", title=None)),
            tooltip=["Model", "Kelas", alt.Tooltip("Probabilitas:Q", format=".1%")],
        )
        .properties(height=320)
        .configure_axis(gridColor="#EEF2F6", domainColor="#CBD5E1", labelColor="#475569")
        .configure_view(stroke=None)
    )
    st.altair_chart(grafik, width="stretch")
    tabel = df.pivot(index="Kelas", columns="Model", values="Probabilitas").reindex(urut)
    st.dataframe(tabel.map(lambda v: core.persen(v)), width="stretch")


def tab_detail(img, info):
    k = st.columns(4)
    with k[0]:
        core.statistik(info["resolusi"].replace(" piksel", ""), "resolusi asli (piksel)")
    with k[1]:
        core.statistik(info["ukuran"], "ukuran berkas")
    with k[2]:
        core.statistik(core.angka(info["kecerahan"], 1), "rata-rata kecerahan (0–255)")
    with k[3]:
        core.statistik("224×224", "ukuran input model")
    st.write("")
    if info["gelap"]:
        st.warning(f"Citra sangat gelap (kecerahan di bawah {core.BATAS_GELAP}). Hasil prediksi "
                   "mungkin kurang akurat.", icon=":material/dark_mode:")
    elif info["kecil"]:
        st.warning("Resolusi citra lebih kecil dari 224×224 piksel, sehingga detail lesi mungkin "
                   "tidak terlihat.", icon=":material/photo_size_select_small:")
    else:
        st.success("Kecerahan dan resolusi citra memadai untuk diproses.", icon=":material/check_circle:")
    core.catatan("Sebelum diprediksi, citra diubah ukurannya menjadi 224×224 piksel lalu "
                 "dinormalisasi dengan nilai rata-rata dan simpangan baku ImageNet, sama seperti "
                 "pada tahap pelatihan dan evaluasi model. Ambang kecerahan 20 sama dengan ambang "
                 "yang digunakan pada eksplorasi data.")


def simpan_riwayat(info, hasil):
    kunci = info["hash"] + "|" + ",".join(hasil)
    if any(r["_id"] == kunci for r in st.session_state.riwayat):
        return
    r = {"_id": kunci, "Waktu": datetime.datetime.now().strftime("%H:%M:%S"),
         "Berkas": info["nama"], "Model": " + ".join(hasil)}
    for nama, (prob, kelas, _) in hasil.items():
        r[f"{nama}"] = f"{kelas} · {core.KELAS[kelas][0]}"
        r[f"Keyakinan {nama}"] = core.persen(prob[kelas])
    st.session_state.riwayat.insert(0, r)


def tampil_riwayat():
    if not st.session_state.riwayat:
        return
    st.divider()
    st.markdown("#### Riwayat prediksi sesi ini")
    st.caption("Riwayat mencatat citra yang sudah diuji pada tab browser ini sehingga hasil "
               "beberapa citra mudah dibandingkan. Riwayat hanya tersimpan sementara dan akan hilang "
               "jika halaman dimuat ulang, tab ditutup, atau aplikasi dihentikan. Gunakan tombol "
               "unduh untuk menyimpannya sebagai CSV.")
    df = pd.DataFrame(st.session_state.riwayat).drop(columns="_id").fillna("–")
    st.dataframe(df, hide_index=True, width="stretch")
    a, b, _ = st.columns([1, 1, 3])
    with a:
        st.download_button("Unduh riwayat (CSV)", df.to_csv(index=False).encode("utf-8"),
                           "riwayat_prediksi_dr.csv", "text/csv", icon=":material/download:",
                           width="stretch")
    with b:
        if st.button("Hapus riwayat", icon=":material/delete:", width="stretch"):
            st.session_state.riwayat = []
            st.rerun()


# ---------------- Alur halaman ----------------
if not tersedia:
    st.error("File model tidak ditemukan. Salin `efficientnetb0_best.pt` dan `vit_best.pt` ke "
             f"folder `{core.FOLDER_MODEL}`.")
else:
    for n in hilang:
        st.warning(f"Model {n} belum tersedia: salin `{core.MODEL[n]['file']}` ke folder `models`.")
    berkas, dipilih = tampil_unggah()
    if berkas is not None:
        img, data = periksa(berkas)
        if img is not None:
            info = core.info_citra(img, data, berkas.name)
            with st.spinner(f"Memproses citra dengan {' dan '.join(dipilih)}..."):
                hasil = {n: core.analisis(data, n) for n in dipilih}
            simpan_riwayat(info, hasil)
            st.subheader("Hasil Prediksi")
            ringkasan(hasil)
            t1, t2, t3, t4 = st.tabs([":material/fact_check: Hasil", ":material/blur_on: Heatmap Grad-CAM",
                                      ":material/bar_chart: Probabilitas", ":material/image: Detail Citra"])
            with t1:
                tab_hasil(img, info, hasil)
            with t2:
                tab_gradcam(img, hasil)
            with t3:
                tab_probabilitas(hasil)
            with t4:
                tab_detail(img, info)
            st.caption("Hasil ini merupakan prediksi model untuk demonstrasi akademik dan bukan "
                       "diagnosis medis.")
    tampil_riwayat()
