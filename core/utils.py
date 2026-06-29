import streamlit as st

def load_custom_css():
    st.markdown("""
        <style>
        /* Overall Dark Theme */
        .stApp {
            background-color: #0B132B;
            color: #E2FDFF;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        
        /* Sidebar styling */
        [data-testid="stSidebar"] {
            background-color: #1C2541;
            border-right: 1px solid #3A506B;
        }
        
        /* Buttons */
        .stButton>button {
            background-color: #00A8E8;
            color: white;
            border-radius: 8px;
            border: none;
            padding: 0.5rem 1rem;
            font-weight: 600;
            transition: all 0.3s;
        }
        .stButton>button:hover {
            background-color: #007EA7;
            box-shadow: 0 4px 10px rgba(0, 168, 232, 0.4);
            color: white;
        }
        
        /* Cards / Metric Boxes */
        div[data-testid="metric-container"] {
            background: rgba(28, 37, 65, 0.7);
            border: 1px solid #3A506B;
            border-radius: 12px;
            padding: 1rem;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        }
        
        /* Headings */
        h1, h2, h3 {
            color: #00A8E8 !important;
            font-weight: 700;
        }
        
        /* Warning / Info boxes */
        div[data-testid="stExpander"] {
            background: #1C2541;
            border: 1px solid #3A506B;
            border-radius: 8px;
        }
        
        /* File Uploader */
        section[data-testid="stFileUploadDropzone"] {
            background-color: rgba(28, 37, 65, 0.5);
            border: 2px dashed #00A8E8;
            border-radius: 12px;
        }
        
        .title-container {
            text-align: center;
            padding: 2rem 0;
            background: linear-gradient(90deg, #0B132B 0%, #1C2541 50%, #0B132B 100%);
            border-bottom: 2px solid #00A8E8;
            margin-bottom: 2rem;
            border-radius: 8px;
        }
        </style>
    """, unsafe_allow_html=True)

def generate_case_id():
    import uuid
    return f"CASE-{str(uuid.uuid4())[:8].upper()}"
