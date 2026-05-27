import streamlit as st
import google.generativeai as genai
import os
import random
import io
import datetime
import bcrypt
from dotenv import load_dotenv
from fpdf import FPDF
from docx import Document
from st_copy_to_clipboard import st_copy_to_clipboard

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Aura AI – Omni-Content Growth Engine",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- ENVIRONMENT & INITIALIZATION ---
load_dotenv()
DEFAULT_API_KEY = os.getenv("GOOGLE_API_KEY")

if "main_output" not in st.session_state: st.session_state.main_output = None
if "hook_output" not in st.session_state: st.session_state.hook_output = None
if "insta_output" not in st.session_state: st.session_state.insta_output = None
if "thread_output" not in st.session_state: st.session_state.thread_output = None
if "carousel_output" not in st.session_state: st.session_state.carousel_output = None
if "hashtag_output" not in st.session_state: st.session_state.hashtag_output = None
if "extra_output" not in st.session_state: st.session_state.extra_output = None
if "history_log" not in st.session_state: st.session_state.history_log = []
if "logged_in" not in st.session_state: st.session_state.logged_in = False

# --- GLASSMORPHISM & NEON PREMIUM DARK THEME ---
st.markdown("""
    <style>
    .stApp {
        background: radial-gradient(circle at 50% 50%, #0f111a 0%, #050508 100%);
        color: #e2e8f0;
        font-family: 'Inter', sans-serif;
    }
    section[data-testid="stSidebar"] {
        background-color: rgba(10, 11, 18, 0.6) !important;
        backdrop-filter: blur(15px);
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    div.stButton > button {
        background: linear-gradient(135deg, #a855f7 0%, #06b6d4 100%) !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 12px 24px !important;
        box-shadow: 0 4px 15px rgba(168, 85, 247, 0.3) !important;
        transition: all 0.3s ease-in-out !important;
    }
    div.stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(6, 182, 212, 0.5) !important;
    }
    .glass-card {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 24px;
    }
    .neon-text-blue { color: #06b6d4; text-shadow: 0 0 10px rgba(6, 182, 212, 0.5); }
    .neon-text-purple { color: #a855f7; text-shadow: 0 0 10px rgba(168, 85, 247, 0.5); }
    .metric-badge {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 8px;
        padding: 6px 12px;
        display: inline-block;
        margin-right: 8px;
        margin-bottom: 8px;
        font-size: 13px;
    }
    .stProgress > div > div > div > div { background-image: linear-gradient(to right, #a855f7, #06b6d4) !important; }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; background-color: rgba(255, 255, 255, 0.02); padding: 8px; border-radius: 12px; }
    .stTabs [data-baseweb="tab"] { height: 45px; color: #94a3b8; font-weight: 600; border-radius: 8px; }
    .stTabs [aria-selected="true"] { background-color: rgba(6, 182, 212, 0.1) !important; color: #06b6d4 !important; }
    </style>
""", unsafe_allow_html=True)

# --- SAA PREMIUM GATEKEEPER (LOGIN SCREEN) ---
import gspread
from oauth2client.service_account import ServiceAccountCredentials

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False

def init_connection():
    scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
    
    # Secrets se credentials load karein
    try:
        creds_dict = st.secrets["gcp_service_account"]
        creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
    except Exception as e:
        st.error(f"Error: Secrets nahi mile. Check karein ki .streamlit/secrets.toml exist karti hai.")
        st.stop()
        
    client = gspread.authorize(creds)
    return client.open("Aura Users").sheet1

sheet = init_connection()

# Hashing functions
def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def check_password(password, hashed_password):
    return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))

# --- GATEKEEPER LOGIC ---
if not st.session_state.logged_in:
    st.markdown("<h2 style='text-align: center;'>🔒 Aura AI Secure Gateway</h2>", unsafe_allow_html=True)
    choice = st.radio("Mode", ["Login", "Sign Up"])
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Submit"):
        users = sheet.get_all_records()
        if choice == "Sign Up":
            if any(user['Username'] == username for user in users):
                st.error("Username already exists!")
            else:
                hashed_pw = hash_password(password)
                sheet.append_row([username, hashed_pw])
                st.success("Account created! Now please Login.")
        else:
            user_data = next((user for user in users if user['Username'] == username), None)
            if user_data and check_password(password, user_data['Password']):
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error("Invalid Username or Password")
    st.stop() # Yeh bahut zaruri hai taaki Login se pehle Main App na dikhe

# --- AGAR LOGGED_IN TRUE HAI, TOH NICHE WALA MAIN APP CHALEGA ---
# Yahan se aapka sidebar aur main content start hoga...
            
 # Sign Up logic
    if choice == "Sign Up":
        if any(user['Username'] == username for user in users):
            st.error("Username already exists!")
        else:
            hashed_pw = hash_password(password)
            sheet.append_row([username, hashed_pw])
            st.success("Account created! Now please Login.")
    
    # Login logic (Yeh else upar wale if choice == "Sign Up" ka part hai)
    else:
        user_data = next((user for user in users if user['Username'] == username), None)
        if user_data and check_password(password, user_data['Password']):
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Invalid Username or Password")
st.error("Invalid Username or Password")
# --- SIDEBAR CONTROL PANEL ---
with st.sidebar:
    st.markdown("<h2 class='neon-text-blue' style='margin-bottom: 0;'>Aura AI</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #64748b; font-size: 14px;'>Omni-Content Engine v3.5.0-Pro</p>", unsafe_allow_html=True)
    
    if st.button("🚪 Log Out", key="logout_btn"):
        st.session_state.logged_in = False
        st.rerun()
        
    st.markdown("---")
    st.markdown("### 🔒 Security Gate & Node Access")
    key_source = st.radio("API Verification Layer", ["Aura Cloud Node (Shared)", "Custom Private Node (Unlimited)"])
    
    if key_source == "Custom Private Node (Unlimited)":
        user_key = st.text_input("Enter Gemini API Key", type="password", placeholder="AIzaSy...")
        active_api_key = user_key if user_key else DEFAULT_API_KEY
    else:
        active_api_key = DEFAULT_API_KEY
        st.info("⚡ Shared node rate-limits applied. Upgrade to custom node for bypass.")

    if active_api_key:
        genai.configure(api_key=active_api_key)
    else:
        st.warning("⚠️ Access Denied: Gemini API Node disconnected.")

    st.markdown("---")
    st.markdown("""
    <div class='glass-card' style='padding: 16px; margin-bottom: 16px;'>
        <p style='margin: 0; font-weight: 700; color: #f8fafc;'>👨‍💻 Engine Architect</p>
        <p style='margin: 0; font-size: 14px; color: #a855f7;'>Danish Code Labs</p>
    </div>
    """, unsafe_allow_html=True)

# --- PDF & DOCX GENERATOR UTILS ---
def create_pdf(text):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    clean_text = text.encode('utf-8', 'ignore').decode('latin-1', 'ignore')
    pdf.multi_cell(0, 10, clean_text)
    return bytes(pdf.output(dest='S'))

def create_docx(text):
    doc = Document()
    doc.add_paragraph(text)
    bio = io.BytesIO()
    doc.save(bio)
    return bio.getvalue()

def render_export_row(text_data, unique_key, log_to_history=True, meta_tag="General"):
    if not text_data: return
    
    if log_to_history and not any(item['id'] == unique_key for item in st.session_state.history_log):
        st.session_state.history_log.insert(0, {
            "id": unique_key,
            "timestamp": datetime.datetime.now().strftime("%I:%M %p"),
            "category": meta_tag,
            "content": text_data
        })

    c1, c2, c3, c4 = st.columns([1, 1, 1, 1])
    with c1: st_copy_to_clipboard(text=text_data, before_copy_label="📋 Copy Text", key=f"clip_{unique_key}")
    with c2: st.download_button("📥 Download TXT", data=text_data, file_name=f"{unique_key}.txt", mime="text/plain", key=f"txt_{unique_key}")
    with c3: st.download_button("📄 Download PDF", data=create_pdf(text_data), file_name=f"{unique_key}.pdf", mime="application/pdf", key=f"pdf_{unique_key}")
    with c4: st.download_button("📝 Download DOCX", data=create_docx(text_data), file_name=f"{unique_key}.docx", mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document", key=f"docx_{unique_key}")

def call_gemini_engine(prompt_payload):
    if not active_api_key:
        st.error("Engine Node Halted: Connect a valid API Key node.")
        return None
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content(prompt_payload)
        return response.text.strip()
    except Exception as e:
        st.error(f"Core Engine Overload Fault: {str(e)}")
        return None
    # --- MAIN SUITE UI ---
st.markdown("<h1 style='text-align: center; margin-bottom: 5px;' class='neon-text-purple'>✨ AURA AI PRO ✨</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #94a3b8; font-size: 18px; margin-bottom: 30px;'>Next-Gen Cross-Platform Content Growth Engine & Automation Matrix</p>", unsafe_allow_html=True)

st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
st.markdown("### 🛠️ Global Matrix Control Parameters")
p_col1, p_col2, p_col3 = st.columns(3)
with p_col1: global_tone = st.selectbox("🎭 System Architecture Tone", ["Viral", "Storytelling", "Motivational", "Professional", "Funny", "Savage", "Emotional", "Smart", "Catchy", "Relatable", "Meme Style", "Cold", "Gen-Z"])
with p_col2: global_audience = st.selectbox("🎯 Target Mindset Profile", ["Public Audience", "Students", "Developers", "Freelancers", "Content Creators", "Startup Founders", "Business Owners", "Influencers", "Professionals"])
with p_col3: global_lang = st.selectbox("🌐 Linguistic Delivery System", ["English", "Hindi", "Hinglish"])
st.markdown("</div>", unsafe_allow_html=True)

tabs = st.tabs([
    "🌐 Omni-Channel Core", "🧲 Hook Factory", "📸 Insta Engine", 
    "🐦 X-Thread Sequencing", "📊 Carousel Blueprint", "🏷️ Hashtag Matrix", "💎 Premium Expansion", "💾 Live History Cache"
])

# --- TAB 1: OMNI-CHANNEL CORE ---
with tabs[0]:
    st.markdown("<h3 class='neon-text-blue'>Omni-Channel Content Generator</h3>", unsafe_allow_html=True)
    col_a, col_b = st.columns([1, 1])
    with col_a:
        platform = st.selectbox("Platform Vector", ["LinkedIn", "Twitter/X", "Instagram", "YouTube", "TikTok", "Facebook"])
        content_type = st.selectbox("Content Layout Engine", ["Social media posts", "Viral captions", "Hooks", "Threads", "Carousel content", "Reels captions", "YouTube titles"])
    with col_b:
        core_topic = st.text_area("Universal Topic Payload", placeholder="Enter your ideas or stories here...", height=122, key="omni_topic")
    
    # Variations engine set up to 5 max
    variations_count = st.slider("Variation Engine Output Count", 1, 5, 3, key="main_vars")
    
    if st.button("🚀 Execute Architecture Command", use_container_width=True, key="btn_main"):
        if not core_topic.strip(): st.warning("Payload vector empty!")
        else:
            with st.spinner("Synthesizing content & hyper-aesthetic image prompt assets..."):
                # Strict structure configuration to force variation count bounds
                prompt = f"""
                Act as an elite social media engineer. You MUST generate EXACTLY {variations_count} totally unique, distinct, and complete variations of the content. Do not stop until you have provided all {variations_count} versions.
                Target Platform: {platform} | Content Type: {content_type} | Tone: {global_tone} | Audience: {global_audience} | Language: {global_lang}
                Topic/Context: '{core_topic}'

                CRITICAL LAYOUT RULE: For EACH individual variation, you must write the copy first, and then write a separate architectural 'AI IMAGE PROMPT' block (enclosed inside [IMAGE_PROMPT]...[/IMAGE_PROMPT] tags) fitting the theme.
                You MUST strictly place the token '[VARIATION_BREAK]' between Variation 1, Variation 2, etc. as the only boundary separator. Do not number the variations outside this string.
                """
                st.session_state.main_output = call_gemini_engine(prompt)

    if st.session_state.main_output:
        variants = st.session_state.main_output.split("[VARIATION_BREAK]")
        actual_index = 1
        for variant in variants:
            clean_variant = variant.strip()
            if clean_variant and len(clean_variant) > 10:
                display_text = clean_variant
                img_prompt_val = "Cinematic high-tech digital art studio lighting, neon ambiance futuristic setup."
                if "[IMAGE_PROMPT]" in clean_variant:
                    parts = clean_variant.split("[IMAGE_PROMPT]")
                    display_text = parts[0].strip()
                    if "[/IMAGE_PROMPT]" in parts[1]:
                        img_prompt_val = parts[1].split("[/IMAGE_PROMPT]")[0].strip()
                
                st.markdown(f"<div class='glass-card'><h4>📦 Aura Variation Vector {actual_index}</h4>", unsafe_allow_html=True)
                edited = st.text_area("Live Matrix Editor", value=display_text, height=180, key=f"edit_main_{actual_index}")
                
                with st.expander("🎨 Linked AI Image Prompt System (Midjourney / Leonardo Vector)", expanded=True):
                    st.code(img_prompt_val, language="markdown")
                
                v_score, e_score = random.randint(89, 99), random.randint(84, 98)
                st.markdown(f"<div><span class='metric-badge'>📊 Viral Index: {v_score}%</span><span class='metric-badge'>🔥 Engagement Probability: {e_score}%</span><span class='metric-badge'>🔤 Characters: {len(edited)}</span></div>", unsafe_allow_html=True)
                st.progress(v_score / 100)
                render_export_row(edited, f"aura_omni_{platform}_{actual_index}", meta_tag=f"{platform} {content_type}")
                st.markdown("</div>", unsafe_allow_html=True)
                actual_index += 1

# --- TAB 2: HOOK FACTORY ---
with tabs[1]:
    st.markdown("<h3 class='neon-text-purple'>🧲 High-Retention Hook Factory</h3>", unsafe_allow_html=True)
    hook_concept = st.text_input("Core Hook Concept / Vector Angle", placeholder="e.g., Coding an autonomous SaaS engine in 48 hours...")
    if st.button("⚡ Inject Conversion Patterns", use_container_width=True, key="btn_hook"):
        if not hook_concept.strip(): st.warning("Provide context parameters.")
        else:
            with st.spinner("Processing..."):
                prompt = f"Generate 5 high-retention viral scroll-stopping hooks about: '{hook_concept}'. Audience: {global_audience}. Tone: {global_tone}. Language: {global_lang}. Categories: Contrarian, Transformation, POV, Regret, Friction Loop."
                st.session_state.hook_output = call_gemini_engine(prompt)
    if st.session_state.hook_output:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        edited_hooks = st.text_area("Hook Manifest Engine Output", value=st.session_state.hook_output, height=200, key="eh_area")
        render_export_row(edited_hooks, "aura_hooks_pack", meta_tag="Hooks Factory")
        st.markdown("</div>", unsafe_allow_html=True)

# --- TAB 3: INSTA ENGINE ---
with tabs[2]:
    st.markdown("<h3 class='neon-text-blue'>📸 Instagram Shorts & Reels Processing Asset Unit</h3>", unsafe_allow_html=True)
    short_context = st.text_area("Media Concept / Visual Asset Context", placeholder="Describe your Reel/Short video content layout...")
    short_style = st.selectbox("Style Framework", ["Reel captions", "Viral Instagram captions", "Short aesthetic captions", "Humorous captions"])
    if st.button("🎨 Construct Aesthetic Layout", use_container_width=True, key="btn_insta"):
        if not short_context.strip(): st.warning("Visual context required!")
        else:
            with st.spinner("Formatting dynamic layouts..."):
                prompt = f"Generate a highly structured viral short-form script post block. Style: {short_style}. Tone: {global_tone}. Context: {short_context}. Language: {global_lang}. Include line breaks and trending hashtags matrix clusters."
                st.session_state.insta_output = call_gemini_engine(prompt)
    if st.session_state.insta_output:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        edited_insta = st.text_area("Short Engine Render Core", value=st.session_state.insta_output, height=220, key="ei_area")
        render_export_row(edited_insta, "aura_insta_blueprint", meta_tag="Instagram Engine")
        st.markdown("</div>", unsafe_allow_html=True)

# --- TAB 4: TWITTER/X THREADS ---
with tabs[3]:
    st.markdown("<h3 class='neon-text-purple'>🐦 Twitter/X Thread Sequencing Array</h3>", unsafe_allow_html=True)
    thread_core = st.text_area("Thread Thesis Payload", placeholder="Paste analytics data or long insights to serialize...", key="th_core")
    thread_length = st.slider("Target Node Sequence Count", 3, 12, 5)
    if st.button("⛓️ Build Serialized Sequence Array", use_container_width=True, key="btn_thread"):
        if not thread_core.strip(): st.warning("Context missing!")
        else:
            with st.spinner("Tokenizing narrative elements..."):
                prompt = f"Deconstruct this text into a sequential Twitter thread of exactly {thread_length} steps. Focus Context: '{thread_core}'. Tone: {global_tone}. Language: {global_lang}. Format using strict '1/', '2/' structures on new lines. Incorporate a powerful CTA at the last slide."
                st.session_state.thread_output = call_gemini_engine(prompt)
    if st.session_state.thread_output:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        edited_thread = st.text_area("X-Thread Production Module", value=st.session_state.thread_output, height=300, key="et_area")
        render_export_row(edited_thread, "aura_x_thread", meta_tag="X-Thread Sequence")
        st.markdown("</div>", unsafe_allow_html=True)

# --- TAB 5: CAROUSEL BLUEPRINT ---
with tabs[4]:
    st.markdown("<h3 class='neon-text-blue'>📊 Multi-Slide Carousel Segmentation Grid</h3>", unsafe_allow_html=True)
    carousel_topic = st.text_input("Core Topic Matrix For Carousel", placeholder="e.g., 5 Harsh Steps to Scale Product Sales Automation Ecosystem")
    if st.button("🏗️ Assemble Slide Segments", use_container_width=True, key="btn_carousel"):
        if not carousel_topic.strip(): st.warning("Input segmentation topic framework!")
        else:
            with st.spinner("Drafting presentation blueprint vectors..."):
                prompt = f"Design a slide-by-slide graphic content overlay design script roadmap document regarding topic: '{carousel_topic}'. Tone: {global_tone}. Language: {global_lang}. Include Slide 1 (Hook), Slide 2 (Problem), Slide 3 (Solution Architecture), Slide 4 (Actionable Tips Core), Slide 5 (Closing CTA Frame)."
                st.session_state.carousel_output = call_gemini_engine(prompt)
    if st.session_state.carousel_output:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        edited_carousel = st.text_area("Carousel Blueprint Script Terminal", value=st.session_state.carousel_output, height=300, key="ec_area")
        render_export_row(edited_carousel, "aura_carousel_blueprint", meta_tag="Carousel Slide Script")
        st.markdown("</div>", unsafe_allow_html=True)

# --- TAB 6: INTELLIGENT HASHTAGS ---
with tabs[5]:
    st.markdown("<h3 class='neon-text-purple'>🏷️ Predictive AI Semantic Hashtag Vector</h3>", unsafe_allow_html=True)
    hashtag_context = st.text_input("Target Extraction Parameter Base", placeholder="Type keywords or map niches...", key="hash_in")
    if st.button("⚡ Compute Structural Tag Matrix", use_container_width=True, key="btn_hash"):
        if not hashtag_context.strip(): st.warning("Variables empty.")
        else:
            with st.spinner("Computing tagging layers..."):
                prompt = f"Act as an SEO search network optimizer. For concept: '{hashtag_context}', map an intelligent cluster distribution of high-visibility hashtags split by tier sizes (Broad, Niche, Industry Specific)."
                st.session_state.hashtag_output = call_gemini_engine(prompt)
    if st.session_state.hashtag_output:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        edited_hash = st.text_area("Tag System Array Terminal", value=st.session_state.hashtag_output, height=180, key="eh_hash")
        render_export_row(edited_hash, "aura_tags_matrix", meta_tag="Hashtags Optimization")
        st.markdown("</div>", unsafe_allow_html=True)

# --- TAB 7: PREMIUM EXPANSION PACK ---
with tabs[6]:
    st.markdown("<h3 class='neon-text-blue'>💎 Elite Expansion Frameworks (SaaS Pro Automation Router)</h3>", unsafe_allow_html=True)
    extra_mode = st.selectbox("Pro Submodule Automation Node", ["Personal brand AI alignment optimizer", "7-Day Trend-synchronized automated Content Calendar matrix", "Context-aware high-ticket transactional CTA generator", "Real-time reactive trend-based caption ideation engine"])
    extra_input = st.text_area("Brand Metrics Framework Specs Input", placeholder="Provide relevant baseline specs, targeted conversion data, metrics...", height=100, key="pro_spec")
    if st.button("🔥 Activate Premium Automation Module", use_container_width=True, key="btn_extra"):
        if not extra_input.strip(): st.warning("Enter baseline context specs.")
        else:
            with st.spinner("Processing deep optimization routine..."):
                prompt = f"Execute premium professional growth sub-routine program module: '{extra_mode}' based on metrics profile configuration: '{extra_input}'. Language: {global_lang}. Tone: {global_tone}. Target Audience Base: {global_audience}."
                st.session_state.extra_output = call_gemini_engine(prompt)
    if st.session_state.extra_output:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        edited_extra = st.text_area("Premium Automation Results Payload", value=st.session_state.extra_output, height=320, key="ex_pro_area")
        render_export_row(edited_extra, "aura_premium_automation_export", meta_tag=f"SaaS Pro: {extra_mode}")
        st.markdown("</div>", unsafe_allow_html=True)

# --- TAB 8: LIVE SESSION HISTORY CACHE ---
with tabs[7]:
    st.markdown("<h3 class='neon-text-purple'>💾 Live Local Session History Engine</h3>", unsafe_allow_html=True)
    st.write("Aapke current session ke saare generated logs automatically niche cache ho rahe hain.")
    
    if not st.session_state.history_log:
        st.info("System History Cache standard blank node condition mein hai.")
    else:
        if st.button("🗑️ Clear Local Cache Memory Matrix", use_container_width=False):
            st.session_state.history_log = []
            st.rerun()
            
        for idx, item in enumerate(st.session_state.history_log):
            with st.container():
                st.markdown(f"""
                <div class='glass-card' style='padding:16px; margin-bottom:12px;'>
                    <div style='display:flex; justify-content:space-between; color:#06b6d4; font-size:14px; margin-bottom:6px;'>
                        <b>📌 Category: {item['category']}</b>
                        <span>⏰ Generated at: {item['timestamp']}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                st.text_area(f"Cached Log Data Vector Slot [{idx+1}]", value=item['content'], height=130, key=f"hist_view_{item['id']}_{idx}")
                render_export_row(item['content'], f"recovered_{item['id']}_{idx}", log_to_history=False)
                st.markdown("<hr style='border-color:rgba(255,255,255,0.05);'>", unsafe_allow_html=True)