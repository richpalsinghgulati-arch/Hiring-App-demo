# 🎯 Hiring Drive Management Web App

A full-stack web application for managing hiring drives, panelist availability, and candidate bookings. Built with **FastAPI** (backend), **Streamlit** (frontend), and **SQLite** (database).

## 📋 Features

### 1. **Panelist Dashboard**
- View all active hiring drives across domains (Health, CPQ, Finance, Insurance, Comms, Common Pool)
- See drive details: Level (TC, STC, Manager, SM), domain, and slots needed
- Submit 1-hour availability slots linked to a specific drive

### 2. **Recruiter Workspace**
- Master list of all available slots from all panelists
- Book slots by adding candidate names and comments
- Track booking status in real-time (Available → Booked)

### 3. **Manager Analytics**
- **Gap Report**: See Total Required slots vs Total Confirmed for each drive
- **Panelist Tracker**: 
  - List of panelists who provided slots with their slot counts
  - Identify panelists who haven't responded yet
- **Filters**: By role (Manager/SM) and domain
- **Slack Integration**: Auto-generate Slack messages for high-priority gaps

## 🏗️ Project Structure

```
Hiring-App-demo/
├── backend/
│   └── main.py                 # FastAPI server with all endpoints
├── frontend/
│   └── app.py                  # Streamlit UI with 3 interfaces
├── database/
│   └── models.py               # SQLite models and initialization
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## 🗄️ Database Schema

### Tables:
- **drives**: Hiring drives with level, domain, dates, and slot requirements
- **panelists**: Panelist profiles with role and domain
- **slots**: 1-hour availability slots with booking status
- **domains**: Reference table for domain types

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Initialize Database (Auto)
Database initializes automatically on first run via `database/models.py`

### 3. Start the Backend (FastAPI)
```bash
python backend/main.py
```
- Server runs on `http://localhost:8000`
- API docs available at `http://localhost:8000/docs`

### 4. Start the Frontend (Streamlit)
In a new terminal:
```bash
streamlit run frontend/app.py
```
- App opens at `http://localhost:8501`
- Will auto-connect to backend API

## 📡 API Endpoints

### Drives
- `GET /api/drives` - List all active drives
- `POST /api/drives` - Create a new drive
- `GET /api/drives/{drive_id}` - Get drive details

### Panelists
- `GET /api/panelists` - List all panelists
- `POST /api/panelists` - Create a new panelist

### Slots
- `GET /api/slots` - List all slots (filter by drive_id, panelist_id, status)
- `POST /api/slots` - Submit availability slot
- `PATCH /api/slots/{slot_id}` - Book a slot

### Analytics
- `GET /api/analytics/gap-report` - Gap analysis by drive
- `GET /api/analytics/panelist-tracker` - Panelist response tracking
- `GET /api/slack/high-priority-gaps` - Slack message for gaps

## 📊 Sample Workflow

### 1. Create a Hiring Drive
```bash
curl -X POST http://localhost:8000/api/drives \
  -H "Content-Type: application/json" \
  -d '{"name":"Q2 2026 CPQ Hiring","level":"Manager","domain":"CPQ","start_date":"2026-04-20","end_date":"2026-05-20","total_required":5}'
```

### 2. Create a Panelist
```bash
curl -X POST http://localhost:8000/api/panelists \
  -H "Content-Type: application/json" \
  -d '{"name":"John Doe","email":"john@example.com","role":"Manager","domain":"CPQ"}'
```

### 3. Submit Availability Slot
```bash
curl -X POST http://localhost:8000/api/slots \
  -H "Content-Type: application/json" \
  -d '{"drive_id":1,"panelist_id":1,"slot_time":"2026-04-22 10:00:00"}'
```

### 4. Book a Slot
```bash
curl -X PATCH http://localhost:8000/api/slots/1 \
  -H "Content-Type: application/json" \
  -d '{"candidate_name":"Alice Smith","comment":"Strong background in CPQ"}'
```

### 5. View Gap Report
```bash
curl http://localhost:8000/api/analytics/gap-report?domain=CPQ
```

## 🎨 UI Navigation

### Sidebar Menu
- **Panelist Dashboard**: Submit your availability
- **Recruiter Workspace**: Book candidates
- **Manager Analytics**: View gaps and tracking

### Key Features
- Real-time refresh buttons on each page
- Interactive data tables with sorting/filtering
- High-priority gap alerts
- Slack message templates

## 🔧 Development Notes

### Auto-Database Initialization
- `database/models.py` creates all tables and default domains on import
- Safe to call multiple times (uses `CREATE TABLE IF NOT EXISTS`)

### CORS Enabled
- Backend allows requests from all origins (can be restricted in production)

### Error Handling
- API returns appropriate HTTP status codes
- Frontend displays user-friendly error messages

## 📝 Example Data Setup

```python
# In Python shell or as a script:
import requests

BASE_URL = "http://localhost:8000/api"

# Create drives
drives_data = [
    {"name":"Q2 2026 CPQ","level":"TC","domain":"CPQ","start_date":"2026-04-20","end_date":"2026-05-20","total_required":3},
    {"name":"Q2 2026 Finance","level":"STC","domain":"Finance","start_date":"2026-04-20","end_date":"2026-05-20","total_required":4},
]

for drive in drives_data:
    requests.post(f"{BASE_URL}/drives", json=drive)

# Create panelists
panelists_data = [
    {"name":"Alice Manager","email":"alice@company.com","role":"Manager","domain":"CPQ"},
    {"name":"Bob SM","email":"bob@company.com","role":"SM","domain":"Finance"},
]

for panelist in panelists_data:
    requests.post(f"{BASE_URL}/panelists", json=panelist)
```

## 🐛 Troubleshooting

### Backend won't start
- Ensure port 8000 is available: `lsof -i :8000`
- Check Python version (requires 3.8+)

### Frontend can't connect to API
- Verify backend is running: `curl http://localhost:8000/health`
- Check firewall/network settings

### Database locked
- Only one process should write at a time
- Delete `database/hiring_app.db` to reset (will recreate on next run)

## 📦 Tech Stack
- **Backend**: FastAPI 0.104.1
- **Frontend**: Streamlit 1.28.1
- **Database**: SQLite 3
- **Language**: Python 3.8+

## 📄 License
Open source - feel free to modify and extend!

---

**Created**: April 16, 2026  
**Version**: 1.0.0