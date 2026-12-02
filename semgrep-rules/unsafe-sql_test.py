import hashlib
import requests


def vulnerable(db, value, url):
    # ruleid: mediturno.sqlite-fstring-query
    db.execute(f"SELECT * FROM patients WHERE name = '{value}'")
    # ruleid: mediturno.md5-password
    digest = hashlib.md5(value.encode()).hexdigest()
    # ruleid: mediturno.untrusted-requests-get
    requests.get(url)
    return digest


def safe(db, value, url):
    # ok: mediturno.sqlite-fstring-query
    db.execute("SELECT * FROM patients WHERE name = ?", (value,))
    # ok: mediturno.md5-password
    digest = hashlib.sha256(value.encode()).hexdigest()
    # ok: mediturno.untrusted-requests-get
    requests.get("https://example.org/preview")
    return digest
