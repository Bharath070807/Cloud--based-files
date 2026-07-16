"""
download.py
File Download + Secure File Sharing modules (Modules 3 & 5).
Renders "My Files" (with search, download, delete, share) and the
public "Shared File" access page.
"""

import secrets

import streamlit as st

import database
import storage


def _generate_share_token() -> str:
    return secrets.token_urlsafe(12)


def render_my_files_page(user):
    st.header("📁 My Files")

    search_col, folder_col = st.columns([2, 1])
    with search_col:
        search_term = st.text_input("🔍 Search files", placeholder="Search by file name...")
    with folder_col:
        folders = ["All"] + database.get_distinct_folders(user["UserID"])
        folder_filter = st.selectbox("Folder", options=folders)

    folder_param = None if folder_filter == "All" else folder_filter
    files = database.get_files_for_user(
        user["UserID"], folder=folder_param, search_term=search_term or None
    )

    if not files:
        st.info("No files found. Upload something from the Upload page!")
        return

    for f in files:
        with st.container(border=True):
            c1, c2, c3, c4, c5 = st.columns([3, 1, 1, 1, 1])
            c1.markdown(f"**{f['FileName']}**  \n`{f['Folder']}` · {f['FileType']} · {f['FileSize']} MB")
            c2.caption(f["UploadDate"][:10])

            file_bytes = storage.read_file(f["StoragePath"])
            c3.download_button(
                "⬇️ Download",
                data=file_bytes,
                file_name=f["FileName"],
                key=f"dl_{f['FileID']}",
            )

            if c4.button("🔗 Share", key=f"share_{f['FileID']}"):
                token = _generate_share_token()
                database.set_share_link(f["FileID"], token)
                database.log_activity(user["UserID"], "SHARE", f"Generated share link for '{f['FileName']}'")
                st.session_state[f"share_link_{f['FileID']}"] = token

            if c5.button("🗑️ Delete", key=f"del_{f['FileID']}"):
                storage.delete_physical_file(f["StoragePath"])
                database.delete_file(f["FileID"])
                database.log_activity(user["UserID"], "DELETE", f"Deleted '{f['FileName']}'")
                st.success(f"Deleted '{f['FileName']}'.")
                st.rerun()

            share_key = f"share_link_{f['FileID']}"
            if st.session_state.get(share_key):
                token = st.session_state[share_key]
                st.code(f"?share={token}", language="text")
                st.caption("Append this to your app's URL to give anyone view/download access.")


def render_shared_file_page(share_token: str):
    """Public page (no login required) reached via ?share=<token> in the URL."""
    st.header("🔗 Shared File")

    file_record = database.get_file_by_share_link(share_token)
    if not file_record:
        st.error("This share link is invalid or has expired.")
        return

    st.write(f"**File name:** {file_record['FileName']}")
    st.write(f"**Type:** {file_record['FileType']}  |  **Size:** {file_record['FileSize']} MB")

    file_bytes = storage.read_file(file_record["StoragePath"])
    st.download_button(
        "⬇️ Download shared file",
        data=file_bytes,
        file_name=file_record["FileName"],
        type="primary",
    )
