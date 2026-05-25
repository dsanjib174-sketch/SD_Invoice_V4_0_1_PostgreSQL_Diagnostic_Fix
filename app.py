import os
import urllib.parse
import traceback
import pg8000
from flask import Flask, jsonify

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "sdinvoice123")

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()

def mask_url(url):
    if not url:
        return "DATABASE_URL is missing"
    try:
        p = urllib.parse.urlparse(url)
        return f"{p.scheme}://{p.username}:****@{p.hostname}:{p.port}{p.path}"
    except Exception:
        return "Invalid DATABASE_URL format"

def get_conn():
    if not DATABASE_URL:
        raise Exception("DATABASE_URL environment variable is missing or blank.")

    url = urllib.parse.urlparse(DATABASE_URL)

    if not url.username:
        raise Exception("DATABASE_URL user is missing. Copy the full External Database URL from Render PostgreSQL.")
    if not url.password:
        raise Exception("DATABASE_URL password is missing.")
    if not url.hostname:
        raise Exception("DATABASE_URL host is missing.")
    if not url.path or url.path == "/":
        raise Exception("DATABASE_URL database name is missing.")

    return pg8000.connect(
        user=urllib.parse.unquote(url.username),
        password=urllib.parse.unquote(url.password),
        host=url.hostname,
        port=url.port or 5432,
        database=url.path.lstrip("/"),
        ssl_context=True
    )

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS health_check (
            id SERIAL PRIMARY KEY,
            app_name TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("INSERT INTO health_check(app_name) VALUES(%s)", ("SD Invoice V4",))
    conn.commit()
    cur.close()
    conn.close()

@app.route("/", methods=["GET", "HEAD"])
def home():
    try:
        init_db()
        return """
        <h1>SD Invoice V4.0.1 PostgreSQL Connected Successfully</h1>
        <p>Database connection is working.</p>
        <p>Open <a href="/health">/health</a> for status.</p>
        """
    except Exception as e:
        return f"""
        <h1>SD Invoice V4 PostgreSQL Connection Error</h1>
        <h3>Error:</h3>
        <pre>{str(e)}</pre>
        <h3>DATABASE_URL Check:</h3>
        <pre>{mask_url(DATABASE_URL)}</pre>
        <h3>Fix:</h3>
        <ol>
            <li>Open Render PostgreSQL Database service</li>
            <li>Copy External Database URL</li>
            <li>Open Web Service - Environment</li>
            <li>Add DATABASE_URL = copied full URL</li>
            <li>Add SECRET_KEY = sdinvoice123</li>
            <li>Manual Deploy - Clear build cache & deploy</li>
        </ol>
        <h3>Traceback:</h3>
        <pre>{traceback.format_exc()}</pre>
        """, 500

@app.route("/health")
def health():
    try:
        init_db()
        return jsonify({
            "status": "ok",
            "database": "postgresql",
            "driver": "pg8000",
            "database_url": mask_url(DATABASE_URL)
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e),
            "database_url": mask_url(DATABASE_URL)
        }), 500

if __name__ == "__main__":
    app.run(debug=True)
