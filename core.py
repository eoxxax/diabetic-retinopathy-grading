"""
Modul inti web demo: konfigurasi, model, Grad-CAM, dan komponen tampilan bersama.
Semua halaman (folder halaman/) mengambil fungsi dari sini.
"""
import hashlib
import io
import os

import numpy as np
import streamlit as st
import timm
import torch
import torchvision.transforms as T
from PIL import Image, ImageStat, UnidentifiedImageError
from pytorch_grad_cam import GradCAM
from pytorch_grad_cam.utils.image import show_cam_on_image
from pytorch_grad_cam.utils.model_targets import ClassifierOutputTarget

# ---------------- Konfigurasi (harus sama dengan saat training) ----------------
ROOT = os.path.dirname(os.path.abspath(__file__))
FOLDER_MODEL = os.path.join(ROOT, "models")
HF_REPO_MODEL = "nailaheko/diabetic-retinopathy-models"
FOLDER_ASET = os.path.join(ROOT, "assets")
IMG_SIZE = 224
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]
FORMAT_DIIZINKAN = ["png", "jpg", "jpeg"]
BATAS_GELAP = 20          # sama dengan ambang EDA di notebook

MODEL = {
    "EfficientNetB0": {
        "timm": "efficientnet_b0", "file": "efficientnetb0_best.pt",
        "jenis": "CNN", "warna": "#D97706", "param": "±4,0 juta", "ukuran": "16 MB",
        "akurasi": 0.6824, "precision": 0.5385, "recall": 0.5586, "f1": 0.5438, "qwk": 0.7912,
        "f1_kelas": [0.867, 0.326, 0.579, 0.429, 0.519],
        "epoch_terbaik": 11, "berhenti": 16, "val_qwk": 0.824,
    },
    "Swin-Tiny": {
        "timm": "swin_tiny_patch4_window7_224", "file": "vit_best.pt",
        "jenis": "Vision Transformer", "warna": "#0D9488", "param": "±27,5 juta", "ukuran": "110 MB",
        "akurasi": 0.7372, "precision": 0.6378, "recall": 0.6716, "f1": 0.6455, "qwk": 0.8742,
        "f1_kelas": [0.867, 0.438, 0.728, 0.513, 0.681],
        "epoch_terbaik": 20, "berhenti": 25, "val_qwk": 0.884,
    },
}

# nama, nama Indonesia, ringkasan, warna teks, warna latar
KELAS = [
    ("No DR", "Tidak ada DR", "Tidak ditemukan tanda diabetic retinopathy.", "#15803D", "#DCFCE7"),
    ("Mild NPDR", "NPDR ringan", "Umumnya hanya ditemukan mikroaneurisma.", "#4D7C0F", "#ECFCCB"),
    ("Moderate NPDR", "NPDR sedang",
     "Lebih dari sekadar mikroaneurisma: perdarahan, eksudat, atau cotton wool spot.",
     "#A16207", "#FEF9C3"),
    ("Severe NPDR", "NPDR berat",
     "Kelainan meluas sesuai aturan 4-2-1, tanpa tanda proliferatif.", "#C2410C", "#FFEDD5"),
    ("Proliferative DR", "DR proliferatif",
     "Muncul pembuluh darah baru (neovaskularisasi) atau perdarahan vitreus/preretina.",
     "#B91C1C", "#FEE2E2"),
]

# Penjelasan lebih rinci untuk setiap kelas (dipakai di halaman Klasifikasi & Edukasi)
DETAIL_KELAS = [
    {"ciri": "Retina tampak normal: pembuluh darah, optic disc, dan makula tanpa lesi.",
     "arti": "Model tidak menemukan tanda DR pada citra ini.",
     "saran": "Penyandang diabetes tetap dianjurkan menjalani pemeriksaan mata rutin."},
    {"ciri": "Mikroaneurisma, yaitu tonjolan kecil pada dinding kapiler yang tampak sebagai "
             "titik merah sangat kecil.",
     "arti": "Tahap paling awal DR. Biasanya belum mengganggu penglihatan.",
     "saran": "Kontrol gula darah dan pemeriksaan mata berkala sesuai anjuran dokter."},
    {"ciri": "Perdarahan berbentuk titik atau bercak, eksudat keras (bercak kuning), "
             "cotton wool spot, atau pelebaran vena, tetapi belum memenuhi kriteria berat.",
     "arti": "Kerusakan pembuluh darah retina sudah lebih luas dari tahap ringan.",
     "saran": "Perlu evaluasi oleh dokter spesialis mata."},
    {"ciri": "Aturan 4-2-1: perdarahan banyak di 4 kuadran, venous beading di 2 kuadran, "
             "atau IRMA jelas di 1 kuadran, tanpa neovaskularisasi.",
     "arti": "Risiko berkembang menjadi DR proliferatif tinggi.",
     "saran": "Perlu segera dirujuk ke dokter spesialis mata."},
    {"ciri": "Pembuluh darah baru yang rapuh (neovaskularisasi) pada optic disc atau retina, "
             "dapat disertai perdarahan vitreus. Bekas terapi laser juga sering terlihat.",
     "arti": "Tahap paling parah dan berisiko menyebabkan kebutaan.",
     "saran": "Perlu penanganan segera oleh dokter spesialis mata."},
]

transform = T.Compose([
    T.Resize((IMG_SIZE, IMG_SIZE)),
    T.ToTensor(),
    T.Normalize(IMAGENET_MEAN, IMAGENET_STD),
])


# ---------------- Format angka (desimal koma) ----------------
def persen(x, d=1):
    return f"{x * 100:.{d}f}".replace(".", ",") + "%"


def angka(x, d=3):
    return f"{x:.{d}f}".replace(".", ",")


def aset(nama):
    return os.path.join(FOLDER_ASET, nama)


# ---------------- Model & Grad-CAM ----------------
def path_model(nama):
    """Pakai file lokal di folder models/ kalau ada; kalau tidak, unduh dari Hugging Face."""
    lokal = os.path.join(FOLDER_MODEL, MODEL[nama]["file"])
    if os.path.exists(lokal):
        return lokal
    from huggingface_hub import hf_hub_download
    return hf_hub_download(repo_id=HF_REPO_MODEL, filename=MODEL[nama]["file"])


def model_tersedia():
    return list(MODEL)


def reshape_transform_swin(tensor, height=7, width=7):
    # timm baru: (B, H, W, C); timm lama: (B, H*W, C) -> ubah ke (B, C, H, W)
    if tensor.dim() == 3:
        tensor = tensor.reshape(tensor.size(0), height, width, tensor.size(-1))
    return tensor.permute(0, 3, 1, 2)


@st.cache_resource(show_spinner="Memuat model...")
def load_model(nama):
    model = timm.create_model(MODEL[nama]["timm"], pretrained=False, num_classes=len(KELAS))
    model.load_state_dict(torch.load(path_model(nama), map_location="cpu"))
    model.eval()
    if nama == "Swin-Tiny":
        cam = GradCAM(model=model, target_layers=[model.layers[-1].blocks[-1].norm2],
                      reshape_transform=reshape_transform_swin)
    else:
        cam = GradCAM(model=model, target_layers=[model.conv_head])
    return model, cam


def buka_citra(data):
    """Kembalikan citra RGB, atau None jika isi berkas bukan citra yang dapat dibaca."""
    try:
        img = Image.open(io.BytesIO(data))
        img.verify()
        return Image.open(io.BytesIO(data)).convert("RGB")
    except (UnidentifiedImageError, OSError, SyntaxError):
        return None


@st.cache_data(show_spinner=False, max_entries=30)
def analisis(data, nama):
    """Prediksi + peta Grad-CAM. Di-cache per berkas agar tidak dihitung ulang."""
    img = buka_citra(data)
    model, cam = load_model(nama)
    x = transform(img).unsqueeze(0)
    with torch.no_grad():
        prob = torch.softmax(model(x), dim=1)[0].numpy()
    kelas = int(prob.argmax())
    peta = cam(input_tensor=x, targets=[ClassifierOutputTarget(kelas)])[0]
    return prob, kelas, peta


def overlay(img, peta, bobot_citra=0.5):
    rgb = np.asarray(img.resize((IMG_SIZE, IMG_SIZE)), dtype=np.float32) / 255.0
    return show_cam_on_image(rgb, peta, use_rgb=True, image_weight=bobot_citra)


def info_citra(img, data, nama_berkas):
    kecerahan = ImageStat.Stat(img.convert("L")).mean[0]
    return {
        "nama": nama_berkas,
        "resolusi": f"{img.width}×{img.height} piksel",
        "ukuran": f"{len(data) / 1024:,.0f} KB".replace(",", "."),
        "kecerahan": kecerahan,
        "kecil": min(img.size) < IMG_SIZE,
        "gelap": kecerahan < BATAS_GELAP,
        "hash": hashlib.md5(data).hexdigest()[:10],
    }


# ---------------- Komponen tampilan ----------------
CSS = """
<style>
.block-container {padding-top: 3.2rem; max-width: 1180px;}
h1, h2, h3 {letter-spacing: -0.01em;}
.hero {background: linear-gradient(120deg, #0F766E 0%, #0E7490 100%); color: #FFFFFF;
       padding: 2rem 2.2rem; border-radius: 20px; margin-bottom: 1.4rem;}
.hero h1 {color: #FFFFFF; font-size: 2.1rem; margin: 0 0 .45rem 0; padding: 0; line-height: 1.2;}
.hero p {color: #E6FFFB; margin: 0; font-size: 1.05rem; max-width: 760px;}
.hero .chip {display: inline-block; background: rgba(255,255,255,.18); color: #FFFFFF;
       padding: .22rem .75rem; border-radius: 999px; font-size: .8rem; margin: .9rem .4rem 0 0;}
.hero.kecil {padding: 1.4rem 1.8rem;}
.hero.kecil h1 {font-size: 1.6rem;}
.kartu {background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 16px;
       padding: 1.1rem 1.25rem; box-shadow: 0 2px 10px rgba(15, 23, 42, .05); margin-bottom: .8rem;}
.kartu h3 {margin: 0 0 .25rem 0; font-size: 1.1rem; color: #0F172A; padding: 0;}
.kartu h4 {margin: 0 0 .35rem 0; font-size: 1rem; color: #0F172A; padding: 0;}
.kartu p, .kartu li {color: #334155; font-size: .93rem; margin-bottom: .3rem;}
.kartu .sub {color: #64748B; font-size: .85rem; margin-bottom: .7rem;}
.statistik {background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 16px;
       padding: 1rem 1.2rem; text-align: left; box-shadow: 0 2px 10px rgba(15,23,42,.04);
       min-height: 112px;}
.statistik .nilai {font-size: 1.9rem; font-weight: 800; color: #0F172A; line-height: 1.1;}
.statistik .label {font-size: .85rem; color: #64748B; margin-top: .2rem;}
.badge {display: inline-block; padding: .32rem .85rem; border-radius: 999px;
       font-weight: 700; font-size: .95rem;}
.yakin {font-size: 2rem; font-weight: 800; color: #0F172A; line-height: 1.1; margin-top: .6rem;}
.yakin span {font-size: .85rem; font-weight: 500; color: #64748B; display: block;}
.titik {display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: .4rem;}
.bar-baris {display: flex; align-items: center; gap: .6rem; margin: .32rem 0; font-size: .85rem;}
.bar-label {width: 132px; color: #334155; flex-shrink: 0;}
.bar-luar {flex: 1; background: #F1F5F9; border-radius: 999px; height: 10px; overflow: hidden;}
.bar-isi {height: 10px; border-radius: 999px;}
.bar-nilai {width: 52px; text-align: right; color: #334155; font-variant-numeric: tabular-nums;}
.ringkas {border-radius: 14px; padding: .9rem 1.2rem; margin: .4rem 0 1rem 0; border: 1px solid;}
.langkah {display: flex; gap: .8rem; flex-wrap: wrap; margin-bottom: 1.2rem;}
[data-testid="stHeaderActionElements"] {display: none !important;}
[data-testid="stFileUploaderDropzoneInstructions"] {display: none !important;}
.sumber {font-size: .78rem; color: #64748B; margin-top: -.4rem; margin-bottom: .6rem;}
.langkah div {background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 14px;
       padding: .85rem 1rem; flex: 1; min-width: 160px; font-size: .9rem; color: #334155;}
.langkah b {color: #0F766E; display: block; margin-bottom: .15rem; font-size: .95rem;}
.legenda {display: flex; align-items: center; gap: .5rem; font-size: .8rem; color: #475569;}
.legenda .grad {height: 10px; width: 140px; border-radius: 999px;
       background: linear-gradient(90deg, #00007F, #0080FF, #7FFF7F, #FFFF00, #FF0000);}
.catatan {background: #F0F9FF; border: 1px solid #BAE6FD; color: #075985; border-radius: 12px;
       padding: .75rem 1rem; font-size: .9rem; margin: .4rem 0 .8rem 0;}
.kaki {margin-top: 2.5rem; padding-top: 1rem; border-top: 1px solid #E2E8F0;
       color: #64748B; font-size: .82rem; text-align: center;}
</style>
"""


def pasang_css():
    st.markdown(CSS, unsafe_allow_html=True)


def hero(judul, teks, chips=(), kecil=False):
    c = "".join(f'<span class="chip">{x}</span>' for x in chips)
    st.markdown(f'<div class="hero{" kecil" if kecil else ""}"><h1>{judul}</h1><p>{teks}</p>{c}</div>',
                unsafe_allow_html=True)


def kartu(isi_html):
    st.markdown(f'<div class="kartu">{isi_html}</div>', unsafe_allow_html=True)


def statistik(nilai, label):
    st.markdown(f'<div class="statistik"><div class="nilai">{nilai}</div>'
                f'<div class="label">{label}</div></div>', unsafe_allow_html=True)


def catatan(teks):
    st.markdown(f'<div class="catatan">{teks}</div>', unsafe_allow_html=True)


def badge(kelas):
    nama, _, _, warna, latar = KELAS[kelas]
    return (f'<span class="badge" style="color:{warna};background:{latar};">'
            f'{kelas} &middot; {nama}</span>')


def bar_probabilitas(prob, kelas_pred):
    baris = []
    for i, (nama, _, _, warna, _) in enumerate(KELAS):
        tebal = "font-weight:700;" if i == kelas_pred else ""
        baris.append(
            f'<div class="bar-baris"><div class="bar-label" style="{tebal}">{i} &middot; {nama}</div>'
            f'<div class="bar-luar"><div class="bar-isi" style="width:{prob[i] * 100:.1f}%;'
            f'background:{warna};"></div></div>'
            f'<div class="bar-nilai" style="{tebal}">{persen(prob[i])}</div></div>')
    return "".join(baris)


def kaki():
    st.markdown('<div class="kaki">Purwarupa web demo skripsi · Klasifikasi tingkat keparahan '
                '<i>diabetic retinopathy</i> menggunakan EfficientNetB0 dan Swin-Tiny<br>'
                'Hanya untuk demonstrasi akademik, bukan alat diagnosis medis.</div>',
                unsafe_allow_html=True)


# ---------------- Sumber gambar ----------------
APTOS = "APTOS 2019 Blindness Detection (Kaggle)"
FILE_KELAS = ["976082127e2a", "36677b70b1ef", "47b756014447", "0f96c358a250", "3ccf96c1dd6d"]


def sumber(teks):
    st.markdown(f'<div class="sumber">Sumber: {teks}</div>', unsafe_allow_html=True)
