import streamlit as st
from groq import Groq

st.markdown(
    """
    <style>
    /* Main app background */
    .stApp {
        background-image: url("https://static.vecteezy.com/system/resources/thumbnails/015/801/517/small/creative-fashion-logo-design-gold-sign-with-lettering-and-hanger-symbol-metallic-logotype-calligraphy-in-line-art-style-isolated-on-purple-background-vector.jpg");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }

    /* Glass effect container */
    .block-container {
        background-color: rgba(255, 255, 255, 0.85);
        padding: 2rem;
        border-radius: 12px;
    }

    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: rgba(255, 255, 255, 0.95);
    }

    /* Force all text to black */
    .stApp, 
    .stMarkdown, 
    .stTextInput label, 
    .stSelectbox label,
    .stTextArea label,
    .stRadio label,
    .stCheckbox label,
   /* ================= GLOBAL TEXT ================= */
.stApp, p, h1, h2, h3, h4, h5, h6, label {
    color: #000000 !important;
}

/* ================= INPUT FIELDS ================= */
input, textarea {
    background-color: #ffffff !important;
    color: #000000 !important;
    border-radius: 8px !important;
}

/* ================= SELECTBOX (CLOSED) ================= */
div[data-baseweb="select"] > div {
    background-color: #ffffff !important;
    color: #000000 !important;
    border-radius: 8px !important;
    border: 1px solid #ccc !important;
}

/* ================= DROPDOWN MENU ================= */
ul[data-baseweb="menu"] {
    background-color: #ffffff !important;
    padding: 0 !important;
    border-radius: 8px !important;
}

/* ================= DROPDOWN OPTIONS ================= */
li[data-baseweb="option"] {
    background-color: #ffffff !important;
    color: #000000 !important;
    font-size: 14px !important;
}

/* Hovered option */
li[data-baseweb="option"]:hover {
    background-color: #f2f2f2 !important;
    color: #000000 !important;
}

/* Selected option */
li[data-baseweb="option"][aria-selected="true"] {
    background-color: #e6e6e6 !important;
    color: #000000 !important;
}

/* ================= GENERATE OUTFIT BUTTON ================= */
button[kind="primary"] {
    background-color: #ffffff !important;
    color: #000000 !important;
    border: 1px solid #000000 !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}

/* Button hover */
button[kind="primary"]:hover {
    background-color: #f2f2f2 !important;
    color: #000000 !important;
}
    </style>
    """,
    unsafe_allow_html=True
)



# -------------------- CONFIG --------------------
st.set_page_config(
    page_title="StyleSense - AI Virtual Stylist",
    page_icon="👗",
    layout="centered"
)

# -------------------- API SETUP --------------------
st.sidebar.header("🔑 Groq API Key")
api_key = st.sidebar.text_input(
    "Enter your Groq API Key",
    type="password"
)

if not api_key:
    st.warning("Please enter your Groq API key to continue.")
    st.stop()

client = Groq(api_key=api_key)

# -------------------- PROMPT TEMPLATE --------------------
def build_prompt(user_input, feedback=None):
    base_prompt = f"""
You are StyleSense, a Generative AI virtual fashion stylist.

Based on the user's category, occasion, body type, season, and personal preferences,
suggest a complete and elegant outfit.

User Details:
{user_input}

Instructions:
- Create a well-coordinated outfit including topwear, bottomwear, footwear, and accessories
- Suggest suitable color combinations
- Ensure the outfit is wearable, stylish, and occasion-appropriate
- Add concise styling tips (fit, layering, accessories)
- Maintain a classy, elegant, and professional tone
- Focus on originality and style coherence, not rule-based matching
"""

    if feedback:
        base_prompt += f"""
User Feedback:
{feedback}

Refine the new outfit based on this feedback.
"""

    return base_prompt

# -------------------- UI --------------------
st.title("👗 StyleSense")
st.subheader("Your AI-Powered Personal Stylist")

with st.form("stylesense_form"):
    preferences = st.text_input("Style Preferences (e.g. minimal, streetwear, elegant)")
    body_type = st.selectbox(
        "Body Type",
        ["Slim", "Athletic", "Average", "Curvy", "Plus Size"]
    )
    occasion = st.selectbox(
        "Occasion",
        ["Casual", "Formal", "Office", "Party", "Wedding", "Travel"]
    )
    season = st.selectbox(
        "Season",
        ["Summer", "Winter", "Spring", "Autumn"]
    )
    colors = st.text_input("Preferred Colors (optional)")
    submit = st.form_submit_button("✨ Generate Outfit")

# -------------------- SESSION STATE --------------------
if "last_outfit" not in st.session_state:
    st.session_state.last_outfit = None

if "feedback" not in st.session_state:
    st.session_state.feedback = None

# -------------------- GENERATE OUTFIT --------------------
if submit:
    user_input = f"""
Style Preferences: {preferences}
Body Type: {body_type}
Occasion: {occasion}
Season: {season}
Preferred Colors: {colors}
"""

    prompt = build_prompt(user_input, st.session_state.feedback)

    with st.spinner("Creating your outfit..."):
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a creative fashion stylist AI."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            max_tokens=600
        )

    outfit = response.choices[0].message.content
    st.session_state.last_outfit = outfit
    st.session_state.feedback = None

# -------------------- DISPLAY RESULT --------------------
if st.session_state.last_outfit:
    st.markdown("## 🧥 Your Personalized Outfit")
    st.write(st.session_state.last_outfit)

    st.markdown("---")
    st.markdown("### 💬 Give Feedback")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("👍 I like it"):
            st.session_state.feedback = "The user liked the outfit. Keep similar styles."
            st.success("Feedback noted! Generate again for refinement.")

    with col2:
        if st.button("👎 Improve it"):
            st.session_state.feedback = st.text_input(
                "What should be improved?",
                placeholder="e.g. too formal, prefer darker colors"
            )

# -------------------- FOOTER --------------------
st.markdown("---")
st.caption("StyleSense © Generative AI Virtual Stylist")
