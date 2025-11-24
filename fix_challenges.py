import re

# Read the file
with open('main.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Remove sanitization from challenge endpoints
# Replace safe_filename = sanitize_filename(filename) with just using filename directly in challenge endpoints

# Pattern 1: In get_challenges
content = re.sub(
    r'(@app\.get\("/api/challenges/\{filename\}"\)\s+async def get_challenges\(filename: str\):\s+)safe_filename = sanitize_filename\(filename\)(\s+async with challenges_lock:.*?return challenges_data\.get\()safe_filename',
    r'\1# Use filename directly for challenges\2filename',
    content,
    flags=re.DOTALL
)

# Pattern 2: In add_challenge  
content = re.sub(
    r'(@app\.post\("/api/challenges/\{filename\}"\).*?async def add_challenge\(.*?\):\s+)safe_filename = sanitize_filename\(filename\)',
    r'\1# Use filename directly for challenges',
    content,
    flags=re.DOTALL
)

# Replace safe_filename with filename in add_challenge body
content = re.sub(
    r'(async def add_challenge\(.*?\):.*?if safe_filename not in challenges_data:.*?challenges_data\[)safe_filename(\] = \[\].*?challenges_data\[)safe_filename',
    r'\1filename\2filename',
    content,
    flags=re.DOTALL
)

# Pattern 3: In add_fix
content = re.sub(
    r'(@app\.post\("/api/challenges/\{filename\}/\{challenge_id\}/fix"\).*?async def add_fix\(.*?\):\s+)safe_filename = sanitize_filename\(filename\)',
    r'\1# Use filename directly for challenges',
    content,
    flags=re.DOTALL
)

content = re.sub(
    r'(async def add_fix\(.*?\):.*?if )safe_filename( in challenges_data:)',
    r'\1filename\2',
    content,
    flags=re.DOTALL
)

# Pattern 4: In update_status
content = re.sub(
    r'(@app\.patch\("/api/challenges/\{filename\}/\{challenge_id\}/status"\).*?async def update_status\(.*?\):\s+)safe_filename = sanitize_filename\(filename\)',
    r'\1# Use filename directly for challenges',
    content,
    flags=re.DOTALL
)

content = re.sub(
    r'(async def update_status\(.*?\):.*?if )safe_filename( in challenges_data:)',
    r'\1filename\2',
    content,
    flags=re.DOTALL
)

# Write back
with open('main.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed main.py - removed sanitization from challenge endpoints")
