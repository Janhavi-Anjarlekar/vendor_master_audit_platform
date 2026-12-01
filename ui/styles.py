import streamlit as st

def load_global_styles():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap');

    html, body, #root, .appview-container, .main {
        height: 100%;
        margin: 0;
        background: linear-gradient(135deg, #a8edea, #fed6e3);
        background-size: 400% 400%;
        animation: pastelFade 20s ease infinite;
        font-family: 'Inter', sans-serif;
        display: flex;
        justify-content: center;
        align-items: center;
    }

    @keyframes pastelFade {
        0% {background-position: 0% 50%;}
        50% {background-position: 100% 50%;}
        100% {background-position: 0% 50%;}
    }

    .block-container {
        background: rgba(255, 255, 255, 0.85);
        max-width: 900px;
        width: 90vw;
        border-radius: 15px;
        padding: 30px 40px;
        box-shadow: 0 8px 24px rgba(0,0,0,0.12);
        color: #334e68;
    }

    h1, h2, h3, h4 {
        color: #2c3e50;
        font-weight: 600;
    }

    .stButton>button {
        background: #3b82f6;
        color: white;
        border-radius: 10px;
        border: none;
        padding: 10px 25px;
        font-weight: 600;
        font-size: 1.1rem;
        transition: 0.3s;
    }

    .stButton>button:hover {
        background: #2563eb;
    }

    .stAlert {
        background: #dbeafe;
        border-radius: 8px;
        padding: 10px 20px;
        border: 1px solid #2563eb;
    }

    #developer-watermark {
        position: fixed;
        bottom: 12px;
        right: 18px;
        font-family: Georgia, serif;
        font-size: 13px;
        color: rgba(255,255,255,0.45);
        z-index: 9999;
        pointer-events: none;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div id="developer-watermark">Developed by :- Vedant Shedekar</div>',
        unsafe_allow_html=True
    )
