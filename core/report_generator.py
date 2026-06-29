import os
from fpdf import FPDF
from datetime import datetime
from PIL import Image

class MedicalReport(FPDF):
    def header(self):
        self.set_font("Arial", "B", 16)
        self.set_text_color(0, 168, 232)
        self.cell(0, 10, "NeuroSeg AI - Brain Tumor Segmentation Report", border=False, ln=True, align="C")
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("Arial", "I", 8)
        self.set_text_color(128)
        self.cell(0, 10, f"Page {self.page_no()} | Disclaimer: For academic research support only, not for clinical diagnosis.", 0, 0, "C")

def generate_pdf_report(case_id, original_img, mask_img, overlay_img, tumor_area_pct,
                        tumor_pixels, brain_pixels, tumor_severity, confidence, interpretation, processing_time,
                        patient_name="N/A", patient_dob="N/A", patient_gender="N/A",
                        alpha=0.5, save_dir="exports"):
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)
        
    pdf = MedicalReport()
    pdf.add_page()
    
    # Save temporary images for PDF insertion
    orig_path = os.path.join(save_dir, "temp_orig.png")
    mask_path = os.path.join(save_dir, "temp_mask.png")
    overlay_path = os.path.join(save_dir, "temp_overlay.png")
    
    # Ensure inputs are standard size for PDF layout
    pdf_img_size = (256, 256)
    original_img.convert("L").resize(pdf_img_size, Image.Resampling.LANCZOS).save(orig_path)
    mask_img.convert("L").resize(pdf_img_size, Image.Resampling.LANCZOS).save(mask_path)
    
    # Composite overlay on top of original image with transparency
    orig_rgba = original_img.convert("RGBA").resize(pdf_img_size, Image.Resampling.LANCZOS)
    
    # Ensure overlay is same size as original
    overlay_rgba = overlay_img.convert("RGBA").resize(pdf_img_size, Image.Resampling.LANCZOS)
    
    # Adjust transparency of overlay based on alpha parameter
    alpha_int = int(alpha * 255)
    overlay_data = overlay_rgba.getdata()
    new_overlay_data = []
    for pixel in overlay_data:
        # pixel is (r, g, b, a)
        if pixel[3] > 0:
            # If the pixel is part of the boundary contour (RGB [255, 75, 75]), keep its alpha 255
            if pixel[0] == 255 and pixel[1] == 75 and pixel[2] == 75:
                new_overlay_data.append((pixel[0], pixel[1], pixel[2], 255))
            else:
                new_overlay_data.append((pixel[0], pixel[1], pixel[2], alpha_int))
        else:
            new_overlay_data.append(pixel)
    overlay_rgba.putdata(new_overlay_data)
    
    # Composite the overlay onto original grayscale scan
    blended_overlay = Image.alpha_composite(orig_rgba, overlay_rgba)
    blended_overlay.convert("RGB").save(overlay_path)

    # 1. Metadata Block (Two-column layout)
    # Row 1
    pdf.set_font("Arial", "B", 10)
    pdf.set_text_color(40, 40, 40)
    pdf.cell(38, 6, "Patient Name:", border=0)
    pdf.set_font("Arial", "", 10)
    pdf.cell(58, 6, f"{patient_name}", border=0)
    
    pdf.set_font("Arial", "B", 10)
    pdf.cell(38, 6, "Case Reference ID:", border=0)
    pdf.set_font("Arial", "", 10)
    pdf.cell(58, 6, f"{case_id}", border=0, ln=True)
    
    # Row 2
    pdf.set_font("Arial", "B", 10)
    pdf.cell(38, 6, "Date of Birth (DOB):", border=0)
    pdf.set_font("Arial", "", 10)
    pdf.cell(58, 6, f"{patient_dob}", border=0)
    
    pdf.set_font("Arial", "B", 10)
    pdf.cell(38, 6, "Analysis Date:", border=0)
    pdf.set_font("Arial", "", 10)
    pdf.cell(58, 6, f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", border=0, ln=True)
    
    # Row 3
    pdf.set_font("Arial", "B", 10)
    pdf.cell(38, 6, "Gender:", border=0)
    pdf.set_font("Arial", "", 10)
    pdf.cell(58, 6, f"{patient_gender}", border=0)
    
    pdf.set_font("Arial", "B", 10)
    pdf.cell(38, 6, "Diagnostic Modality:", border=0)
    pdf.set_font("Arial", "", 10)
    pdf.cell(58, 6, "FLAIR MRI Scan", border=0, ln=True)
    
    # Row 4
    pdf.set_font("Arial", "B", 10)
    pdf.cell(38, 6, "Processing Latency:", border=0)
    pdf.set_font("Arial", "", 10)
    pdf.cell(58, 6, f"{processing_time:.0f} ms", border=0)

    pdf.set_font("Arial", "B", 10)
    pdf.cell(38, 6, "Algorithm / Engine:", border=0)
    pdf.set_font("Arial", "", 10)
    pdf.cell(58, 6, "U-Net v4.2 (100 Epochs)", border=0, ln=True)
    
    pdf.ln(6)
    
    # 2. Tumor Quantification Metrics Section
    pdf.set_fill_color(240, 245, 250)
    pdf.set_font("Arial", "B", 11)
    pdf.set_text_color(14, 28, 54)
    pdf.cell(0, 8, "  TUMOR QUANTIFICATION METRICS", border=0, ln=True, fill=True)
    pdf.ln(3)
    
    col_width = 38
    row_height = 8
    
    pdf.set_font("Arial", "B", 9)
    pdf.set_text_color(80, 80, 80)
    pdf.set_fill_color(248, 249, 250)
    
    pdf.cell(col_width, row_height, "Tumor Pixel Count", border=1, align="C", fill=True)
    pdf.cell(col_width, row_height, "Total Brain Pixels", border=1, align="C", fill=True)
    pdf.cell(col_width, row_height, "Tumor Percentage", border=1, align="C", fill=True)
    pdf.cell(col_width, row_height, "Tumor Severity", border=1, align="C", fill=True)
    pdf.cell(col_width, row_height, "Confidence Score", border=1, align="C", fill=True, ln=True)
    
    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(0, 0, 0)
    
    tumor_pixels_formatted = f"{tumor_pixels:,}"
    brain_pixels_formatted = f"{brain_pixels:,}"
    
    pdf.cell(col_width, row_height, tumor_pixels_formatted, border=1, align="C")
    pdf.cell(col_width, row_height, brain_pixels_formatted, border=1, align="C")
    
    pdf.set_font("Arial", "B", 10)
    pdf.set_text_color(220, 53, 69) # Alarm red
    pdf.cell(col_width, row_height, f"{tumor_area_pct:.2f}%", border=1, align="C")
    
    # Custom color for severity badge
    if "Large" in tumor_severity:
        pdf.set_text_color(220, 53, 69) # Red
    elif "Medium" in tumor_severity:
        pdf.set_text_color(253, 126, 20) # Orange
    elif "Small" in tumor_severity:
        pdf.set_text_color(0, 123, 255) # Blue
    else:
        pdf.set_text_color(40, 167, 69) # Green
        
    pdf.cell(col_width, row_height, tumor_severity, border=1, align="C")
    
    pdf.set_font("Arial", "B", 10)
    pdf.set_text_color(40, 167, 69) # Success green
    pdf.cell(col_width, row_height, f"{confidence:.1f}%", border=1, align="C", ln=True)
    
    pdf.ln(6)
    
    # 3. Clinical Interpretation Panel
    is_tumor = tumor_pixels > 0
    pdf.set_fill_color(252, 243, 243) if is_tumor else pdf.set_fill_color(240, 248, 240)
    pdf.set_draw_color(220, 53, 69) if is_tumor else pdf.set_draw_color(40, 167, 69)
    pdf.set_line_width(0.5)
    
    pdf.set_font("Arial", "B", 11)
    pdf.set_text_color(180, 40, 40) if is_tumor else pdf.set_text_color(30, 120, 50)
    
    pdf.cell(0, 8, "  CLINICAL INTERPRETATION & RECOMMENDATION", border="LT", ln=True, fill=True)
    
    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(40, 40, 40)
    pdf.multi_cell(0, 6, f"\n{interpretation}\n", border="LRB", fill=True)
    
    pdf.ln(6)
    
    # 4. Image Grid (Side-by-side)
    pdf.set_fill_color(240, 245, 250)
    pdf.set_font("Arial", "B", 11)
    pdf.set_text_color(14, 28, 54)
    pdf.cell(0, 8, "  COMPARATIVE SEGMENTATION IMAGERY", border=0, ln=True, fill=True)
    pdf.ln(4)
    
    img_width = 58
    spacing = 8
    start_x = 10
    
    current_y = pdf.get_y()
    pdf.image(orig_path, x=start_x, y=current_y, w=img_width, h=img_width)
    pdf.image(mask_path, x=start_x + img_width + spacing, y=current_y, w=img_width, h=img_width)
    pdf.image(overlay_path, x=start_x + (img_width + spacing)*2, y=current_y, w=img_width, h=img_width)
    
    pdf.set_y(current_y + img_width + 2)
    pdf.set_font("Arial", "B", 9)
    pdf.set_text_color(100, 100, 100)
    
    pdf.set_x(start_x)
    pdf.cell(img_width, 6, "1. ORIGINAL FLAIR MRI", align="C")
    pdf.set_x(start_x + img_width + spacing)
    pdf.cell(img_width, 6, "2. PREDICTED MASK", align="C")
    pdf.set_x(start_x + (img_width + spacing)*2)
    pdf.cell(img_width, 6, "3. BOUNDARY OVERLAY", align="C")
    
    pdf.ln(10)
    
    # 5. Model Evaluation Metrics Block
    pdf.set_fill_color(240, 245, 250)
    pdf.set_font("Arial", "B", 11)
    pdf.set_text_color(14, 28, 54)
    pdf.cell(0, 8, "  MODEL METRICS & ACCURACY DETAILS", border=0, ln=True, fill=True)
    pdf.ln(3)
    
    pdf.set_font("Arial", "", 9)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(63, 5, "Dice Coefficient: 90.20%", border=0)
    pdf.cell(63, 5, "Mean IoU Score: 82.14%", border=0)
    pdf.cell(63, 5, "Accuracy: 99.73%", border=0, ln=True)
    pdf.cell(63, 5, "Model Precision: 90.04%", border=0)
    pdf.cell(63, 5, "Model Recall: 90.35%", border=0)
    pdf.cell(63, 5, "Model F1 Score: 90.20%", border=0, ln=True)
    
    pdf_path = os.path.join(save_dir, f"Report_{case_id}.pdf")
    pdf.output(pdf_path)
    
    # Cleanup temps
    try:
        os.remove(orig_path)
        os.remove(mask_path)
        os.remove(overlay_path)
    except:
        pass
        
    return pdf_path

