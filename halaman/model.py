import altair as alt
import pandas as pd
import streamlit as st

import core

core.hero("Tentang Model dan Hasil Penelitian",
          "Ringkasan data, alur pelatihan, dan hasil perbandingan EfficientNetB0 dan Swin-Tiny "
          "pada 784 citra data uji.", kecil=True)

NAMA = list(core.MODEL)
WARNA = [core.MODEL[n]["warna"] for n in NAMA]


def gaya(chart):
    return (chart.configure_axis(gridColor="#EEF2F6", domainColor="#CBD5E1", labelColor="#475569",
                                 titleColor="#475569")
            .configure_view(stroke=None)
            .configure_legend(labelColor="#334155", orient="top", title=None))


def grafik_kelompok(df, x, y, urut_x, judul_y, fmt):
    return gaya(
        alt.Chart(df).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, stroke="white",
                               strokeWidth=2)
        .encode(
            x=alt.X(f"{x}:N", sort=urut_x, title=None, axis=alt.Axis(labelAngle=0)),
            xOffset=alt.XOffset("Model:N", sort=NAMA),
            y=alt.Y(f"{y}:Q", title=judul_y, scale=alt.Scale(domain=[0, 1])),
            color=alt.Color("Model:N", sort=NAMA, scale=alt.Scale(domain=NAMA, range=WARNA)),
            tooltip=["Model", x, alt.Tooltip(f"{y}:Q", format=fmt)],
        ).properties(height=320))


t1, t2, t3, t4 = st.tabs([":material/database: Data", ":material/model_training: Pelatihan",
                          ":material/leaderboard: Hasil Evaluasi", ":material/blur_on: Grad-CAM"])

# ---------------- Data ----------------
with t1:
    k = st.columns(4)
    for c, (v, l) in zip(k, [("3.662", "citra APTOS 2019"), ("1.744", "citra Messidor-2"),
                             ("5.226", "total citra setelah buang duplikat"), ("70:15:15", "latih : validasi : uji")]):
        with c:
            core.statistik(v, l)
    st.write("")
    kiri, kanan = st.columns([1.3, 1], gap="large")
    dist = pd.DataFrame({
        "Kelas": [f"{i} · {k[0]}" for i, k in enumerate(core.KELAS)],
        "APTOS 2019": [1796, 338, 921, 167, 264],
        "Messidor-2": [1017, 268, 345, 75, 35],
    })
    dist["Total"] = dist["APTOS 2019"] + dist["Messidor-2"]
    dist["Persentase"] = dist["Total"] / dist["Total"].sum()
    with kiri:
        st.markdown("#### Distribusi kelas")
        ch = gaya(alt.Chart(dist).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4,
                                           color="#0D9488", size=46)
                  .encode(x=alt.X("Kelas:N", sort=list(dist["Kelas"]), title=None,
                                  axis=alt.Axis(labelAngle=0)),
                          y=alt.Y("Total:Q", title="Jumlah citra"),
                          tooltip=["Kelas", "APTOS 2019", "Messidor-2", "Total",
                                   alt.Tooltip("Persentase:Q", format=".1%")])
                  .properties(height=300))
        st.altair_chart(ch, width="stretch")
    with kanan:
        st.markdown("#### Rincian per dataset")
        t = dist.copy()
        t["Persentase"] = t["Persentase"].map(lambda v: core.persen(v))
        t = t.rename(columns={"APTOS 2019": "APTOS", "Messidor-2": "Messidor", "Persentase": "%"})
        st.dataframe(t, hide_index=True, width="stretch")
        core.catatan("Jumlah di atas adalah data setelah 180 citra duplikat dibuang (dari 5.406 citra). "
                     "Data tidak seimbang: kelas 0 mencapai 54%, sedangkan kelas 3 hanya sekitar "
                     "5%. Karena itu digunakan <i>stratified split</i> dan <i>class weight</i>.")

# ---------------- Pelatihan ----------------
with t2:
    st.markdown("#### Alur penelitian")
    st.markdown(
        '<div class="langkah">'
        '<div><b>1. Data</b>Gabungkan APTOS 2019 dan Messidor-2, eksplorasi, dan buang duplikat.</div>'
        '<div><b>2. Praproses</b><i>Resize</i> 224×224 dan normalisasi ImageNet.</div>'
        '<div><b>3. Split</b><i>Stratified</i> 70:15:15, sebelum augmentasi.</div>'
        '<div><b>4. Latih</b>Augmentasi, <i>class weight</i>, <i>fine-tuning</i> 2 tahap.</div>'
        '<div><b>5. Evaluasi</b>Metrik, uji McNemar, dan Grad-CAM.</div>'
        '</div>', unsafe_allow_html=True)
    st.write("")
    a, b = st.columns(2, gap="large")
    with a:
        st.markdown("#### Konfigurasi pelatihan (identik)")
        st.dataframe(pd.DataFrame({
            "Parameter": ["Bobot awal", "Optimizer", "Learning rate", "Batch size", "Epoch maksimum",
                          "Early stopping", "Fungsi loss", "Fine-tuning", "Augmentasi", "Perangkat"],
            "Nilai": ["Pretrained ImageNet", "AdamW", "1e-4 + ReduceLROnPlateau (×0,5)", "32", "50",
                      "QWK validasi, patience 5", "Weighted cross-entropy",
                      "3 epoch head saja, lalu semua lapisan",
                      "Rotasi ±20°, flip, brightness/contrast, zoom", "Google Colab, GPU T4"],
        }), hide_index=True, width="stretch")
    with b:
        st.markdown("#### Ringkasan pelatihan")
        st.dataframe(pd.DataFrame({
            "Keterangan": ["Berhenti di epoch", "Epoch terbaik", "QWK validasi terbaik",
                           "Jumlah parameter", "Ukuran berkas model"],
            "EfficientNetB0": ["16 (early stopping)", "11", "0,824", "±4,0 juta", "16 MB"],
            "Swin-Tiny": ["25 (early stopping)", "20", "0,884", "±27,5 juta", "110 MB"],
        }), hide_index=True, width="stretch")
        core.catatan("Model yang disimpan adalah model pada epoch dengan QWK validasi tertinggi.")
    st.markdown("#### Kurva pelatihan")
    p1, p2, p3 = st.tabs(["Perbandingan QWK validasi", "EfficientNetB0", "Swin-Tiny"])
    with p1:
        st.image(core.aset("kurva_val_qwk.png"), width=760)
    with p2:
        st.image(core.aset("kurva_effnet.png"), width="stretch")
    with p3:
        st.image(core.aset("kurva_swin.png"), width="stretch")

# ---------------- Hasil ----------------
with t3:
    k = st.columns(4)
    sw, ef = core.MODEL["Swin-Tiny"], core.MODEL["EfficientNetB0"]
    for c, (v, l) in zip(k, [
        (core.angka(sw["qwk"]), "QWK Swin-Tiny (EffNet " + core.angka(ef["qwk"]) + ")"),
        (core.persen(sw["akurasi"]), "akurasi Swin-Tiny (EffNet " + core.persen(ef["akurasi"]) + ")"),
        ("p = 0,0020", "uji McNemar, perbedaan signifikan"),
        ("87%", "kesalahan Swin-Tiny hanya meleset 1 tingkat"),
    ]):
        with c:
            core.statistik(v, l)
    st.write("")
    metrik = [("Accuracy", "akurasi"), ("Precision", "precision"), ("Recall", "recall"),
              ("F1-score", "f1"), ("QWK", "qwk")]
    df_m = pd.DataFrame([{"Model": n, "Metrik": m, "Nilai": core.MODEL[n][k]}
                         for n in NAMA for m, k in metrik])
    PENDEK = ["0 · No DR", "1 · Mild", "2 · Moderate", "3 · Severe", "4 · PDR"]
    df_k = pd.DataFrame([{"Model": n, "Kelas": PENDEK[i],
                          "F1-score": core.MODEL[n]["f1_kelas"][i]}
                         for n in NAMA for i in range(5)])
    a, b = st.columns(2, gap="large")
    with a:
        st.markdown("#### Metrik keseluruhan (macro)")
        st.altair_chart(grafik_kelompok(df_m, "Metrik", "Nilai", [m for m, _ in metrik], "Nilai", ".4f"),
                        width="stretch")
    with b:
        st.markdown("#### F1-score per kelas")
        st.altair_chart(grafik_kelompok(df_k, "Kelas", "F1-score", PENDEK, "F1-score",
                                        ".3f"), width="stretch")
    with st.expander("Lihat dalam bentuk tabel"):
        t = df_m.pivot(index="Metrik", columns="Model", values="Nilai").reindex([m for m, _ in metrik])
        st.dataframe(t.map(lambda v: core.angka(v, 4)), width="stretch")
        t = df_k.pivot(index="Kelas", columns="Model", values="F1-score")
        st.dataframe(t.map(lambda v: core.angka(v)), width="stretch")
    st.markdown("#### Confusion matrix")
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.image(core.aset("cm_effnet.png"), width="stretch")
    with c2:
        st.image(core.aset("cm_swin.png"), width="stretch")
    st.markdown("#### Uji signifikansi McNemar")
    a, b = st.columns([1, 1.3], gap="large")
    with a:
        st.dataframe(pd.DataFrame({"": ["EfficientNetB0 benar", "EfficientNetB0 salah"],
                                   "Swin-Tiny benar": [464, 114], "Swin-Tiny salah": [71, 135]}),
                     hide_index=True, width="stretch")
    with b:
        core.kartu("<p>Dari 185 citra yang hasilnya berbeda, <b>114</b> hanya benar pada Swin-Tiny dan "
                   "<b>71</b> hanya benar pada EfficientNetB0. Statistik χ² = 9,54 dengan "
                   "<i>p-value</i> = 0,0020 (&lt; 0,05), sehingga perbedaan performa kedua model "
                   "<b>signifikan secara statistik</b>.</p>")
    st.markdown("#### Temuan utama")
    for teks in [
        "Swin-Tiny unggul pada seluruh metrik, terutama pada kelas 2 dan 4 (F1 kelas 4: 0,681 vs 0,519).",
        "Kelas 1 (Mild NPDR) paling sulit bagi kedua model karena lesinya sangat kecil pada resolusi 224×224.",
        "Kesalahan Swin-Tiny lebih banyak hanya meleset satu tingkat (86,9% vs 74,3%), sehingga QWK-nya lebih tinggi.",
        "Kedua model menunjukkan gejala overfitting, tetapi QWK data uji Swin-Tiny (0,874) lebih dekat dengan QWK validasinya (0,884) dibandingkan EfficientNetB0 (0,791 dan 0,824).",
    ]:
        st.markdown(f"- {teks}")

# ---------------- Grad-CAM ----------------
with t4:
    st.markdown("Grad-CAM (*Gradient-weighted Class Activation Mapping*) memanfaatkan gradien kelas "
                "prediksi terhadap lapisan akhir model untuk menghasilkan *heatmap* area yang paling "
                "berpengaruh.")
    a, b = st.columns(2, gap="large")
    with a:
        core.kartu('<h4><span class="titik" style="background:#D97706"></span>EfficientNetB0</h4>'
                   "<p>Lapisan target: <code>conv_head</code> (konvolusi terakhir). <i>Heatmap</i> "
                   "cenderung halus dengan perubahan intensitas yang bertahap.</p>")
    with b:
        core.kartu('<h4><span class="titik" style="background:#0D9488"></span>Swin-Tiny</h4>'
                   "<p>Lapisan target: <code>norm2</code> blok terakhir. Keluaran token diubah menjadi "
                   "peta 7×7, sehingga <i>heatmap</i> tampak lebih kotak-kotak dan dapat menyoroti "
                   "beberapa area yang berjauhan.</p>")
    st.image(core.aset("gradcam_per_kelas.png"), caption="Satu contoh data uji per kelas. Baris atas: "
             "citra asli; tengah: EfficientNetB0; bawah: Swin-Tiny (angka = kelas prediksi).",
             width="stretch")
