import sys
import os
sys.path.append(os.getcwd())

try:
    # We can't import app fully because it runs streamlit commands at top level
    # But we can check if we can parse it
    with open("app.py", "r") as f:
        content = f.read()
    compile(content, "app.py", "exec")
    print("✅ app.py syntax is valid")
    
    # Check for imports in text
    required = ["import streamlit as st", "import pandas as pd", "import json"]
    for r in required:
        if r not in content:
            print(f"❌ Missing import: {r}")
        else:
            print(f"✅ Found import: {r}")

except Exception as e:
    print(f"❌ Syntax Error: {e}")
