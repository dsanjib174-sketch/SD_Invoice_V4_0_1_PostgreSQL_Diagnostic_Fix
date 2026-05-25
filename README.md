# SD Invoice V4.0.1 PostgreSQL Diagnostic Fix

This version shows the exact PostgreSQL connection issue instead of only Internal Server Error.

Required Environment Variables:
SECRET_KEY=sdinvoice123
DATABASE_URL=External Database URL from Render PostgreSQL

Build Command:
pip install -r requirements.txt

Start Command:
gunicorn app:app

After deploy, open:
/health
