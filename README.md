# ☁️ Cloud-Based File Sharing Platform

A secure, cloud-based file sharing web application built with **Streamlit** and
**Python**, developed as a 20-day intermediate cloud computing internship
project (Bleep Education LLP).

## Features
- User Registration & Login (PBKDF2 password hashing)
- Upload files to cloud storage (local disk or AWS S3)
- Organize files into folders
- Download files
- Secure file sharing via generated links
- Search files by name
- Delete files
- Storage usage dashboard with charts
- Activity log
- User profile page

## Folder Structure
```
Cloud-Based-File-Sharing/
├── app.py
├── auth.py
├── upload.py
├── download.py
├── dashboard.py
├── storage.py
├── database.py
├── config.py
├── requirements.txt
├── uploads/
├── assets/
└── README.md
```

## 1. Requirements
- Python 3.11+
- pip
- (Optional) AWS account with an S3 bucket, if you want real cloud storage
  instead of the default local-disk simulation

## 2. Installation

```bash
# 1. Clone / unzip the project
cd Cloud-Based-File-Sharing

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

## 3. Running the App

```bash
streamlit run app.py
```

Then open the URL shown in the terminal (usually `http://localhost:8501`).

## 4. Using AWS S3 instead of local storage (optional)

By default the app stores files under `uploads/<user_id>/<folder>/` on disk —
no AWS account needed. To use real AWS S3 storage instead:

1. Create an S3 bucket in the AWS Console (keep "Block all public access" on).
2. Create a dedicated IAM user with a policy limited to `s3:PutObject`,
   `s3:GetObject`, `s3:DeleteObject`, and `s3:ListBucket` on that bucket only
   — do not use your AWS root account or an admin key here.
3. Copy `.env.example` to `.env` and fill in your real values:

```
STORAGE_BACKEND=s3
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
AWS_REGION=ap-south-2
S3_BUCKET_NAME=your-bucket-name
```

4. Run the app as usual — `app.py` loads `.env` automatically:

```bash
streamlit run app.py
```

`AWS_REGION` must be the short region code (e.g. `ap-south-2` for Asia
Pacific – Hyderabad), not the full console display name. `.env` is listed in
`.gitignore` and should never be committed — it contains real credentials.

## 5. Database
SQLite is used by default (`filesharing.db`, created automatically on first
run) with three tables: `users`, `files`, and `activity_log` — matching the
database design in the project report.

## 6. Testing a Share Link
1. Log in and upload a file.
2. On the **My Files** page, click **🔗 Share** next to a file.
3. Copy the shown token and open the app URL with `?share=<token>` appended,
   e.g. `http://localhost:8501/?share=abc123`.
4. The file becomes downloadable without logging in.

## 7. Tech Stack
| Layer          | Technology              |
|----------------|--------------------------|
| Frontend       | Streamlit                |
| Backend        | Python                   |
| Database       | SQLite                   |
| Cloud Storage  | AWS S3 (boto3) / Local   |

## 8. Future Enhancements
- File version control
- Team collaboration
- File encryption at rest
- Two-factor authentication
- Mobile application
- AI-based file categorization
- OCR-based search
- Multi-cloud storage support

## License
Educational project — Bleep Education LLP.
