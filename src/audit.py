import sqlite3
import json
import hashlib
from datetime import datetime
from typing import List, Optional

DB_PATH = "sar_audit_v2.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # Narrative Versions Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS narrative_versions (
            version_id INTEGER PRIMARY KEY AUTOINCREMENT,
            case_id TEXT,
            version_number INTEGER,
            narrative_text TEXT,
            edited_by TEXT,
            timestamp TEXT,
            diff_summary TEXT
        )
    ''')
    # Detailed Audit Log Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            case_id TEXT,
            user_id TEXT,
            action TEXT,
            input_hash TEXT,
            rule_ids_triggered TEXT,
            model_info TEXT,
            details TEXT
        )
    ''')
    conn.commit()
    conn.close()

def compute_hash(data: dict) -> str:
    """Computes SHA256 hash of a dictionary."""
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()

def log_event(
    case_id: str,
    user_id: str,
    action: str,
    details: dict,
    rule_ids: List[str] = None,
    model_info: str = None
):
    input_hash = compute_hash(details)
    rule_ids_str = json.dumps(rule_ids) if rule_ids else "[]"
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO audit_log 
        (timestamp, case_id, user_id, action, input_hash, rule_ids_triggered, model_info, details)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        datetime.now().isoformat(),
        case_id,
        user_id,
        action,
        input_hash,
        rule_ids_str,
        model_info,
        json.dumps(details)
    ))
    conn.commit()
    conn.close()

def save_narrative_version(
    case_id: str,
    narrative_text: str,
    edited_by: str,
    diff_summary: str = "Initial Draft"
):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Get next version number
    c.execute('SELECT MAX(version_number) FROM narrative_versions WHERE case_id = ?', (case_id,))
    result = c.fetchone()
    next_version = (result[0] or 0) + 1
    
    c.execute('''
        INSERT INTO narrative_versions 
        (case_id, version_number, narrative_text, edited_by, timestamp, diff_summary)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (case_id, next_version, narrative_text, edited_by, datetime.now().isoformat(), diff_summary))
    conn.commit()
    conn.close()
    return next_version

def get_narrative_versions(case_id: str):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM narrative_versions WHERE case_id = ? ORDER BY version_number DESC', (case_id,))
    rows = c.fetchall()
    conn.close()
    return rows

def get_audit_trail(case_id: str = None, limit: int = 50):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    if case_id:
        c.execute('SELECT * FROM audit_log WHERE case_id = ? ORDER BY timestamp DESC', (case_id,))
    else:
        c.execute('SELECT * FROM audit_log ORDER BY timestamp DESC LIMIT ?', (limit,))
    rows = c.fetchall()
    conn.close()
    return rows

if __name__ == "__main__":
    init_db()
