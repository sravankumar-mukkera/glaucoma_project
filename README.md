# 🧠 AI-Based Glaucoma Screening & Clinical Decision Support System

**🔗 Live Deployment:** [https://glaucomaproject.vercel.app](https://glaucomaproject.vercel.app)

An end-to-end medical imaging and clinical decision support system designed for early detection of **Glaucoma** using digital retinal fundus photography. Built with **Django**, **OpenCV**, and **Machine Learning / Deep Learning (Scikit-Learn & TensorFlow)**.

---

## 🌟 Key Features

* **AI-Assisted Diagnostic Engine**:
  * Evaluates key anatomical ocular biomarkers including the **Optic Nerve Head (ONH)**, **Optic Cup-to-Disc Ratio (CDR)**, neuroretinal rim thinning, and peripapillary vascular density.
  * Hierarchical inference pipeline combining convolutional neural networks (MobileNetV2) and a balanced Random Forest classifier trained on the EyePACS fundus dataset.
* **Clinical Screening Workflow**:
  * Secure image upload with client-side preview.
  * Captures patient records (Patient ID, Name, Age, Examined Eye: OS/OD).
  * Real-time inference with diagnosis and confidence scoring.
* **Automated Medical PDF Reports**:
  * Generates clinical summary reports via **ReportLab** with color-coded diagnoses, confidence metrics, and clinical interpretations.
* **Role-Based Portals**:
  * **Doctor Dashboard**: Review past screening records, scan volume, and positive glaucoma detection rates.
  * **Admin Panel**: Manage doctor accounts and export screening registries to CSV for epidemiological tracking.

---

## 🏗 System Architecture

```
                          Retinal Fundus Image
                                   │
                                   ▼
                        [ Preprocessing & ROI ]
                        • BGR → RGB Conversion
                        • 224x224 Resizing & Min-Max Normalization
                                   │
                                   ▼
             ┌───────────────────────────────────────────┐
             │       Multi-Tier Inference Engine         │
             │  1. MobileNetV2 Transfer Learning (CNN)   │
             │  2. Random Forest Ensemble (704 Images)   │
             │  3. Rule-Based Clinical Biomarker Engine  │
             └─────────────────────┬─────────────────────┘
                                   │
                                   ▼
                       [ Diagnostic Prediction ]
                   (Glaucoma vs. Normal + Confidence)
                                   │
                    ┌──────────────┴──────────────┐
                    ▼                             ▼
         [ Interactive Results UI ]      [ Clinical PDF Report ]
         • Diagnostic badge              • ReportLab canvas
         • Probability metrics           • Ophthalmologic notes
```

---

## 🛠 Tech Stack

* **Backend**: Python 3, Django
* **Computer Vision**: OpenCV (`cv2`), NumPy, Pillow
* **Machine Learning**: Scikit-Learn, Joblib, TensorFlow / Keras
* **Reporting**: ReportLab (PDF generation)
* **Frontend**: HTML5, CSS3, Bootstrap 5, FontAwesome
* **Database**: SQLite (default for development) / MySQL (configurable)

---

## 🚀 Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/sravankumar-mukkera/glaucoma_project.git
cd glaucoma_project
```

### 2. Create and Activate Virtual Environment
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run Migrations & Setup Database
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create Default Accounts
```bash
# Create admin user
python scripts/create_admin.py
```

### 6. Start the Server
```bash
python manage.py runserver
```
Visit **http://127.0.0.1:8000** in your browser.

---

## 🔑 Default Credentials

| Role | Username | Password | Access Portal |
| :--- | :--- | :--- | :--- |
| **Doctor** | `doctor_test` | `doctor123` | `/login/` $\to$ `/detect/dashboard/` |
| **Admin** | `admin` | `adminpass` | `/login/` $\to$ `/panel/dashboard/` |

---

## 📊 Dataset & Model Training

The classifier is trained on retinal fundus photographs partitioned into healthy controls (`normal`) and confirmed glaucoma cases (`glaucoma`).

To retrain the Random Forest classifier on custom data:
```bash
python train_classifier.py
```

---

## ⚠️ Disclaimer

*This software is intended as an assistive screening and research tool and does not replace professional clinical evaluation by a certified ophthalmologist.*
