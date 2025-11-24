# Emily Call Recordings Dashboard

A collaborative audio recording dashboard with challenge tracking system built with FastAPI and vanilla JavaScript.

## Features

- **Public Dashboard**: View recordings, listen to audio, add challenges/comments
- **Admin Dashboard**: Upload recordings, delete files, manage challenges
- **Challenge System**: Track issues with status (Pending, In Progress, Done), add fixes, and collaborate
- **Modern UI**: Clean, responsive design with smooth animations

## Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: HTML, CSS, JavaScript (Vanilla)
- **Data Storage**: CSV files and JSON
- **Server**: Uvicorn

## Installation

1. Clone the repository:
```bash
git clone https://github.com/Thaider7/emily-call-recordings.git
cd emily-call-recordings
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the server:
```bash
uvicorn main:app --reload
```

4. Access the application:
- Public Dashboard: http://localhost:8000
- Admin Dashboard: http://localhost:8000/admin

## Project Structure

```
├── main.py                 # FastAPI backend
├── requirements.txt        # Python dependencies
├── metadata.csv           # Recording metadata
├── challenges.json        # Challenge tracking data
├── recordings/            # Audio files directory
└── static/
    ├── index.html         # Public dashboard
    ├── admin.html         # Admin dashboard
    ├── css/
    │   └── style.css      # Styles
    └── js/
        ├── app.js         # Public dashboard logic
        └── admin.js       # Admin dashboard logic
```

## Usage

### Public Dashboard
- View all recordings grouped by date
- Listen to audio files
- Add challenges/comments with your name

### Admin Dashboard
- Upload new recordings with phone number, date, and time
- Delete recordings
- Manage challenges: add fixes, update status
- View all challenge details

## Challenge System

Challenges can have three statuses:
- **Pending**: Newly added, needs attention
- **In Progress**: Being worked on
- **Done**: Resolved

Each challenge can have multiple fixes with timestamps.

## Security Features

- Filename sanitization to prevent directory traversal
- File type validation (audio files only)
- Concurrent access protection with asyncio locks
- URL encoding for special characters

## API Endpoints

### Recordings
- `GET /api/recordings` - Get all recordings
- `POST /api/recordings` - Upload new recording
- `DELETE /api/recordings/{filename}` - Delete recording

### Challenges
- `GET /api/challenges/{filename}` - Get challenges for a recording
- `POST /api/challenges/{filename}` - Add new challenge
- `POST /api/challenges/{filename}/{id}/fix` - Add fix to challenge
- `PATCH /api/challenges/{filename}/{id}/status` - Update challenge status

## Development

The server runs with auto-reload enabled for development:
```bash
uvicorn main:app --reload
```

## License

MIT License

## Author

Created for Emily Call Recordings tracking and collaboration.
