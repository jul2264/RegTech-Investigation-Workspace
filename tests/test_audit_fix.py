import pandas as pd
import sqlite3
import os

# Mock the database return (9 columns)
mock_logs = [
    (1, "2024-01-01", "CASE-001", "user", "GENERATE", "hash123", "[R1]", "gpt-4", '{"details": "test"}')
]

columns = ["ID", "Timestamp", "CaseID", "User", "Action", "Hash", "Rules", "Model", "Details"]

try:
    df = pd.DataFrame(mock_logs, columns=columns)
    print("✅ DataFrame created successfully.")
    print(df.columns)
except Exception as e:
    print(f"❌ DataFrame creation failed: {e}")
