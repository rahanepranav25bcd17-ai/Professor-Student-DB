import streamlit as st
import pandas as pd
from streamlit_gsheets import GSheetsConnection

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="College DB Portal", page_icon="🎓", layout="centered")

# --- CONNECT TO DATABASE ---
conn = st.connection("gsheets", type=GSheetsConnection)

def load_data():
    try:
        df = conn.read(worksheet="Sheet1", ttl=5)
        expected_cols = ["App_No", "Name", "Father_Name", "Father_Work", "Address", "Phone", "Aadhar_No", "Photo_Link"]
        for col in expected_cols:
            if col not in df.columns:
                df[col] = ""
        return df
    except Exception as e:
        return None

data = load_data()

if data is None:
    st.error("⚠️ Database Connection Failed. Please check secrets.")
    st.stop()

# ==========================================
# 🛑 SIDEBAR NAVIGATION (THE SECURITY FIX)
# ==========================================
st.sidebar.title("🏫 Navigation")
page = st.sidebar.radio("Go to:", ["📝 Student Registration", "👨‍🏫 Professor Dashboard"])

# ==========================================
# PAGE 1: STUDENT ENTRY
# ==========================================
if page == "📝 Student Registration":
    st.title("🎓 Student Registration")
    st.markdown("---")
    st.info("Please fill your details carefully. For Photos, paste a Google Drive link.")

    with st.form("entry_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            app_no = st.text_input("Application Number (ID)*")
            name = st.text_input("Full Name*")
            phone = st.text_input("Phone Number*")
            aadhar = st.text_input("Aadhar Card Number")
        
        with col2:
            father = st.text_input("Father's Name")
            work = st.text_input("Father's Occupation")
            photo_link = st.text_input("Link to Photo (Google Drive)")
            address = st.text_area("Permanent Address")

        submitted = st.form_submit_button("💾 Save Data")

        if submitted:
            if app_no and name and phone:
                existing_ids = data['App_No'].astype(str).values
                if str(app_no) in existing_ids:
                    st.error("❌ Error: This ID is already registered!")
                else:
                    new_student = pd.DataFrame([{
                        "App_No": app_no, "Name": name, "Father_Name": father,
                        "Father_Work": work, "Address": address, "Phone": phone,
                        "Aadhar_No": aadhar, "Photo_Link": photo_link
                    }])
                    updated_df = pd.concat([data, new_student], ignore_index=True)
                    conn.update(worksheet="Sheet1", data=updated_df)
                    st.success(f"✅ Success! {name} has been added.")
                    st.balloons()
            else:
                st.warning("⚠️ Please fill all required fields (*)")

# ==========================================
# PAGE 2: PROFESSOR DASHBOARD (SECURE)
# ==========================================
elif page == "👨‍🏫 Professor Dashboard":
    st.title("👨‍🏫 Faculty Search Portal")
    st.markdown("---")
    
    # 🔒 The Password Lock
    # Because we are on a new 'Page', this resets every time you come here!
    pwd = st.text_input("🔑 Enter Admin Password to Unlock:", type="password")
    
    if pwd == "admin":  # Password is still 'admin'
        st.success("🔓 Access Granted")
        
        query = st.text_input("🔎 Search by Name or ID:")
        
        if query:
            results = data[
                data['App_No'].astype(str).str.contains(query, case=False) |
                data['Name'].astype(str).str.contains(query, case=False)
            ]
            
            if not results.empty:
                st.info(f"Found {len(results)} record(s):")
                for index, row in results.iterrows():
                    with st.expander(f"📄 {row['Name']} ({row['App_No']})", expanded=True):
                        st.write(f"**Name:** {row['Name']}")
                        st.write(f"**Phone:** {row['Phone']}")
                        st.write(f"**Address:** {row['Address']}")
                        st.write(f"**Father:** {row['Father_Name']}")
                        st.write(f"**Aadhar:** {row['Aadhar_No']}")
                        if row['Photo_Link']:
                            st.markdown(f"[🔗 View Photo]({row['Photo_Link']})")
            else:
                st.warning("❌ No student found.")
        
        st.divider()
        with st.expander("📂 View Full Database"):
            st.dataframe(data)
            
    elif pwd:
        st.error("❌ Wrong Password")
    else:
        st.info("Please enter password to view data.")
