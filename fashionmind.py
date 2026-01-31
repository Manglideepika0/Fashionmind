import streamlit as st
from groq import Groq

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
Create a complete, personalized outfit combination.

User Details:
{user_input}

Guidelines:
- Consider preferences, body type, occasion, and fashion trends
- Suggest a coordinated outfit including clothing, footwear, and accessories
- Keep suggestions wearable, stylish, and original
- Explain briefly why the outfit works
"""

    if feedback:
        base_prompt += f"""
User Feedback on previous outfit:
{feedback}

Improve the new outfit based on this feedback.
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
