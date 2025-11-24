import streamlit as st
import pandas as pd
import os
from datetime import datetime

# Configuration
UPLOAD_DIR = "recordings"
METADATA_FILE = "metadata.csv"

# Ensure directories exist
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

if not os.path.exists(METADATA_FILE):
    df = pd.DataFrame(columns=["Filename", "Phone Number", "Date", "Time", "Upload Timestamp"])
    df.to_csv(METADATA_FILE, index=False)

st.set_page_config(page_title="Audio Collection Dashboard", layout="centered")

st.title("📞 Audio Recording Upload")

# Form for data entry
with st.form("upload_form", clear_on_submit=True):
    st.subheader("Upload New Recording")
    
    uploaded_file = st.file_uploader("Choose an audio file", type=['wav', 'mp3', 'm4a', 'ogg'])
    
    col1, col2 = st.columns(2)
    with col1:
        phone_number = st.text_input("Phone Number", placeholder="e.g., +1234567890")
    with col2:
        date_val = st.date_input("Date of Call", value=datetime.now())
        
    time_val = st.time_input("Time of Call", value=datetime.now())
    
    submitted = st.form_submit_button("Save Recording")

    if submitted:
        if uploaded_file is not None and phone_number:
            # Save file
            file_path = os.path.join(UPLOAD_DIR, uploaded_file.name)
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            # Save metadata
            new_data = {
                "Filename": uploaded_file.name,
                "Phone Number": phone_number,
                "Date": date_val.strftime("%Y-%m-%d"),
                "Time": time_val.strftime("%H:%M:%S"),
                "Upload Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            df = pd.read_csv(METADATA_FILE)
            df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
            df.to_csv(METADATA_FILE, index=False)
            
            st.success(f"✅ Saved '{uploaded_file.name}' successfully!")
        else:
            st.error("⚠️ Please upload a file and enter a phone number.")

# Display History
st.divider()

if os.path.exists(METADATA_FILE):
    df = pd.read_csv(METADATA_FILE)
    
    # Metric: Total Number of calls
    total_calls = len(df)
    st.metric(label="Total Number of calls for Emily", value=total_calls)
    
    st.subheader("Recordings by Date")
    
    if not df.empty:
        # Sort by Date descending, then Time descending
        df['Date'] = pd.to_datetime(df['Date'])
        df = df.sort_values(by=['Date', 'Time'], ascending=[False, False])
        
        # Group by Date
        unique_dates = df['Date'].dt.date.unique()
        
        for date_val in unique_dates:
            st.markdown(f"### Date: {date_val.strftime('%m/%d/%Y')}")
            
            # Filter for this date
            day_records = df[df['Date'].dt.date == date_val]
            
            # Display records for this date
            for _, row in day_records.iterrows():
                with st.expander(f"📞 {row['Phone Number']} - {row['Time']}"):
                    st.write(f"**Time:** {row['Time']}")
                    st.write(f"**Phone:** {row['Phone Number']}")
                    st.write(f"**File:** {row['Filename']}")
                    
                    # Audio player
                    file_path = os.path.join(UPLOAD_DIR, row['Filename'])
                    if os.path.exists(file_path):
                        st.audio(file_path)
                    else:
                        st.warning("Audio file not found.")
    else:
        st.info("No recordings uploaded yet.")
else:
    st.info("No recordings uploaded yet.")
