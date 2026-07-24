import streamlit as st
import datetime
import sqlite3
import pandas as pd

# 1. NATIVE THEME CONFIGURATION INJECTION
# Overrides Streamlit's internal engine options to maintain the dark cyberpunk aesthetic
st.config.set_option("theme.backgroundColor", "#0b0f19")
st.config.set_option("theme.secondaryBackgroundColor", "#111827")
st.config.set_option("theme.textColor", "#ffffff")
st.config.set_option("theme.primaryColor", "#38bdf8")

# 2. PAGE CONFIGURATION
st.set_page_config(
    page_title="Family Health & Remedy Companion",
    page_icon="🩺",
    layout="wide", 
    initial_sidebar_state="expanded"
)

# 3. DATABASE SETUP (SQLite Core)
def init_db():
    conn = sqlite3.connect("health_tracker.db")
    cursor = conn.cursor()
    
    # User accounts table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT
        )
    """)
    
    # Patient history logs table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patient_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            patient_name TEXT,
            age_group TEXT,
            duration_days INTEGER,
            symptoms TEXT,
            water_count INTEGER
        )
    """)
    conn.commit()
    conn.close()

def register_user(username, password):
    try:
        conn = sqlite3.connect("health_tracker.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False 

def check_user(username, password):
    conn = sqlite3.connect("health_tracker.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
    user = cursor.fetchone()
    conn.close()
    return user is not None

def log_patient_visit(name, age, days, symptoms_list, water):
    conn = sqlite3.connect("health_tracker.db")
    cursor = conn.cursor()
    current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    symptoms_str = ", ".join(symptoms_list)
    
    cursor.execute("""
        INSERT INTO patient_logs (timestamp, patient_name, age_group, duration_days, symptoms, water_count)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (current_time, name, age, days, symptoms_str, water))
    
    conn.commit()
    conn.close()

# Start database
init_db()

# Manage application state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'username' not in st.session_state:
    st.session_state.username = ""
if 'water_log' not in st.session_state: 
    st.session_state.water_log = 0

# --- ADVANCED DESIGN AND VISIBILITY CSS ---
st.markdown("""
    <style>
        /* Base application canvas background color */
        .stApp {
            background-color: #0b0f19 !important;
        }

        /* Ensure all text layers are fully visible against the dark mode canvas */
        .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp label, .stApp span {
            color: #ffffff !important;
        }

        /* Gradient header layout banner style */
        .main-header {
            background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%) !important;
            padding: 25px !important;
            border-radius: 14px !important;
            margin-bottom: 25px !important;
            text-align: center !important;
            border: 1px solid #4338ca !important;
            box-shadow: 0px 8px 32px rgba(99, 102, 241, 0.2) !important;
        }

        /* Card panels containers layout style */
        .section-box {
            background-color: #111827 !important;
            padding: 20px !important;
            border-radius: 12px !important;
            border-left: 5px solid #38bdf8 !important;
            margin-bottom: 20px !important;
            border-top: 1px solid #1f2937 !important;
            border-right: 1px solid #1f2937 !important;
            border-bottom: 1px solid #1f2937 !important;
        }

        /* INPUT BOX FIXES: Eliminate high-contrast white areas blocking inputs */
        div[data-baseweb="select"], div[role="combobox"], input, select, textarea {
            background-color: #0f172a !important;
            color: #ffffff !important;
            border: 1px solid #334155 !important;
        }

        /* Selected items capsules styling inside input elements */
        div[data-baseweb="tag"] {
            background-color: #1e293b !important;
            border: 1px solid #38bdf8 !important;
            color: #ffffff !important;
        }

        /* Selection dropdown lists styling */
        div[data-baseweb="popover"] ul {
            background-color: #0f172a !important;
            border: 1px solid #334155 !important;
        }
        div[data-baseweb="popover"] li {
            color: #ffffff !important;
            background-color: #0f172a !important;
        }
        div[data-baseweb="popover"] li:hover {
            background-color: #1e293b !important;
        }

        /* Placeholder guidelines hint visibility rules */
        ::placeholder {
            color: #64748b !important;
            opacity: 1 !important;
        }
    </style>
""", unsafe_allow_html=True)


# ==========================================
# PHASE 1: USER AUTHENTICATION GATEWAY
# ==========================================
if not st.session_state.logged_in:
    st.markdown("""
        <div class="main-header">
            <h1 style="color: white !important; margin: 0; font-size: 30px;">🔐 Secure Health Portal</h1>
            <p style="color: #93c5fd !important; margin: 5px 0 0 0;">Please log in or create a quick account profile to access the wellness system dashboards.</p>
        </div>
    """, unsafe_allow_html=True)
    
    login_tab, register_tab = st.tabs(["🔑 Log In to Account", "📝 Register New Account"])
    
    with login_tab:
        st.subheader("Welcome Back")
        login_user = st.text_input("Username:", key="login_username").strip()
        login_pass = st.text_input("Password:", type="password", key="login_password")
        
        if st.button("Log In Safely", type="primary", use_container_width=True):
            if check_user(login_user, login_pass):
                st.session_state.logged_in = True
                st.session_state.username = login_user
                st.toast("Welcome back!", icon="🔓")
                st.rerun()
            else:
                st.error("We couldn't find an account matching that username and password combination.")
                
    with register_tab:
        st.subheader("Create a Local Account Profile")
        reg_user = st.text_input("Choose a Username:", key="reg_username").strip()
        reg_pass = st.text_input("Choose a Password:", type="password", key="reg_password")
        
        if st.button("Create Account Profile", use_container_width=True):
            if reg_user and reg_pass:
                if register_user(reg_user, reg_pass):
                    st.success("Account created successfully! Head over to the login tab to sign in.")
                else:
                    st.error("That username is already taken. Please try another one.")
            else:
                st.warning("Please fill out both the username and password fields.")

# ==========================================
# PHASE 2: HEALTH METRICS AND REMEDY MAIN HOME
# ==========================================
else:
    # 4. MEDICAL DATABASE (Remedies, Target Concerns, Guidance Scripts)
    TREATMENT_PROFILES = {
        "Pain & Fever Relief": {
            "examples": "Paracetamol (Acetaminophen) or Ibuprofen",
            "treats": ["Headache", "Fever", "Sore Throat", "Body Aches", "Toothache"],
            "adult_advice": "Take Ibuprofen with food to avoid an upset stomach. Do not exceed 4,000mg of Paracetamol in a 24-hour window.",
            "child_advice": "⚠️ Use a liquid children's formula. Dose by your child's weight rather than their age. Never give Aspirin to children or teenagers."
        },
        "Allergies & Common Cold": {
            "examples": "Cetirizine, Loratadine, or Allergy Syrups",
            "treats": ["Runny Nose", "Sneezing", "Stuffy Nose", "Watery Eyes", "Itchy Nose"],
            "adult_advice": "Certain allergy medications can cause drowsiness. Avoid driving or operating machinery if you feel sleepy.",
            "child_advice": "⚠️ Cough, cold, and allergy multi-symptom syrups are generally not recommended for children under 6. Speak with a pediatrician first."
        },
        "Cough Relief": {
            "examples": "Cough Suppressants (for dry coughs) or Expectorants (for wet coughs with phlegm)",
            "treats": ["Cough", "Chest Congestion"],
            "adult_advice": "Stay hydrated by drinking plenty of warm fluids. Water works as a natural expectorant to thin out chest mucus.",
            "child_advice": "⚠️ Natural honey can soothe a cough effectively, but only for children OVER 1 year old. Never give honey to infants under 12 months."
        },
        "Stomach & Digestive Support": {
            "examples": "Antacids (like Tums), Pepto-Bismol, or Oral Hydration Salts (ORS)",
            "treats": ["Stomach Ache", "Nausea / Vomiting", "Diarrhea", "Gas / Bloating"],
            "adult_advice": "Follow a simple diet (toast, plain white rice, crackers, or bananas). Avoid heavy foods, spices, and dairy items.",
            "child_advice": "⚠️ Children can become dehydrated very rapidly during bouts of vomiting or diarrhea. Offer electrolyte drinks frequently."
        },
        "Heartburn & Acid Reflux": {
            "examples": "H2 Blockers (Famotidine) or liquid Antacids (Mylanta, Tums)",
            "treats": ["Heartburn", "Acid Reflux", "Sour Stomach"],
            "adult_advice": "Avoid lying down immediately after meals. Limit trigger foods like caffeine, carbonated drinks, citrus, or fatty meals before bedtime.",
            "child_advice": "⚠️ Frequent acid reflux patterns in young children should always be evaluated by a healthcare professional."
        },
        "Muscle Aches, Sprains & Swelling": {
            "examples": "Ibuprofen Gel, Diclofenac Gel, or Topical Pain Relief Patches",
            "treats": ["Muscle Strain", "Joint Pain", "Minor Swelling", "Backache"],
            "adult_advice": "Use the time-tested R.I.C.E method: Rest the area, apply Ice for 20 minutes, Compress gently with a wrap, and Elevate it.",
            "child_advice": "⚠️ Do not apply adult-strength topical heating rubs or cooling gels to children unless instructed by a doctor."
        },
        "Skin Care & Rash Relief": {
            "examples": "Hydrocortisone Cream (1%), Calamine Lotion, or pure Aloe Vera Gel",
            "treats": ["Mild Rash", "Itchy Skin", "Mosquito Bites", "Sunburn"],
            "adult_advice": "Apply a thin layer over the affected area 2 to 3 times a day. Avoid scratching to keep the skin safe from secondary infections.",
            "child_advice": "⚠️ Calamine lotion is very safe for general use on children. Avoid steroid creams on infants unless specifically prescribed."
        }
    }

    CRITICAL_SYMPTOMS = ["Chest Pain", "Trouble Breathing", "Severe Dizziness", "Very High Fever (Above 103°F / 39.4°C)", "Severe Abdominal Pain"]
    REGULAR_SYMPTOMS = sorted(list(set(symptom for profile in TREATMENT_PROFILES.values() for symptom in profile["treats"])))
    ALL_SYMPTOMS_LIST = CRITICAL_SYMPTOMS + REGULAR_SYMPTOMS

    # --- SIDEBAR COMPONENT OPTIONS ---
    with st.sidebar:
        st.markdown(f"#### 👤 Signed In As: `{st.session_state.username}`")
        if st.button("🚪 Log Out of Session", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.rerun()
            
        st.divider()
        st.markdown("<h4 style='color: #38bdf8 !important;'>🧮 Helpful Tracking Calculators</h4>", unsafe_allow_html=True)
        
        # FEATURE: Fever Temperature Converter
        with st.container(border=True):
            st.markdown("<b style='color: #f1f5f9 !important;'>🌡️ Fever Temperature Converter</b>", unsafe_allow_html=True)
            unit = st.selectbox("Your Thermometer Scale:", ["Fahrenheit (°F)", "Celsius (°C)"])
            val = st.number_input("Enter Temperature Value:", value=98.6 if "Fahrenheit" in unit else 37.0, step=0.1)
            if "Fahrenheit" in unit:
                conv = (val - 32) * 5/9
                st.info(f"Converted Reading: **{conv:.1f}°C**")
                if val >= 100.4: st.error("🚨 Fever Warning Threshold Cross")
            else:
                conv = (val * 9/5) + 32
                st.info(f"Converted Reading: **{conv:.1f}°F**")
                if val >= 38.0: st.error("🚨 Fever Warning Threshold Cross")

        # FEATURE: Body Mass Index (BMI) Tool
        with st.container(border=True):
            st.markdown("<b style='color: #f1f5f9 !important;'>⚖️ Quick Body Mass Index (BMI) Calculator</b>", unsafe_allow_html=True)
            w_kg = st.number_input("Weight (kg):", min_value=1.0, value=70.0)
            h_cm = st.number_input("Height (cm):", min_value=50.0, value=170.0)
            bmi = w_kg / ((h_cm / 100.0) ** 2)
            st.info(f"Your BMI Score: **{bmi:.1f}**")
            if bmi < 18.5: st.caption("Status: Under target ideal weight guidelines.")
            elif 18.5 <= bmi < 25.0: st.success("Status: Within normal, balanced range.")
            else: st.warning("Status: Above target ideal weight guidelines.")

        # FEATURE: Emergency Location Maps links
        st.divider()
        st.markdown("#### 🗺️ Local Emergency Services Finders")
        st.link_button("🏪 Find Nearby Pharmacies / Medical Shops", "http://maps.google.com/?q=pharmacy", use_container_width=True)
        st.link_button("🏥 Find Nearest Emergency Hospital Room", "http://maps.google.com/?q=hospital", use_container_width=True)

    # --- MAIN SYSTEM BANNER INTERFACE ---
    st.markdown(f"""
        <div class="main-header">
            <h1 style="color: white !important; margin: 0; font-size: 32px;">🩺 Family Home Health & Care Companion</h1>
            <p style="color: #93c5fd !important; margin: 5px 0 0 0; font-size: 16px;">Welcome back, <b>{st.session_state.username}</b>. Let's look over your family's health parameters safely today.</p>
        </div>
    """, unsafe_allow_html=True)

    st.error("**⚠️ IMPORTANT EDUCATIONAL NOTICE:** This system serves exclusively as a conceptual simulation for project evaluation. It presents curated wellness data reference files and must never substitute for real clinical care, professional decisions, or formal medical diagnoses.")

    st.divider()

    # --- STEP 1: PATIENT DEMOGRAPHICS ENTRY ---
    st.markdown("<div class='section-box'>", unsafe_allow_html=True)
    st.subheader("👤 Step 1: Tell Us About the Patient")
    col_name, col_age, col_days = st.columns(3)
    
    with col_name:
        p_name = st.text_input("Who is experiencing symptoms?", value=st.session_state.username).strip()
    with col_age:
        age_group = st.radio("What is their age bracket category?", ["Adult (18+ years old)", "Child (Under 18 years old)"], horizontal=True)
    with col_days:
        duration = st.slider("How many days have these symptoms been active?", min_value=1, max_value=14, value=1)
    st.markdown("</div>", unsafe_allow_html=True)

    # --- STEP 2: PRESENTATION SEARCH ARRAY CONTROLS ---
    st.subheader("📋 Step 2: Select Current Symptoms")
    filter_query = st.text_input("🔍 Quick Search Filter: Type keywords here to instantly pinpoint specific health tokens below:", placeholder="Type a symptom (e.g., cough, fever, stomach, rash)...")
    display_pool = [s for s in ALL_SYMPTOMS_LIST if filter_query.lower() in s.lower()] if filter_query else ALL_SYMPTOMS_LIST

    selected_symptoms = st.multiselect(
        f"Select every concern currently affecting {p_name}:",
        options=display_pool,
        placeholder="Click here to browse the complete list of symptoms..."
    )

    st.divider()

    # --- STEP 3: LOGIC ASSESSMENT RESULTS AREA ---
    if selected_symptoms:
        st.subheader("📊 Step 3: Care Assessment & Recommendations")
        
        left_layout, right_layout = st.columns([2, 1])
        
        with left_layout:
            # Danger Evaluation Flag Triggers
            bad_matches = set(selected_symptoms).intersection(set(CRITICAL_SYMPTOMS))
            if bad_matches or duration >= 7:
                st.markdown("""
                    <div style="background-color: #7f1d1d !important; padding: 15px !important; border-radius: 8px !important; border-left: 6px solid #ef4444 !important; margin-bottom: 20px !important; border-top: 1px solid #b91c1c !important; border-right: 1px solid #b91c1c !important; border-bottom: 1px solid #b91c1c !important;">
                        <h4 style="color: #fef2f2 !important; margin: 0;">🚨 CRITICAL ESCALATION NOTICE ENGAGED</h4>
                    </div>
                """, unsafe_allow_html=True)
                if bad_matches:
                    st.write(f"**High-Risk Warning Signs Spotted for {p_name}:** *{', '.join(bad_matches)}*")
                    st.write("🛑 **Urgent Action Directive:** Severe alert indicators discovered. Stop looking for home remedies. Please contact professional medical systems or head to an emergency hospital center immediately.")
                if duration >= 7:
                    st.write(f"**Prolonged Onset Alert:** Illness pattern has persisted for a notable length of time (**{duration} days**).")
                    st.write("⚠️ **Urgent Action Directive:** Standard counter remedies are meant for brief issues. Persistent symptoms need an in-person clinical review.")
                st.divider()

            # Layout options generation cycle loop
            st.markdown("#### 💊 Relevant Home Remedy Frameworks")
            report_text = f"FAMILY WELLNESS SUMMARY REPORT\nPatient Name: {p_name}\nAge Bracket: {age_group}\nSymptom Duration: {duration} day(s)\nSelected Symptoms: {', '.join(selected_symptoms)}\n\n"
            
            any_match = False
            for group, details in TREATMENT_PROFILES.items():
                overlap = set(selected_symptoms).intersection(set(details["treats"]))
                if overlap:
                    any_match = True
                    chosen_advice = details["adult_advice"] if age_group == "Adult (18+ years old)" else details["child_advice"]
                    report_text += f"[{group}]\n- Overlapping Symptoms: {', '.join(overlap)}\n- Typical Options: {details['examples']}\n- Guidelines: {chosen_advice}\n\n"
                    
                    with st.container(border=True):
                        st.markdown(f"<h4 style='color: #38bdf8 !important; margin: 0 0 4px 0;'>✨ {group} Care Context</h4>", unsafe_allow_html=True)
                        st.caption(f"**Addresses your selections:** {', '.join(overlap)}")
                        
                        sub_c1, sub_c2 = st.columns(2)
                        with sub_c1:
                            st.markdown(f"<div style='background-color: #0f172a !important; padding: 12px !important; border-radius: 8px !important; border: 1px solid #1e293b !important;'><b style='color:#f8fafc !important;'>Common Medicine Classes:</b><br><span style='color:#e2e8f0 !important;'>{details['examples']}</span></div>", unsafe_allow_html=True)
                        with sub_c2:
                            if age_group == "Adult (18+ years old)":
                                st.markdown(f"<div style='background-color: #064e3b !important; padding: 12px !important; border-radius: 8px !important; border: 1px solid #047857 !important;'><b style='color:#f8fafc !important;'>Adult Safety Guidelines:</b><br><span style='color:#e2e8f0 !important;'>{chosen_advice}</span></div>", unsafe_allow_html=True)
                            else:
                                st.markdown(f"<div style='background-color: #7f1d1d !important; padding: 12px !important; border-radius: 8px !important; border: 1px solid #b91c1c !important;'><b style='color:#f8fafc !important;'>Pediatric Precaution Guidelines:</b><br><span style='color:#e2e8f0 !important;'>{chosen_advice}</span></div>", unsafe_allow_html=True)
                                
            if not any_match:
                st.info("No standard over-the-counter medicine categories align with this exact combination of symptoms. Prioritize adequate rest and clear fluids.")
                report_text += "No standard medicine classifications perfectly matched.\n\n"

        with right_layout:
            # CLINICIAN BRIEFING DIALOGUE BOX
            st.markdown("#### 📝 Medical Consultation Script")
            st.write("Read this clear summary aloud to a health worker or doctor:")
            st.info(f"""
            * \"I'm sharing parameters regarding: **{p_name}**\"
            * \"They fall within the demographic bracket of: **{age_group}**\"
            * \"The issues have been consistently present for: **{duration} day(s)**\"
            * \"The primary tracked symptoms include: **{', '.join(selected_symptoms)}**\"
            """)
            
            # FLUID TRACKING ENGINE PANEL
            st.markdown("#### 💧 Daily Water Intake Counter")
            hc1, hc2 = st.columns(2)
            with hc1:
                if st.button("🥤 Log 1 Glass", use_container_width=True): st.session_state.water_log += 1
            with hc2:
                if st.button("➖ Remove 1 Glass", use_container_width=True):
                    if st.session_state.water_log > 0: st.session_state.water_log -= 1
                    
            tgt = 8
            perc = min(st.session_state.water_log / tgt, 1.0)
            st.progress(perc)
            st.markdown(f"**Intake Tracker:** {st.session_state.water_log} of {tgt} Recommended Daily Glasses")
            
            # DOSAGE TIMER PLANNING MATRIX BLOCK
            st.markdown("#### ⏰ Safety Dose Schedule Planner")
            track_med = st.text_input("What medicine are you tracking?", "Paracetamol")
            interval = st.selectbox("How many hours between doses?", [4, 6, 8, 12], format_func=lambda x: f"Every {x} Hours")
            
            curr_time = datetime.datetime.now().time()
            base_dt = datetime.datetime.combine(datetime.date.today(), curr_time)
            next_due = base_dt + datetime.timedelta(hours=int(interval))
            future_due = next_due + datetime.timedelta(hours=int(interval))
            
            st.markdown(f"Suggested timing blueprint for **{track_med}**:")
            st.code(f"⚡ Dose 1 (Current): {base_dt.strftime('%I:%M %p')}\n⚡ Dose 2 (Next Safe): {next_due.strftime('%I:%M %p')}\n⚡ Dose 3 (Follow Up): {future_due.strftime('%I:%M %p')}", language="text")
            
            # SAVING DATA EXECUTIONS CORE BUTTON
            st.divider()
            st.markdown("#### 💾 Save Record to Profile History")
            if st.button("🚀 Log Current Entry into SQLite Database", use_container_width=True, type="primary"):
                if not p_name:
                    st.warning("Please enter a patient profile name before committing database records.")
                else:
                    log_patient_visit(p_name, age_group, duration, selected_symptoms, st.session_state.water_log)
                    st.toast("Entry successfully saved to health_tracker.db", icon="💾")
                    st.success(f"Successfully recorded current symptom profile tracking logs for {p_name}!")

        # FILE WRITER EXPORT ENGINE BLOCK
        st.divider()
        st.subheader("📥 Export Digital Summary")
        st.download_button(
            label="💾 Download Summary Text Report Document (.txt)",
            data=report_text,
            file_name="patient_care_summary.txt",
            mime="text/plain",
            use_container_width=True
        )
    else:
        st.info("💡 **Awaiting Entry Values:** Complete the setup criteria options and select present symptoms within the main input dropdown area above to generate matching remedy insights.")

    # --- PROFESSOR TESTING SYSTEM BACKEND TAB PANE ---
    st.divider()
    with st.expander("🛠️ SYSTEM ADMINISTRATIVE TOOLSET: Database Row Terminal Dashboard (Professor Mode)", expanded=False):
        st.markdown("### 📊 Raw Relational Inspections: `patient_logs` SQL Table")
        st.write("This debugging feature executes an internal sql query (`SELECT * FROM patient_logs ORDER BY id DESC`) to verify structural state changes immediately inside the engine runtime environment.")
        
        if st.button("🔄 Execute Fresh Table Scan Fetch", use_container_width=True):
            conn = sqlite3.connect("health_tracker.db")
            df_logs = pd.read_sql_query("SELECT * FROM patient_logs ORDER BY id DESC", conn)
            conn.close()
            
            if not df_logs.empty:
                st.dataframe(df_logs, use_container_width=True)
                st.metric(label="Total Database Logs Stored", value=len(df_logs))
            else:
                st.warning("The table array query returned empty dataset vectors. Input entry metrics above to initialize rows.")
                
        if st.button("🗑️ Clear Entire Database History Log", use_container_width=True):
            conn = sqlite3.connect("health_tracker.db")
            conn.cursor().execute("DELETE FROM patient_logs")
            conn.commit()
            conn.close()
            st.success("Target database log records cleared from memory layers successfully.")

    # Application system footer structure layout lines
    st.markdown("<p style='text-align: center; color: #64748b; margin-top: 50px;'>Local Architecture Matrix: Serverless SQLite3 File Storage Engine • Streamlit View Layer Model State Controls</p>", unsafe_allow_html=True)