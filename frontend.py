import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000/predict" 

# Page configuration
st.set_page_config(
    page_title="Insurance Premium Calculator",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for beautiful styling
st.markdown("""
    <style>
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
    
    /* Global Styles */
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main container */
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
    }
    
    /* Title styling */
    .title-container {
        text-align: center;
        padding: 2rem 0;
        margin-bottom: 2rem;
    }
    
    .main-title {
        font-size: 3.5rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 0.5rem;
        text-shadow: 0 4px 12px rgba(0,0,0,0.3);
    }
    
    .subtitle {
        font-size: 1.2rem;
        color: #e0e7ff;
        font-weight: 300;
    }
    
    /* Card container */
    .card {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        padding: 2.5rem;
        box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        margin: 2rem auto;
        max-width: 800px;
    }
    
    /* Input labels */
    .stNumberInput label, .stSelectbox label {
        font-weight: 600;
        color: #4a5568;
        font-size: 1rem;
        margin-bottom: 0.5rem;
    }
    
    /* Button styling */
    .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: 600;
        font-size: 1.1rem;
        padding: 0.75rem 2rem;
        border-radius: 12px;
        border: none;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        transition: all 0.3s ease;
        margin-top: 1.5rem;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
    }
    
    /* Result card */
    .result-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        padding: 2rem;
        text-align: center;
        margin-top: 2rem;
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
    }
    
    .result-label {
        color: #e0e7ff;
        font-size: 1rem;
        font-weight: 400;
        margin-bottom: 0.5rem;
    }
    
    .result-amount {
        color: white;
        font-size: 3rem;
        font-weight: 700;
        margin: 0;
    }
    
    /* Info boxes */
    .info-box {
        background: #f7fafc;
        border-left: 4px solid #667eea;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
    <div class="title-container">
        <h1 class="main-title">🏥 Insurance Premium Calculator</h1>
        <p class="subtitle">Get instant premium estimates based on your health profile</p>
    </div>
""", unsafe_allow_html=True)

# Main card container
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    # st.markdown('<div class="card">', unsafe_allow_html=True)
    
    # Create two columns for inputs
    left_col, right_col = st.columns(2)
    
    with left_col:
        age = st.number_input("👤 Age", min_value=1, max_value=119, value=30, help="Enter your current age")
        bmi = st.number_input("⚖️ BMI", min_value=1.0, max_value=50.0, value=25.0, step=0.1, help="Body Mass Index")
        children = st.number_input("👶 Number of Children", min_value=0, max_value=10, value=0)
    
    with right_col:
        gender = st.selectbox("⚧ Gender", options=["male", "female"], index=0)
        is_smoker = st.selectbox("🚬 Smoking Status", options=["no", "yes"], index=0)
        p_region = st.selectbox("📍 Region", options=["northeast", "northwest", "southeast", "southwest"])
    
    # Predict button
    if st.button("🔮 Calculate Premium"):
        input_data = {
            "age": age,
            "gender": gender.lower(),
            "bmi": bmi,
            "children": children,
            "is_smoker": is_smoker,
            "p_region": p_region
        }
        
        with st.spinner("Calculating your premium..."):
            try:
                response = requests.post(API_URL, json=input_data)
                result = response.json()
                
                if response.status_code == 200 and "total_premium" in result:
                    premium = result["total_premium"]
                    
                    st.markdown(f"""
                        <div class="result-card">
                            <p class="result-label">Your Estimated Annual Premium</p>
                            <h2 class="result-amount">INR{premium:,.2f}</h2>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    # Additional info
                    st.success("✅ Premium calculated successfully!")
                    
                else:
                    st.error(f"❌ API Error: {response.status_code}")
                    st.json(result)
                    
            except requests.exceptions.ConnectionError:
                st.error("❌ Could not connect to the FastAPI server. Please ensure it's running on http://127.0.0.1:8000")
            except Exception as e:
                st.error(f"❌ An error occurred: {str(e)}")
    
    st.markdown('</div>', unsafe_allow_html=True)

# Footer info
st.markdown("""
    <div style="text-align: center; color: white; margin-top: 3rem; font-size: 0.9rem;">
        <p>💡 Tip: Your BMI and smoking status have the most significant impact on your premium</p>
    </div>
""", unsafe_allow_html=True)