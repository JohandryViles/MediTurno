import hashlib
import logging
import requests


def vulnerable(db, value, user_url):
    # ruleid: mediturno.sqlite-fstring-query
    db.execute(f"SELECT * FROM patients WHERE name = '{value}'")
    # ruleid: mediturno.md5-password
    digest = hashlib.md5(value.encode()).hexdigest()
    # ruleid: mediturno.untrusted-requests-get
    requests.get(user_url)
    # ruleid: mediturno.reflected-html-concatenation
    return "<p>" + value


def leaks(secret):
    # ruleid: mediturno.credential-in-logs
    logging.warning("password=%s", secret)


def safe(db, value, url):
    # ok: mediturno.sqlite-fstring-query
    db.execute("SELECT * FROM patients WHERE name = ?", (value,))
    # ok: mediturno.md5-password
    digest = hashlib.sha256(value.encode()).hexdigest()
    # ok: mediturno.untrusted-requests-get
    requests.get("https://example.org/preview")
    # ok: mediturno.reflected-html-concatenation
    safe_html = render_template("result.html", value=value)
    # ok: mediturno.credential-in-logs
    logging.warning("Authentication attempt rejected")
    return digest, safe_html
