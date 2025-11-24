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
