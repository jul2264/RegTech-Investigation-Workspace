# AI-Powered SAR Narrative Generator

An AI-powered tool to draft regulator-ready Suspicious Activity Report (SAR) narratives, featuring a "Glass Box" audit trail and human-in-the-loop review.

## Features
- **Synthetic Data Generation**: Create realistic KYC profiles and transaction logs.
- **Automated Analysis**: Detect potential structuring and rapid movement of funds.
- **Narrative Generation**: Drafts 5-part SAR narratives using LLMs (or mock mode).
- **Audit Trail**: Logs every step of the logic ("Why did the AI say that?").
- **Privacy First**: PII masking (simulated) and local processing ready.

## Setup

1.  **Install Dependencies**:
    ```bash
    cd sar_project
    pip install -r requirements.txt
    ```

2.  **Generate Data**:
    ```bash
    python src/data_generator.py
    ```

3.  **Run the Application**:
    ```bash
    streamlit run app.py
    ```

## Usage
- Open the Streamlit URL (usually http://localhost:8501).
- Enter an OpenAI API Key in the sidebar (optional; leaves blank for mock mode).
- Click "Analyze & Generate Narrative".
- Review the draft, check the alerts, and view the "Audit Trail" tab for transparency.
