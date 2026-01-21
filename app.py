import streamlit as st
import pandas as pd
from streamlit_gsheets import GSheetsConnection

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="College DB Portal", page_icon="🎓", layout="centered")

# --- TITLE ---
st.title("🎓 Student Database System")
st.markdown("---")

# --- CONNECT TO DATABASE ---
conn = st.connection("gsheets", type=GSheetsConnection)

# --- LOAD DATA FUNCTION ---
def load_data():
    try:
        df = conn.read(worksheet="Sheet1", ttl=5)
        # Ensure all columns exist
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

# --- TABS ---
tab1, tab2 = st.tabs(["📝 Student Registration", "👨‍🏫 Professor Dashboard"])

# ==========================================
# MODE 1: STUDENT ENTRY
# ==========================================
with tab1:
    st.write("### New Student Registration")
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
# MODE 2: PROFESSOR DASHBOARD
# ==========================================
with tab2:
    st.write("### 👨‍🏫 Faculty Search")
    pwd = st.text_input("Enter Admin Password", type="password")
    
    if pwd == "admin":  # PASSWORD IS 'admin'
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