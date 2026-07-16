"""
upload.py
Cloud File Upload + Folder Management modules (Modules 2 & 4).
Renders the Streamlit "Upload" page.
"""

import streamlit as st

import database
import storage
from config import MAX_FILE_SIZE_MB


def render_upload_page(user):
    st.header("📤 Upload Files")

    existing_folders = database.get_distinct_folders(user["UserID"])

    col1, col2 = st.columns([2, 1])
    with col1:
        folder_choice = st.selectbox(
            "Choose a folder", options=existing_folders, index=0
        )
    with col2:
        new_folder = st.text_input("Or create a new folder", placeholder="e.g. Photos")

    target_folder = new_folder.strip() if new_folder.strip() else folder_choice

    if new_folder.strip():
        storage.create_folder(user["UserID"], new_folder.strip())
        st.info(f"Folder '{new_folder.strip()}' will be used for this upload.")

    uploaded_files = st.file_uploader(
        "Select one or more files to upload",
        accept_multiple_files=True,
        help=f"Maximum file size: {MAX_FILE_SIZE_MB} MB per file",
    )

    if uploaded_files:
        if st.button("Upload to Cloud", type="primary"):
            success_count = 0
            for uploaded_file in uploaded_files:
                size_mb = storage.get_file_size_mb(uploaded_file)

                if size_mb > MAX_FILE_SIZE_MB:
                    st.error(f"❌ {uploaded_file.name} exceeds the {MAX_FILE_SIZE_MB} MB limit.")
                    continue

                storage_path = storage.save_file(
                    user["UserID"], uploaded_file, target_folder
                )
                filetype = uploaded_file.name.split(".")[-1].upper() if "." in uploaded_file.name else "FILE"

                database.add_file(
                    user_id=user["UserID"],
                    filename=uploaded_file.name,
                    filetype=filetype,
                    filesize=size_mb,
                    folder=target_folder,
                    storage_path=storage_path,
                )
                database.log_activity(
                    user["UserID"], "UPLOAD", f"Uploaded '{uploaded_file.name}' to '{target_folder}'"
                )
                success_count += 1

            if success_count:
                st.success(f"✅ Successfully uploaded {success_count} file(s) to '{target_folder}'.")
                st.balloons()
