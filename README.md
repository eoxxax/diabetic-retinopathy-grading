# Diabetic Retinopathy Severity Grading

Streamlit web demo for grading the severity of diabetic retinopathy (DR) from retinal fundus images into five levels (No DR, Mild, Moderate, Severe, Proliferative DR). It compares **EfficientNetB0** and **Swin-Tiny**, and shows **Grad-CAM** heatmaps of the retinal regions each model focuses on.

Built as part of an undergraduate thesis in Informatics Engineering, Universitas Padjadjaran.

- Training data: APTOS 2019 Blindness Detection and Messidor-2 (5,226 images after removing duplicates)
- Model weights: hosted on Hugging Face and downloaded automatically when the app starts

> **Disclaimer:** This application is a research prototype. It is not a medical device and must not be used for diagnosis. Always consult an ophthalmologist.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## License

CC BY-NC 4.0 (non-commercial use only).
