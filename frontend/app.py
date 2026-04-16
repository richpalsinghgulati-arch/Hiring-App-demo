import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from database.models import init_db

# Initialize database
init_db()

# API Base URL
API_URL = "http://localhost:8000/api"

# Page config
st.set_page_config(
    page_title="Hiring Drive Management",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 8px;
        margin: 10px 0;
        border-left: 4px solid #1f77b4;
    }
    .status-booked {
        color: green;
        font-weight: bold;
    }
    .status-available {
        color: blue;
        font-weight: bold;
    }
    .status-gap {
        color: red;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if "current_page" not in st.session_state:
    st.session_state.current_page = "Panelist Dashboard"

# Sidebar navigation
st.sidebar.title("🎯 Hiring Drive Manager")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigate to:",
    ["Panelist Dashboard", "Recruiter Workspace", "Manager Analytics"],
    key="page_selector"
)

st.session_state.current_page = page

# ============ PANELIST DASHBOARD ============
if page == "Panelist Dashboard":
    st.title("📋 Panelist Dashboard")
    st.markdown("View upcoming drives and submit your availability slots")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.subheader("Upcoming Drives")
    with col2:
        if st.button("🔄 Refresh"):
            st.rerun()
    
    try:
        # Fetch active drives
        response = requests.get(f"{API_URL}/drives")
        drives = response.json()
        
        if not drives:
            st.info("No active drives at the moment.")
        else:
            # Display drives as cards
            for drive in drives:
                with st.container():
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("Drive", drive['name'])
                    with col2:
                        st.metric("Domain", drive['domain'])
                    with col3:
                        st.metric("Level", drive['level'])
                    with col4:
                        st.metric("Slots Needed", drive['total_required'])
                    
                    # Availability submission form
                    st.markdown("**Submit your availability:**")
                    col1, col2, col3 = st.columns([2, 2, 1])
                    
                    with col1:
                        panelist_name = st.text_input(
                            "Your Name",
                            key=f"panelist_name_{drive['id']}"
                        )
                    with col2:
                        panelist_email = st.text_input(
                            "Email",
                            key=f"panelist_email_{drive['id']}"
                        )
                    with col3:
                        panelist_role = st.selectbox(
                            "Your Role",
                            ["Manager", "SM"],
                            key=f"panelist_role_{drive['id']}"
                        )
                    
                    slot_time = st.text_input(
                        "Available Slot (YYYY-MM-DD HH:MM:SS)",
                        placeholder="2026-04-20 10:00:00",
                        key=f"slot_time_{drive['id']}"
                    )
                    
                    if st.button("Submit Availability", key=f"submit_{drive['id']}"):
                        try:
                            # Create panelist if not exists
                            panelist_response = requests.post(
                                f"{API_URL}/panelists",
                                json={
                                    "name": panelist_name,
                                    "email": panelist_email,
                                    "role": panelist_role,
                                    "domain": drive['domain']
                                }
                            )
                            
                            if panelist_response.status_code in [200, 201]:
                                panelist_data = panelist_response.json()
                                panelist_id = panelist_data.get('id')
                                
                                if not panelist_id:
                                    # Get panelist ID by querying
                                    panelists = requests.get(f"{API_URL}/panelists").json()
                                    for p in panelists:
                                        if p['email'] == panelist_email:
                                            panelist_id = p['id']
                                            break
                                
                                # Create slot
                                slot_response = requests.post(
                                    f"{API_URL}/slots",
                                    json={
                                        "drive_id": drive['id'],
                                        "panelist_id": panelist_id,
                                        "slot_time": slot_time
                                    }
                                )
                                
                                if slot_response.status_code in [200, 201]:
                                    st.success("✅ Availability submitted successfully!")
                                else:
                                    st.error(f"Failed to submit slot: {slot_response.text}")
                            else:
                                st.error(f"Failed to create panelist: {panelist_response.text}")
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
                    
                    st.divider()
    
    except Exception as e:
        st.error(f"Error fetching drives: {str(e)}")

# ============ RECRUITER WORKSPACE ============
elif page == "Recruiter Workspace":
    st.title("👔 Recruiter Workspace")
    st.markdown("Manage candidate bookings and slot assignments")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.subheader("Available Slots")
    with col2:
        if st.button("🔄 Refresh", key="recruiter_refresh"):
            st.rerun()
    
    try:
        # Fetch available slots
        response = requests.get(f"{API_URL}/slots", params={"status": "Available"})
        slots = response.json()
        
        if not slots:
            st.info("No available slots at the moment.")
        else:
            # Create a dataframe for display
            slots_data = []
            for slot in slots:
                response_drive = requests.get(f"{API_URL}/drives/{slot['drive_id']}")
                drive = response_drive.json()
                
                # Get panelist name
                response_panelists = requests.get(f"{API_URL}/panelists")
                panelists = response_panelists.json()
                panelist_name = next((p['name'] for p in panelists if p['id'] == slot['panelist_id']), "Unknown")
                
                slots_data.append({
                    "Slot ID": slot['id'],
                    "Drive": drive['name'],
                    "Domain": drive['domain'],
                    "Panelist": panelist_name,
                    "Slot Time": slot['slot_time'],
                    "Status": slot['status'],
                    "Candidate": slot['candidate_name'] or "—"
                })
            
            df = pd.DataFrame(slots_data)
            st.dataframe(df, use_container_width=True)
            
            st.markdown("---")
            st.subheader("Book a Slot")
            
            col1, col2 = st.columns([2, 2])
            with col1:
                slot_id = st.number_input("Select Slot ID", min_value=1, step=1)
            with col2:
                candidate_name = st.text_input("Candidate Name")
            
            comment = st.text_area("Comment (Optional)", height=80)
            
            if st.button("📌 Book Slot"):
                try:
                    response = requests.patch(
                        f"{API_URL}/slots/{int(slot_id)}",
                        json={
                            "candidate_name": candidate_name,
                            "comment": comment
                        }
                    )
                    
                    if response.status_code == 200:
                        st.success("✅ Slot booked successfully!")
                        st.rerun()
                    else:
                        st.error(f"Failed to book slot: {response.text}")
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    except Exception as e:
        st.error(f"Error loading slots: {str(e)}")

# ============ MANAGER ANALYTICS ============
elif page == "Manager Analytics":
    st.title("📊 Manager Analytics")
    st.markdown("View gap reports and panelist tracking")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        selected_domain = st.selectbox(
            "Filter by Domain",
            ["All", "Health", "CPQ", "Finance", "Insurance", "Comms", "Common Pool"]
        )
    with col2:
        selected_level = st.selectbox(
            "Filter by Level",
            ["All", "TC", "STC", "Manager", "SM"]
        )
    with col3:
        if st.button("🔄 Refresh Analytics"):
            st.rerun()
    
    domain_param = None if selected_domain == "All" else selected_domain
    level_param = None if selected_level == "All" else selected_level
    
    try:
        # Gap Report
        st.subheader("📈 Gap Report: Required vs Confirmed")
        
        gap_response = requests.get(
            f"{API_URL}/analytics/gap-report",
            params={"domain": domain_param, "level": level_param}
        )
        gaps = gap_response.json()
        
        if gaps:
            gap_data = []
            total_required = 0
            total_confirmed = 0
            
            for gap in gaps:
                gap_data.append({
                    "Drive": gap['drive_name'],
                    "Domain": gap['domain'],
                    "Level": gap['level'],
                    "Required": gap['total_required'],
                    "Confirmed": gap['confirmed_slots'],
                    "Gap": gap['gap'],
                    "Priority": "🔴 HIGH" if gap['is_high_priority'] else "✅ OK"
                })
                total_required += gap['total_required']
                total_confirmed += gap['confirmed_slots']
            
            df_gaps = pd.DataFrame(gap_data)
            st.dataframe(df_gaps, use_container_width=True)
            
            # Summary metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Required", total_required)
            with col2:
                st.metric("Total Confirmed", total_confirmed)
            with col3:
                st.metric("Total Gap", total_required - total_confirmed)
        else:
            st.info("No gap data available.")
        
        st.markdown("---")
        
        # Panelist Tracker
        st.subheader("👥 Panelist Tracker")
        
        tracker_response = requests.get(f"{API_URL}/analytics/panelist-tracker", params={"domain": domain_param})
        tracker_data = tracker_response.json()
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**✅ Panelists Who Provided Slots**")
            provided = tracker_data.get('panelists_with_slots', [])
            if provided:
                provided_data = [
                    {
                        "Name": p['name'],
                        "Role": p['role'],
                        "Domain": p['domain'],
                        "Slots": p['slot_count']
                    }
                    for p in provided
                ]
                df_provided = pd.DataFrame(provided_data)
                st.dataframe(df_provided, use_container_width=True)
            else:
                st.info("No panelists with slots yet.")
        
        with col2:
            st.markdown("**❌ Panelists Who Haven't Responded**")
            not_provided = tracker_data.get('panelists_without_slots', [])
            if not_provided:
                not_provided_data = [
                    {
                        "Name": p['name'],
                        "Role": p['role'],
                        "Domain": p['domain']
                    }
                    for p in not_provided
                ]
                df_not_provided = pd.DataFrame(not_provided_data)
                st.dataframe(df_not_provided, use_container_width=True)
            else:
                st.info("All panelists have responded!")
        
        st.markdown("---")
        
        # Slack Message Generator
        st.subheader("💬 Slack Message Generator")
        
        slack_response = requests.get(f"{API_URL}/slack/high-priority-gaps")
        slack_message = slack_response.json().get('slack_message', '')
        
        st.markdown("**High Priority Gaps Alert:**")
        st.code(slack_message, language="text")
        
        if st.button("📋 Copy to Clipboard"):
            st.success("Message would be copied (use code block to select)")
    
    except Exception as e:
        st.error(f"Error loading analytics: {str(e)}")

# Footer
st.sidebar.markdown("---")
st.sidebar.info(
    "💡 *Hiring Drive Management System*\n\n"
    "Built with FastAPI + Streamlit + SQLite\n\n"
    "© 2026"
)
