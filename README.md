# IsyaratKu — SIBI Alphabet Recognition System
### Deep Learning-Based Indonesian Sign Language Classification with Soft Voting Ensemble & Grad-CAM

[![Python 3.13](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/downloads/)
[![PyTorch](https://img.shields.io/badge/PyTorch-Deep%20Learning-ee4c2c.svg)](https://pytorch.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Web%20App-FF4B4B.svg)](https://streamlit.io/)
[![GitHub Repo](https://img.shields.io/badge/GitHub-Repository-181717?logo=github)](https://github.com/Akhmadani/ML_UAP_Akhmadani-Bahaillah_Indonesian-Sign-Language-SIBI-Alphabet-Classification)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

<div align="center">
  <img src="https://img.shields.io/badge/Ensemble%20Accuracy-98.61%25-0F5C52" alt="Ensemble Accuracy">
  <img src="https://img.shields.io/badge/Models-2%20%2B%20Ensemble-245F80" alt="Models">
  <img src="https://img.shields.io/badge/Classes-24%20Static%20Letters-8E501E" alt="Classes">
  <img src="https://img.shields.io/badge/Dataset-5%2C280%20Images-brightgreen" alt="Dataset Size">
</div>

---

## Table of Contents
- [Overview](#overview)
- [Dataset](#dataset)
- [Models Architecture](#models-architecture)
- [Performance Comparison](#performance-comparison)
- [Error Analysis & Explainability](#error-analysis--explainability)
- [Comprehensive Model Comparison](#comprehensive-model-comparison)
- [Key Features](#key-features)
- [Installation](#installation)
- [Usage](#usage)
- [Live Demo](#live-demo)
- [Project Structure](#project-structure)
- [Technologies Used](#technologies-used)
- [Future Improvements](#future-improvements)
- [References](#references)
- [Contributors](#contributors)
- [License](#license)
- [Quick Stats](#quick-stats)

---

## Overview

**IsyaratKu** adalah aplikasi web pengenalan **24 huruf alfabet statis Sistem Isyarat Bahasa Indonesia (SIBI)** berbasis *deep learning* menggunakan PyTorch dan Streamlit. Sistem menggabungkan efisiensi **MobileNetV2** dengan kedalaman ekstraksi fitur **ResNet50** melalui metode **Soft Voting Ensemble (50:50)**, serta dilengkapi visualisasi **Grad-CAM** dan kamus visual 24 huruf untuk memudahkan pengguna memahami area tangan yang memengaruhi keputusan model.

### Academic Context
- **Course:** Machine Learning — Semester 7
- **Institution:** Universitas Muhammadiyah Malang (UMM)
- **Program:** Informatika
- **Student:** Akhmadani Bahaillah (`202310370311342`)
- **Project Type:** Ujian Akhir Praktikum (UAP)

### Project Highlights
- Soft Voting Ensemble (50:50) yang menggabungkan MobileNetV2 dan ResNet50 dengan akurasi uji **98,61%**
- Pengenalan 24 huruf statis SIBI (`A–Y`, tanpa `J` dan `Z` karena keduanya membutuhkan gerakan dinamis)
- Visualisasi **Grad-CAM** murni berbasis NumPy (tanpa ketergantungan OpenCV / `libGL`) agar kompatibel penuh di CPU Streamlit Cloud
- Optimasi bobot deployment ResNet50 menggunakan format **FP16** (`resnet50_sibi_fp16.pth`) yang otomatis dikonversi ke FP32 saat inferensi CPU
- Antarmuka web multi-halaman responsif: Beranda, Deteksi Langsung, Peta Fokus Grad-CAM, Kamus Visual, Evaluasi & Akurasi, serta Arsitektur Sistem

---

## Dataset

### Dataset Information
- **Source:** [Kaggle — Sistem Isyarat Bahasa Indonesia (SIBI) Dataset](https://www.kaggle.com/datasets/alvinbintang/sibi-dataset)
- **Total Clean Images:** 5.280 citra
- **Classes:** 24 huruf statis (`A, B, C, D, E, F, G, H, I, K, L, M, N, O, P, Q, R, S, T, U, V, W, X, Y`)
- **Excluded Letters:** `J` dan `Z` (huruf dinamis berbasis urutan gerak)
- **Input Size:** `224 × 224` RGB
- **Normalization (ImageNet):**
  - `mean`: `[0.485, 0.456, 0.406]`
  - `std`: `[0.229, 0.224, 0.225]`

### Data Quality Audit
Berdasarkan `models/sibi_meta.json`:
| Pemeriksaan | Jumlah Dihapus |
| :--- | :---: |
| Duplicate images | `0` |
| Cross-class duplicates | `0` |
| Corrupt images | `0` |

### Split Distribution

| Split | Jumlah Citra | Persentase |
| :--- | :---: | :---: |
| **Train** | 3.696 | 70% |
| **Validation** | 792 | 15% |
| **Test** | 792 | 15% |
| **Total** | **5.280** | **100%** |

```text
Train (70%)       ███████████████████████████████████
Validation (15%)  ███████▌
Test (15%)        ███████▌
```

### Dataset Visualizations

#### Class Distribution
![Distribusi Dataset SIBI](reports/eda_distribution.png)

#### Sample Images
![Contoh Sampel Dataset SIBI](reports/eda_samples.png)

---

## Models Architecture

Seluruh model menggunakan pipeline prapemrosesan yang konsisten pada `model_utils.py`: koreksi orientasi EXIF ke RGB, opsi *mirror* horizontal dan *center-crop* persegi, `Resize(224, 224)`, `ToTensor()`, lalu normalisasi ImageNet. Struktur *classifier head* direkonstruksi dinamis dari `state_dict` dengan `head_hidden_dim = 256` (konfigurasi bawaan: `Dropout(0.3) → Linear(in_features, 256) → ReLU → Dropout(0.2) → Linear(256, 24)`).

### 1. MobileNetV2
- **Backbone:** `torchvision.models.mobilenet_v2`
- **Classifier Head:** `model.classifier` → 24 kelas
- **Grad-CAM Target Layer:** `features[-1]`
- **Weights File (deployed):** `models/mobilenetv2_sibi.pth`
- **Parameters:** `2.557.976`
- **Model Size:** `10,48 MB`
- **Key Advantage:** Ringan, cepat di CPU, cocok untuk perangkat dengan sumber daya terbatas.

```text
Input (224x224x3)
    ↓
MobileNetV2 Backbone (features, Grad-CAM: features[-1])
    ↓
Custom Classifier Head (hidden_dim = 256)
    ↓
Logits → Softmax (24 classes)
```

### 2. ResNet50
- **Backbone:** `torchvision.models.resnet50`
- **Classifier Head:** `model.fc` → 24 kelas
- **Grad-CAM Target Layer:** `layer4[-1]`
- **Weights File (deployed):** `models/resnet50_sibi_fp16.pth` *(FP16, dikonversi otomatis ke FP32 di CPU saat startup)*
- **Full Weights File (arsip lokal):** `models/resnet50_sibi.pth` *(diabaikan oleh `.gitignore` agar repositori tetap di bawah batas 100 MB per file GitHub)*
- **Parameters:** `24.038.744`
- **Model Size:** `96,47 MB` *(ukuran checkpoint FP32 sesuai metadata)*
- **Key Advantage:** Representasi fitur spasial lebih dalam; menjadi **model tunggal terbaik** pada data uji.

```text
Input (224x224x3)
    ↓
ResNet50 Backbone (layer4, Grad-CAM: layer4[-1])
    ↓
Custom FC Head (hidden_dim = 256)
    ↓
Logits → Softmax (24 classes)
```

### 3. Soft Voting Ensemble (50:50)
Kedua model dijalankan secara paralel pada citra masukan yang sama, lalu distribusi probabilitas softmax dirata-ratakan secara seimbang:

$$P_{\text{ensemble}}(y \mid x) = 0.5 \cdot P_{\text{MobileNetV2}}(y \mid x) + 0.5 \cdot P_{\text{ResNet50}}(y \mid x)$$

$$\hat{y} = \arg\max_{c \in \{1,\dots,24\}} P_{\text{ensemble}}(c \mid x)$$

- **Total Parameters:** `26.596.720`
- **Combined Size (FP32 metadata):** `106,95 MB` *(deployment memakai ResNet50 FP16)*

---

## Performance Comparison

### Overall Test Set Metrics (792 Citra Uji)

| Model | Test Accuracy | Macro Precision | Macro Recall | Macro F1 | Weighted F1 | Test Loss | Inferensi (ms/img) | Params | Size (MB) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **MobileNetV2** | 97,85% | 97,92% | 97,85% | 97,85% | 97,85% | 0,1170 | 201,398 | 2.557.976 | 10,48 |
| **ResNet50** | 98,11% | 98,18% | 98,11% | 98,11% | 98,11% | 0,1032 | 293,965 | 24.038.744 | 96,47* |
| **Ensemble (Soft Voting 50:50)** | **98,61%** | **98,66%** | **98,61%** | **98,61%** | **98,61%** | **0,1027** | 495,363 | 26.596.720 | 106,95* |

*\*Ukuran file checkpoint FP32 sesuai catatan `models/sibi_meta.json`. Pada deployment GitHub dan Streamlit Community Cloud, bobot ResNet50 yang digunakan adalah versi terkompresi `models/resnet50_sibi_fp16.pth`.*

### Visual Accuracy Comparison

```text
Test Accuracy (skala visual 94% - 100%)
MobileNetV2               ███████████████████████████████       97,85%
ResNet50                  █████████████████████████████████     98,11%
Soft Voting Ensemble      █████████████████████████████████████ 98,61%
```

Penggabungan **Soft Voting 50:50** meningkatkan akurasi uji sebesar **+0,76 poin persentase** dibandingkan MobileNetV2 dan **+0,50 poin persentase** dibandingkan ResNet50, sekaligus menurunkan *Test Loss* menjadi **0,1027**.

### Training Curves Comparison
![Perbandingan Kurva Training](reports/training_curves_comparison.png)

### Per-Class F1-Score Comparison
![Perbandingan F1 per Kelas](reports/f1_per_class.png)

---

## Error Analysis & Explainability

### Confusion Matrices
Matriks konfusi digunakan untuk mengamati pola salah klasifikasi antarhuruf yang memiliki kemiripan postur tangan pada data uji:

![Confusion Matrices](reports/confusion_matrices.png)

### Grad-CAM Comparison
Grad-CAM dihitung dari *forward hook* pada layer konvolusi terakhir masing-masing arsitektur (`features[-1]` pada MobileNetV2 dan `layer4[-1]` pada ResNet50), kemudian dipetakan dengan *colormap* Jet berbasis NumPy dan ditumpangkan di atas citra asli untuk memverifikasi fokus model pada bentuk jari dan telapak tangan.

![Perbandingan Grad-CAM](reports/gradcam_comparison.png)

Detail angka evaluasi lengkap per model dan per kelas juga dapat ditinjau melalui file `models/model_comparison.csv`, `models/model_comparison.json`, serta `reports/split_summary.json`.

---

## Comprehensive Model Comparison

| Model | Kelebihan | Keterbatasan | Cocok Untuk |
| :--- | :--- | :--- | :--- |
| **MobileNetV2** | • Ukuran paling kecil (`10,48 MB`)<br>• Waktu inferensi tercepat (`201,398 ms/img`)<br>• Parameter ringan (`2,56M`) | • Akurasi uji paling rendah di antara ketiga skema (`97,85%`)<br>• *Test Loss* tertinggi (`0,1170`) | Inferensi cepat dan perangkat dengan memori terbatas |
| **ResNet50** | • Model tunggal terbaik (`98,11%`)<br>• *Test Loss* lebih rendah (`0,1032`)<br>• Representasi fitur spasial lebih dalam | • Parameter jauh lebih besar (`24,04M`)<br>• Ukuran FP32 besar (`96,47 MB`, sehingga memakai FP16 saat *deploy*) | Skenario satu model saat akurasi tinggi diprioritaskan |
| **Soft Voting Ensemble (50:50)** | • Akurasi & Macro F1 tertinggi (`98,61%`)<br>• *Test Loss* terendah (`0,1027`)<br>• Lebih stabil karena menggabungkan prediksi dua arsitektur berbeda | • Waktu inferensi merupakan penjumlahan dua model (`495,363 ms/img`)<br>• Total parameter lebih besar (`26,60M`) | Aplikasi utama **IsyaratKu** untuk hasil klasifikasi paling andal |

---

## Key Features

### 1. Beranda (`?page=home`)
- Ringkasan proyek, galeri cepat huruf demo yang terhubung langsung ke halaman Grad-CAM, statistik utama dari `sibi_meta.json`, cuplikan 8 huruf kamus, serta perbandingan visual akurasi ketiga skema model.

### 2. Deteksi Huruf Langsung (`?page=detect`)
- Deteksi melalui kamera perangkat maupun sampel/unggahan gambar dengan panduan kotak ROI (*Region of Interest*).
- Opsi pemrosesan gambar (*mirror* dan *center-crop*), skor probabilitas prediksi per model, kotak perangkai huruf menjadi kata, serta riwayat log deteksi.

### 3. Peta Fokus Grad-CAM (`?page=gradcam`)
- Analisis gambar tangan secara mendalam lengkap dengan *heatmap* overlay Grad-CAM pada MobileNetV2 maupun ResNet50 untuk melihat bagian jari mana yang paling menentukan prediksi.

### 4. Kamus Alfabet Visual (`?page=dictionary`)
- Panduan lengkap 24 huruf statis (`A–Y`, tanpa `J` dan `Z`), lengkap dengan thumbnail visual dari `assets/alphabet/`, langkah pembentukan pose jari, dan catatan pasangan huruf yang sering tertukar.

### 5. Evaluasi & Akurasi (`?page=evaluation`)
- Visualisasi matriks konfusi, perbandingan metrik antarmodel, serta analisis performa 24 kelas langsung dari artefak evaluasi.

### 6. Arsitektur Sistem (`?page=architecture`)
- Dokumentasi visual alur Soft Voting Ensemble, spesifikasi arsitektur model, dan ringkasan pembagian dataset.

---

## Installation

### Prerequisites
- Python **3.13**
- `pip` atau **PDM** package manager
- RAM minimal 4 GB direkomendasikan untuk menjalankan dua model PyTorch di CPU

### Step 1: Clone Repository
```bash
git clone [https://github.com/Akhmadani/ML_UAP_Akhmadani-Bahaillah_Indonesian-Sign-Language-SIBI-Alphabet-Classification.git](https://github.com/Akhmadani/ML_UAP_Akhmadani-Bahaillah_Indonesian-Sign-Language-SIBI-Alphabet-Classification.git)
cd ML_UAP_Akhmadani-Bahaillah_Indonesian-Sign-Language-SIBI-Alphabet-Classification
```

### Step 2: Install Dependencies

**Menggunakan PDM:**
```bash
pip install pdm
pdm install
```

**Menggunakan pip:**
```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

### Step 3: Verifikasi File Model
Pastikan file berikut tersedia di dalam folder `models/`:
- `models/mobilenetv2_sibi.pth`
- `models/resnet50_sibi_fp16.pth`
- `models/sibi_meta.json`
- `models/model_comparison.csv`
- `models/model_comparison.json`

---

## Usage

### Menjalankan Aplikasi Secara Lokal

**Menggunakan PDM:**
```bash
pdm run streamlit run app.py
```

**Menggunakan pip / environment aktif:**
```bash
streamlit run app.py
```

Aplikasi akan terbuka di browser pada alamat `http://localhost:8501`.

### Contoh Inferensi Programatis (`model_utils.py`)
```python
from PIL import Image
from model_utils import (
    load_metadata,
    load_model,
    make_transform,
    preprocess_pil,
    predict_single_model,
)

# 1. Muat metadata & transformasi
meta = load_metadata()
classes = meta["class_names"]
num_classes = meta["num_classes"]
hidden_dim = meta["head_hidden_dim"]

transform = make_transform(
    img_size=meta["img_size"],
    mean=meta["mean"],
    std=meta["std"],
)

# 2. Muat kedua model (FP16 pada ResNet50 otomatis dikonversi ke FP32 di CPU)
mnet_model, mnet_layer, mnet_device = load_model(
    "mobilenetv2", meta["models"]["mobilenetv2"]["weights_file"], num_classes, hidden_dim
)
res_model, res_layer, res_device = load_model(
    "resnet50", meta["models"]["resnet50"]["weights_file"], num_classes, hidden_dim
)

# 3. Prapemrosesan citra masukan
pil_img = preprocess_pil(Image.open("assets/alphabet/A.jpg"), mirror=False, center_crop=False)
img_tensor = transform(pil_img)

# 4. Prediksi & Soft Voting Ensemble (50:50)
probs_mnet, ms_mnet, _ = predict_single_model(mnet_model, mnet_layer, mnet_device, img_tensor)
probs_res, ms_res, _ = predict_single_model(res_model, res_layer, res_device, img_tensor)

probs_ens = 0.5 * probs_mnet + 0.5 * probs_res
pred_idx = int(probs_ens.argmax())

print(f"Prediksi Huruf : {classes[pred_idx]}")
print(f"Confidence     : {probs_ens[pred_idx]:.2%}")
print(f"Total Latensi  : {ms_mnet + ms_res:.2f} ms")
```

---

## Live Demo

Deployment aplikasi di **Streamlit Community Cloud** terhubung ke repositori ini dengan konfigurasi:
- **Repository:** [Akhmadani/ML_UAP_Akhmadani-Bahaillah_Indonesian-Sign-Language-SIBI-Alphabet-Classification](https://github.com/Akhmadani/ML_UAP_Akhmadani-Bahaillah_Indonesian-Sign-Language-SIBI-Alphabet-Classification)
- **Branch:** `main`
- **Main file path:** `app.py`

---

## Project Structure

```text
ML_UAP_Akhmadani-Bahaillah_Indonesian-Sign-Language-SIBI-Alphabet-Classification/
├── .streamlit/
│   └── config.toml                    # Konfigurasi tema & tampilan Streamlit
├── assets/
│   ├── alphabet/                      # Thumbnail 24 huruf statis (A.jpg – Y.jpg tanpa J & Z)
│   ├── logo.png                       # Logo merek IsyaratKu
│   └── ui/
│       ├── hero_bg.jpg                # Latar belakang hero Beranda
│       ├── sample_A.jpg
│       ├── sample_B.jpg
│       ├── sample_C.jpg
│       └── sample_D.jpg
├── models/
│   ├── mobilenetv2_sibi.pth           # Bobot model MobileNetV2
│   ├── resnet50_sibi_fp16.pth         # Bobot model ResNet50 terkompresi FP16 (deployment)
│   ├── sibi_meta.json                 # Metadata kelas, normalisasi, file bobot & metrik
│   ├── model_comparison.csv           # Tabel perbandingan performa model
│   └── model_comparison.json          # Perbandingan performa model format JSON
├── reports/
│   ├── confusion_matrices.png         # Visualisasi confusion matrix
│   ├── eda_distribution.png           # Grafik distribusi dataset
│   ├── eda_samples.png                # Sampel citra hasil EDA
│   ├── f1_per_class.png               # Grafik F1-score per kelas
│   ├── gradcam_comparison.png         # Perbandingan visual Grad-CAM
│   ├── split_summary.json             # Ringkasan pembagian dataset
│   └── training_curves_comparison.png # Kurva akurasi dan loss saat pelatihan
├── .gitignore                         # Mengecualikan dataset/, .venv/, *.pdf, dan resnet50_sibi.pth (FP32)
├── app.py                             # Entry point utama aplikasi Streamlit
├── views.py                           # Logika tampilan halaman internal aplikasi
├── ui_styles.py                       # Desain CSS, navigasi, footer, dan layout Beranda
├── model_utils.py                     # Loader model, preprocessing, inferensi, dan Grad-CAM
├── sibi_guide_data.py                 # Data panduan postur jari & huruf mirip untuk Kamus
├── generate_thumbnails.py             # Skrip pembuat thumbnail huruf kamus
├── train.ipynb                        # Notebook pelatihan & evaluasi model
├── pyproject.toml                     # Konfigurasi proyek PDM
├── pdm.lock                           # Lockfile dependensi PDM
├── requirements.txt                   # Daftar dependensi untuk pip / Streamlit Cloud
└── README.md                          # Dokumentasi proyek
```

*Catatan: Folder `dataset/`, arsip `*.zip`, virtual environment `.venv/`, file `*.pdf`, serta checkpoint penuh `models/resnet50_sibi.pth` (FP32) disimpan hanya secara lokal dan dikecualikan melalui `.gitignore`.*

---

## Technologies Used

- **Deep Learning & Vision:** PyTorch, torchvision, Pillow (PIL)
- **Web Framework:** Streamlit
- **Data & Numerics:** NumPy, Pandas
- **Explainability:** Grad-CAM kustom berbasis PyTorch hooks & NumPy Jet colormap (tanpa OpenCV)
- **Package Management:** PDM (`pyproject.toml`, `pdm.lock`) & `pip` (`requirements.txt`)

---

## Future Improvements

1. Menambahkan dukungan klasifikasi huruf dinamis **`J`** dan **`Z`** berbasis video atau urutan *frame* (LSTM / 3D CNN / landmark tangan).
2. Mengintegrasikan pelacakan tangan otomatis (misalnya MediaPipe Hands) agar ROI tidak harus berada di tengah kotak panduan secara manual.
3. Mengoptimalkan latensi inferensi ensemble dengan ONNX Runtime atau kuantisasi dinamis CPU.
4. Menambahkan mode latihan eja kata (*spelling practice*) dan umpan balik real-time untuk pembelajar SIBI.
5. Menambahkan pengujian otomatis (*unit test*) untuk pipeline preprocessing dan validasi metadata model.

---

## References

- **Dataset:** Alvin Bintang. *SIBI Dataset*. Kaggle. [https://www.kaggle.com/datasets/alvinbintang/sibi-dataset](https://www.kaggle.com/datasets/alvinbintang/sibi-dataset)
- **MobileNetV2:** Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., & Chen, L.-C. (2018). *MobileNetV2: Inverted Residuals and Linear Bottlenecks*. CVPR.
- **ResNet:** He, K., Zhang, X., Ren, S., & Sun, J. (2016). *Deep Residual Learning for Image Recognition*. CVPR.
- **Grad-CAM:** Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., & Batra, D. (2017). *Grad-CAM: Visual Explanations from Deep Networks via Gradient-based Localization*. ICCV.
- **PyTorch:** [https://pytorch.org/docs/stable/](https://pytorch.org/docs/stable/)
- **Streamlit:** [https://docs.streamlit.io/](https://docs.streamlit.io/)

---

## Contributors

- **Akhmadani Bahaillah** — NIM: `202310370311342`
  - Program Studi Informatika, Universitas Muhammadiyah Malang (UMM)
  - GitHub: [@Akhmadani](https://github.com/Akhmadani)
  - Repository: [ML_UAP_Akhmadani-Bahaillah_Indonesian-Sign-Language-SIBI-Alphabet-Classification](https://github.com/Akhmadani/ML_UAP_Akhmadani-Bahaillah_Indonesian-Sign-Language-SIBI-Alphabet-Classification)

---

## License

Proyek ini dirilis dengan lisensi **MIT License**.

---

## Quick Stats

<div align="center">

| Metric | Value |
| :--- | :---: |
| Best Accuracy (Ensemble) | 98,61% |
| Best Single Model (ResNet50) | 98,11% |
| Macro F1-Score (Ensemble) | 98,61% |
| Static SIBI Classes | 24 Huruf (`A–Y`, tanpa `J` & `Z`) |
| Clean Dataset Size | 5.280 Citra (792 Uji) |
| Combined Inference Time | 495,363 ms/img (CPU) |

</div>

---

**Last Updated:** December 2026 | **Version:** 1.0.0