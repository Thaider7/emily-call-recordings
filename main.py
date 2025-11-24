from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import os
from datetime import datetime
from typing import List, Dict, Optional
import shutil
import asyncio
import re
import json
import uuid

app = FastAPI()

# Configuration
UPLOAD_DIR = "recordings"
METADATA_FILE = "metadata.csv"
CHALLENGES_FILE = "challenges.json"
ALLOWED_EXTENSIONS = {'.wav', '.mp3', '.m4a', '.ogg'}

# Concurrency Lock
data_lock = asyncio.Lock()
challenges_lock = asyncio.Lock()

# Ensure directories exist
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

if not os.path.exists(METADATA_FILE):
    df = pd.DataFrame(columns=["Filename", "Phone Number", "Date", "Time", "Upload Timestamp"])
    df.to_csv(METADATA_FILE, index=False)

if not os.path.exists(CHALLENGES_FILE):
    with open(CHALLENGES_FILE, 'w') as f:
        json.dump({}, f)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

def sanitize_filename(filename: str) -> str:
    # Remove any directory traversal characters and keep only safe alphanumerics
    filename = os.path.basename(filename)
    return re.sub(r'[^a-zA-Z0-9_.-]', '_', filename)

def is_allowed_file(filename: str) -> bool:
    ext = os.path.splitext(filename)[1].lower()
    return ext in ALLOWED_EXTENSIONS

@app.get("/")
async def read_index():
    return FileResponse('static/index.html')

@app.get("/admin")
async def read_admin():
    return FileResponse('static/admin.html')

@app.get("/api/recordings")
async def get_recordings():
    async with data_lock:
        if os.path.exists(METADATA_FILE):
            try:
                df = pd.read_csv(METADATA_FILE)
                # Sort by Date desc, Time desc
                if not df.empty:
                    df['Date'] = pd.to_datetime(df['Date'])
                    df = df.sort_values(by=['Date', 'Time'], ascending=[False, False])
                    # Convert back to string for JSON serialization
                    df['Date'] = df['Date'].dt.strftime('%Y-%m-%d')
                    return df.to_dict(orient="records")
            except Exception:
                return []
    return []

@app.post("/api/recordings")
async def upload_recording(
    file: UploadFile = File(...),
    phone_number: str = Form(...),
    date: str = Form(...),
    time: str = Form(...)
):
    if not is_allowed_file(file.filename):
        raise HTTPException(status_code=400, detail="Invalid file type. Only audio files allowed.")

    safe_filename = sanitize_filename(file.filename)
    
    # Ensure unique filename to prevent overwriting
    base, ext = os.path.splitext(safe_filename)
    counter = 1
    while os.path.exists(os.path.join(UPLOAD_DIR, safe_filename)):
        safe_filename = f"{base}_{counter}{ext}"
        counter += 1

    try:
        file_path = os.path.join(UPLOAD_DIR, safe_filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        new_data = {
            "Filename": safe_filename,
            "Phone Number": phone_number,
            "Date": date,
            "Time": time,
            "Upload Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        async with data_lock:
            df = pd.read_csv(METADATA_FILE)
            df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
            df.to_csv(METADATA_FILE, index=False)
        
        return {"message": "Successfully uploaded"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/recordings/{filename}")
async def delete_recording(filename: str):
    # Don't sanitize - we need to match the filename in metadata.csv exactly
    # The filename in metadata.csv is the sanitized version from upload
    
    print(f"DELETE request for filename: '{filename}'")
    print(f"Filename type: {type(filename)}, length: {len(filename)}")
    
    try:
        async with data_lock:
            # Remove from CSV
            df = pd.read_csv(METADATA_FILE)
            print(f"All filenames in CSV: {df['Filename'].tolist()}")
            
            # Find the matching filename
            matching_rows = df[df['Filename'] == filename]
            print(f"Matching rows: {len(matching_rows)}")
            
            if matching_rows.empty:
                raise HTTPException(status_code=404, detail=f"Recording not found: {filename}")
            
            # Get the actual filename to delete
            actual_filename = matching_rows.iloc[0]['Filename']
            
            # Remove from dataframe
            df = df[df['Filename'] != filename]
            df.to_csv(METADATA_FILE, index=False)
        
        # Remove file - use the actual filename from CSV
        file_path = os.path.join(UPLOAD_DIR, actual_filename)
        if os.path.exists(file_path):
            os.remove(file_path)
            
        return {"message": "Successfully deleted"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Endpoint to serve audio files directly
@app.get("/recordings/{filename}")
async def get_audio(filename: str):
    safe_filename = sanitize_filename(filename)
    file_path = os.path.join(UPLOAD_DIR, safe_filename)
    if os.path.exists(file_path):
        return FileResponse(file_path)
    raise HTTPException(status_code=404, detail="File not found")

# Challenge Management Endpoints
@app.get("/api/challenges/{filename}")
async def get_challenges(filename: str):
    # Don't sanitize - use filename as-is to match metadata
    async with challenges_lock:
        try:
            with open(CHALLENGES_FILE, 'r') as f:
                challenges_data = json.load(f)
            return challenges_data.get(filename, [])
        except Exception:
            return []

@app.post("/api/challenges/{filename}")
async def add_challenge(
    filename: str,
    comment: str = Form(...),
    user: str = Form(...)
):
    # Don't sanitize - use filename as-is to match metadata
    
    new_challenge = {
        "id": str(uuid.uuid4()),
        "comment": comment,
        "user": user,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "fixes": [],
        "status": "Pending"
    }
    
    async with challenges_lock:
        try:
            with open(CHALLENGES_FILE, 'r') as f:
                challenges_data = json.load(f)
            
            if filename not in challenges_data:
                challenges_data[filename] = []
            
            challenges_data[filename].append(new_challenge)
            
            with open(CHALLENGES_FILE, 'w') as f:
                json.dump(challenges_data, f, indent=2)
            
            return {"message": "Challenge added successfully", "challenge": new_challenge}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/challenges/{filename}/{challenge_id}/fix")
async def add_fix(
    filename: str,
    challenge_id: str,
    fix_text: str = Form(...)
):
    # Don't sanitize - use filename as-is to match metadata
    
    new_fix = {
        "fix_text": fix_text,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    async with challenges_lock:
        try:
            with open(CHALLENGES_FILE, 'r') as f:
                challenges_data = json.load(f)
            
            if filename in challenges_data:
                for challenge in challenges_data[filename]:
                    if challenge["id"] == challenge_id:
                        challenge["fixes"].append(new_fix)
                        break
                
                with open(CHALLENGES_FILE, 'w') as f:
                    json.dump(challenges_data, f, indent=2)
                
                return {"message": "Fix added successfully"}
            
            raise HTTPException(status_code=404, detail="Challenge not found")
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

@app.patch("/api/challenges/{filename}/{challenge_id}/status")
async def update_status(
    filename: str,
    challenge_id: str,
    status: str = Form(...)
):
    # Don't sanitize - use filename as-is to match metadata
    
    if status not in ["Pending", "In Progress", "Done"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    
    async with challenges_lock:
        try:
            with open(CHALLENGES_FILE, 'r') as f:
                challenges_data = json.load(f)
            
            if filename in challenges_data:
                for challenge in challenges_data[filename]:
                    if challenge["id"] == challenge_id:
                        challenge["status"] = status
                        break
                
                with open(CHALLENGES_FILE, 'w') as f:
                    json.dump(challenges_data, f, indent=2)
                
                return {"message": "Status updated successfully"}
            
            raise HTTPException(status_code=404, detail="Challenge not found")
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
