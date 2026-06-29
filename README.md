# NeuroSeg AI — Brain Tumor Segmentation System

NeuroSeg AI is a professional, medical-grade web application built with Streamlit and PyTorch. It provides a complete dashboard for brain tumor segmentation from MRI scans using a trained U-Net deep learning model.

## 🚀 Setup Instructions

1. **Navigate to the directory**:
   Ensure you are in the `NeuroSeg AI` folder in your terminal.

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Place the trained model**:
   Copy your PyTorch trained model file `best_unet_lgg_100epochs.pth` into the `models/` folder.
   *(Note: If the model is missing, the system will run a mock-prediction so the UI can still be tested and presented).*

4. **Run the Application**:
   ```bash
   streamlit run app.py
   ```

## 📋 Features
- **Login System**: Role-based access (Admin, Radiologist, Researcher).
- **Dashboard**: High-level metrics and model performance overview.
- **Upload & Segment**: Real-time U-Net inference on uploaded MRI scans with adjustable overlay transparency.
- **PDF Report Generation**: Instant export of medical diagnosis reports.
- **Performance Analytics**: Visualized comparison of 25, 50, 75, and 100 epoch experiments using interactive Plotly charts.
- **Custom Theme**: Deep navy and cyan medical UI designed explicitly for a professional final-year defense.
