from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional
import sys
from pathlib import Path

# Add parent directory to path to import database module
sys.path.insert(0, str(Path(__file__).parent.parent))

from database.models import get_connection, init_db

app = FastAPI(title="Hiring Drive Management API", version="1.0.0")

# Add CORS middleware to allow frontend to communicate
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
async def startup():
    init_db()

# ============ Pydantic Models ============

class DriveCreate(BaseModel):
    name: str
    level: str
    domain: str
    start_date: str
    end_date: str
    total_required: int

class DriveResponse(DriveCreate):
    id: int
    status: str
    created_at: str
    updated_at: str

class PanalistCreate(BaseModel):
    name: str
    email: str
    role: str
    domain: str

class PanalistResponse(PanalistCreate):
    id: int
    created_at: str

class SlotCreate(BaseModel):
    drive_id: int
    panelist_id: int
    slot_time: str

class SlotUpdate(BaseModel):
    candidate_name: str
    comment: Optional[str] = None

class SlotResponse(BaseModel):
    id: int
    drive_id: int
    panelist_id: int
    slot_time: str
    status: str
    candidate_name: Optional[str]
    comment: Optional[str]
    created_at: str
    updated_at: str

# ============ Drives Endpoints ============

@app.get("/api/drives", response_model=List[DriveResponse])
def get_drives(domain: Optional[str] = None, level: Optional[str] = None):
    """Get all drives, optionally filtered by domain and level."""
    conn = get_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM drives WHERE status='Active'"
    params = []
    
    if domain:
        query += " AND domain=?"
        params.append(domain)
    if level:
        query += " AND level=?"
        params.append(level)
    
    cursor.execute(query, params)
    drives = cursor.fetchall()
    conn.close()
    
    return [dict(drive) for drive in drives]

@app.post("/api/drives", response_model=DriveResponse)
def create_drive(drive: DriveCreate):
    """Create a new drive."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO drives (name, level, domain, start_date, end_date, total_required)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (drive.name, drive.level, drive.domain, drive.start_date, drive.end_date, drive.total_required))
    
    conn.commit()
    drive_id = cursor.lastrowid
    conn.close()
    
    # Fetch and return the created drive
    return get_drive_by_id(drive_id)

@app.get("/api/drives/{drive_id}", response_model=DriveResponse)
def get_drive_by_id(drive_id: int):
    """Get a specific drive by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM drives WHERE id=?", (drive_id,))
    drive = cursor.fetchone()
    conn.close()
    
    if not drive:
        raise HTTPException(status_code=404, detail="Drive not found")
    
    return dict(drive)

# ============ Panelists Endpoints ============

@app.get("/api/panelists", response_model=List[PanalistResponse])
def get_panelists(domain: Optional[str] = None, role: Optional[str] = None):
    """Get all panelists, optionally filtered by domain and role."""
    conn = get_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM panelists"
    params = []
    
    if domain:
        query += " WHERE domain=?"
        params.append(domain)
    if role:
        if domain:
            query += " AND role=?"
        else:
            query += " WHERE role=?"
        params.append(role)
    
    cursor.execute(query, params)
    panelists = cursor.fetchall()
    conn.close()
    
    return [dict(p) for p in panelists]

@app.post("/api/panelists", response_model=PanalistResponse)
def create_panelist(panelist: PanalistCreate):
    """Create a new panelist."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO panelists (name, email, role, domain)
            VALUES (?, ?, ?, ?)
        ''', (panelist.name, panelist.email, panelist.role, panelist.domain))
        
        conn.commit()
        panelist_id = cursor.lastrowid
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))
    
    conn.close()
    
    # Fetch and return the created panelist
    cursor = get_connection().cursor()
    cursor.execute("SELECT * FROM panelists WHERE id=?", (panelist_id,))
    result = cursor.fetchone()
    return dict(result)

# ============ Slots Endpoints ============

@app.get("/api/slots", response_model=List[SlotResponse])
def get_slots(drive_id: Optional[int] = None, panelist_id: Optional[int] = None, status: Optional[str] = None):
    """Get all slots, optionally filtered."""
    conn = get_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM slots WHERE 1=1"
    params = []
    
    if drive_id:
        query += " AND drive_id=?"
        params.append(drive_id)
    if panelist_id:
        query += " AND panelist_id=?"
        params.append(panelist_id)
    if status:
        query += " AND status=?"
        params.append(status)
    
    cursor.execute(query, params)
    slots = cursor.fetchall()
    conn.close()
    
    return [dict(s) for s in slots]

@app.post("/api/slots", response_model=SlotResponse)
def create_slot(slot: SlotCreate):
    """Create a new availability slot."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO slots (drive_id, panelist_id, slot_time, status)
            VALUES (?, ?, ?, 'Available')
        ''', (slot.drive_id, slot.panelist_id, slot.slot_time))
        
        conn.commit()
        slot_id = cursor.lastrowid
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))
    
    conn.close()
    
    # Fetch and return the created slot
    cursor = get_connection().cursor()
    cursor.execute("SELECT * FROM slots WHERE id=?", (slot_id,))
    result = cursor.fetchone()
    return dict(result)

@app.patch("/api/slots/{slot_id}", response_model=SlotResponse)
def book_slot(slot_id: int, update: SlotUpdate):
    """Book a slot by adding candidate and comment."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE slots 
        SET status='Booked', candidate_name=?, comment=?, updated_at=CURRENT_TIMESTAMP
        WHERE id=?
    ''', (update.candidate_name, update.comment, slot_id))
    
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Slot not found")
    
    conn.commit()
    
    # Fetch and return the updated slot
    cursor.execute("SELECT * FROM slots WHERE id=?", (slot_id,))
    result = cursor.fetchone()
    conn.close()
    
    return dict(result)

# ============ Analytics Endpoints ============

@app.get("/api/analytics/gap-report")
def get_gap_report(domain: Optional[str] = None, level: Optional[str] = None):
    """Get gap report: Total Required vs Total Confirmed."""
    conn = get_connection()
    cursor = conn.cursor()
    
    query = '''
        SELECT d.id, d.name, d.domain, d.level, d.total_required,
               COUNT(CASE WHEN s.status='Booked' THEN 1 END) as confirmed_slots
        FROM drives d
        LEFT JOIN slots s ON d.id = s.drive_id
        WHERE d.status='Active'
    '''
    params = []
    
    if domain:
        query += " AND d.domain=?"
        params.append(domain)
    if level:
        query += " AND d.level=?"
        params.append(level)
    
    query += " GROUP BY d.id"
    
    cursor.execute(query, params)
    results = cursor.fetchall()
    conn.close()
    
    gaps = []
    for row in results:
        gap = {
            "drive_id": row[0],
            "drive_name": row[1],
            "domain": row[2],
            "level": row[3],
            "total_required": row[4],
            "confirmed_slots": row[5],
            "gap": row[4] - row[5],
            "is_high_priority": (row[4] - row[5]) > 0
        }
        gaps.append(gap)
    
    return gaps

@app.get("/api/analytics/panelist-tracker")
def get_panelist_tracker(domain: Optional[str] = None, role: Optional[str] = None):
    """Get panelist tracker: who provided slots and who hasn't."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Get panelists who provided slots
    query_provided = '''
        SELECT p.id, p.name, p.email, p.role, p.domain, COUNT(s.id) as slot_count
        FROM panelists p
        LEFT JOIN slots s ON p.id = s.panelist_id
        WHERE s.id IS NOT NULL
    '''
    params_provided = []
    
    if domain:
        query_provided += " AND p.domain=?"
        params_provided.append(domain)
    if role:
        query_provided += " AND p.role=?"
        params_provided.append(role)
    
    query_provided += " GROUP BY p.id"
    
    cursor.execute(query_provided, params_provided)
    provided = [dict(p) for p in cursor.fetchall()]
    
    # Get panelists who haven't provided slots
    query_not_provided = '''
        SELECT DISTINCT p.id, p.name, p.email, p.role, p.domain, 0 as slot_count
        FROM panelists p
        LEFT JOIN slots s ON p.id = s.panelist_id
        WHERE s.id IS NULL
    '''
    params_not = []
    
    if domain:
        query_not_provided += " AND p.domain=?"
        params_not.append(domain)
    if role:
        query_not_provided += " AND p.role=?"
        params_not.append(role)
    
    cursor.execute(query_not_provided, params_not)
    not_provided = [dict(p) for p in cursor.fetchall()]
    
    conn.close()
    
    return {
        "panelists_with_slots": provided,
        "panelists_without_slots": not_provided
    }

# ============ Slack Message Generation ============

@app.get("/api/slack/high-priority-gaps")
def get_slack_high_priority_gaps():
    """Generate Slack message for high-priority gaps."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT d.name, d.domain, d.level, d.total_required, COUNT(s.id) as confirmed
        FROM drives d
        LEFT JOIN slots s ON d.id = s.drive_id AND s.status='Booked'
        WHERE d.status='Active'
        GROUP BY d.id
        HAVING (d.total_required - COUNT(s.id)) > 0
        ORDER BY d.domain, d.level
    ''')
    
    gaps = cursor.fetchall()
    conn.close()
    
    if not gaps:
        message = ":white_check_mark: All drives are fully booked!"
    else:
        message = ":warning: *High Priority Gaps - Action Required*\n\n"
        for gap in gaps:
            confirmed = gap[4] if gap[4] else 0
            shortage = gap[3] - confirmed
            message += f"• *{gap[0]}* ({gap[1]} - {gap[2]}): {shortage} slots needed (Total: {gap[3]}, Confirmed: {confirmed})\n"
    
    return {"slack_message": message}

# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "ok", "message": "Hiring Drive Management API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
