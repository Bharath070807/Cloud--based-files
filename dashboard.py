"""
dashboard.py
Storage Dashboard + Activity Log + User Profile modules (Modules 6 & 7).
"""

import pandas as pd
import streamlit as st

import database
from config import MAX_FILE_SIZE_MB

# A simple simulated total quota per user, for the usage gauge (MB)
STORAGE_QUOTA_MB = 1024  # 1 GB


def render_dashboard(user):
    st.header("📊 Storage Dashboard")

    files = database.get_files_for_user(user["UserID"])
    total_used = database.get_total_storage_used(user["UserID"])

    m1, m2, m3 = st.columns(3)
    m1.metric("Total Files", len(files))
    m2.metric("Storage Used", f"{total_used:.2f} MB")
    m3.metric("Storage Quota", f"{STORAGE_QUOTA_MB} MB")

    st.progress(min(total_used / STORAGE_QUOTA_MB, 1.0), text=f"{total_used:.1f} MB / {STORAGE_QUOTA_MB} MB used")

    if files:
        df = pd.DataFrame([dict(f) for f in files])

        st.subheader("Storage by File Type")
        type_summary = df.groupby("FileType")["FileSize"].sum().reset_index()
        st.bar_chart(type_summary.set_index("FileType"))

        st.subheader("Storage by Folder")
        folder_summary = df.groupby("Folder")["FileSize"].sum().reset_index()
        st.bar_chart(folder_summary.set_index("Folder"))

        st.subheader("Recent Uploads")
        st.dataframe(
            df[["FileName", "FileType", "FileSize", "Folder", "UploadDate"]].head(10),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("Upload files to see storage analytics here.")

    st.subheader("📜 Activity Log")
    activity = database.get_activity_for_user(user["UserID"])
    if activity:
        adf = pd.DataFrame([dict(a) for a in activity])
        st.dataframe(
            adf[["Timestamp", "Action", "Details"]],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.caption("No activity recorded yet.")


def render_profile_page(user):
    st.header("👤 User Profile")

    st.write(f"**Name:** {user['Name']}")
    st.write(f"**Email:** {user['Email']}")
    st.write(f"**Member since:** {user['CreatedAt'][:10]}")

    total_used = database.get_total_storage_used(user["UserID"])
    st.write(f"**Total storage used:** {total_used:.2f} MB")
    st.caption(f"Max upload size per file: {MAX_FILE_SIZE_MB} MB")
