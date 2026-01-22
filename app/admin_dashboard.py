"""
Admin Dashboard for viewing bookings
"""

import streamlit as st
from datetime import datetime
from db.database import get_all_bookings, filter_bookings


def render_admin_dashboard():
    """Render the admin dashboard page"""
    st.title("📊 Admin Dashboard")
    st.markdown("---")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        filter_name = st.text_input("Filter by Name", key="admin_filter_name")
    
    with col2:
        filter_email = st.text_input("Filter by Email", key="admin_filter_email")
    
    with col3:
        filter_date = st.date_input("Filter by Date", key="admin_filter_date", value=None)
    
    # Apply filters
    if filter_name or filter_email or filter_date:
        date_str = filter_date.strftime("%Y-%m-%d") if filter_date else None
        bookings = filter_bookings(
            name=filter_name if filter_name else None,
            email=filter_email if filter_email else None,
            date=date_str
        )
    else:
        bookings = get_all_bookings()
    
    # Display bookings
    if not bookings:
        st.info("No bookings found.")
    else:
        st.subheader(f"Total Bookings: {len(bookings)}")
        
        # Convert to DataFrame for better display
        import pandas as pd
        
        # Prepare data for display
        display_data = []
        for booking in bookings:
            display_data.append({
                "Booking ID": booking["booking_id"],
                "Name": booking["name"],
                "Email": booking["email"],
                "Phone": booking["phone"],
                "Doctor/Service": booking["booking_type"],
                "Date": booking["date"],
                "Time": booking["time"],
                "Status": booking["status"],
                "Created At": booking["created_at"]
            })
        
        df = pd.DataFrame(display_data)
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        # Statistics
        st.markdown("---")
        st.subheader("Statistics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Bookings", len(bookings))
        
        with col2:
            confirmed_count = sum(1 for b in bookings if b["status"] == "confirmed")
            st.metric("Confirmed", confirmed_count)
        
        with col3:
            # Count by doctor type
            doctor_types = {}
            for b in bookings:
                doc_type = b["booking_type"]
                doctor_types[doc_type] = doctor_types.get(doc_type, 0) + 1
            if doctor_types:
                most_common = max(doctor_types.items(), key=lambda x: x[1])
                st.metric("Most Common Service", most_common[0])
        
        with col4:
            # Today's bookings
            today = datetime.now().date().strftime("%Y-%m-%d")
            today_count = sum(1 for b in bookings if b["date"] == today)
            st.metric("Today's Bookings", today_count)
