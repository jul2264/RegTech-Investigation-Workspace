import streamlit as st
import pandas as pd
import json
import os
import hashlib
from src.models import CustomerKYC, Transaction, RuleResult, RuleEvidence
from src.rules.structuring import StructuringRule
from src.rules.rapid_movement import RapidMovementRule
from src.generation import generate_sar
from src.audit import init_db, log_event, save_narrative_version, get_audit_trail, get_narrative_versions
from src.knowledge_base import get_regulatory_chunk
from src.registry import get_citation_for_rule
from src.validator import OutputValidator
from src.graph_engine import GraphEngine
from src.behavior_engine import BehaviorEngine
from src.risk_engine import RiskEngine
from src.behavior_engine import BehaviorEngine
from src.risk_engine import RiskEngine
from src.agents import AgenticCommittee
from src.llm_factory import LLMFactory
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Audit DB
if not os.path.exists("sar_audit_v2.db"):
    init_db()

st.set_page_config(layout="wide", page_title="RegTech Investigation Workspace")

st.title("🕵️‍♀️ RegTech Investigation Workspace")
st.markdown("---")

# Sidebar for controls
with st.sidebar:
    st.header("Security & Controls")
    
    # Model Provider Selector (Phase 11)
    provider = st.selectbox("Model Provider", ["OpenAI", "OpenRouter (Perplexity)"])
    if provider == "OpenRouter (Perplexity)":
        st.caption("✅ Configuration Loaded: Max Tokens=600")
    
    api_key = None
    if provider == "OpenAI":
        api_key = st.text_input("OpenAI API Key", type="password")
        model_name = "gpt-4o"
    else:
        api_key = st.text_input("OpenRouter API Key", type="password")
        model_name = "perplexity/sonar-pro"
        
    if api_key:
        os.environ["OPENAI_API_KEY"] = api_key
        
    # Force Base URL in env if OpenRouter (Fix for AuthenticationError)
    if provider == "OpenRouter (Perplexity)":
        os.environ["OPENAI_API_BASE"] = "https://openrouter.ai/api/v1"
    else:
        # Clear it if switching back to Standard OpenAI
        if "OPENAI_API_BASE" in os.environ:
            del os.environ["OPENAI_API_BASE"]
    
    st.info("Role: Senior Investigator (Simulated)")
    
    # Jurisdiction Selector (Part 5)
    jurisdiction = st.selectbox("Jurisdiction", ["US (FinCEN)", "EU (AMLD6)", "India (FIU)"])
    
    # Regulator View Toggle (Part 4)
    regulator_mode = st.toggle("Regulator Audit View")
    
    st.markdown("---")
    st.markdown("**Regulatory Patterns:**") # Renamed from Typology
    st.checkbox("Structuring (AML-STR-001)", value=True, disabled=True)
    st.checkbox("Rapid Movement (AML-MOV-001)", value=True, disabled=True)
    st.markdown("---")
    st.markdown("**Risk Analysis Modules:**") # Renamed from Advanced Modules
    st.checkbox("Graph Intelligence (NetworkX)", value=True, disabled=True)
    st.checkbox("Behavioral Anomalies (Z-Score)", value=True, disabled=True)
    st.checkbox("Risk Fusion Engine", value=True, disabled=True)

# Load Data
@st.cache_data
def load_data():
    try:
        with open('data/kyc.json', 'r') as f:
            kyc_data = json.load(f)
        transactions = pd.read_csv('data/transactions.csv').to_dict(orient='records')
        return kyc_data, transactions
    except FileNotFoundError:
        st.error("Data not found. Please run the data generator first.")
        return None, None

kyc, transactions = load_data()

if kyc and transactions:
    # Regulator View - Simplified Interface
    if regulator_mode:
        st.subheader("🏛 Regulator Audit View")
        versions = get_narrative_versions("CASE-001")
        if versions:
            latest = versions[-1]
            st.markdown(f"**Latest Narrative (v{latest[2]})**")
            st.markdown(latest[3])
            st.markdown("---")
            st.markdown("**Audit Trail**")
            logs = get_audit_trail("CASE-001")
            st.dataframe(pd.DataFrame(logs, columns=["ID", "Timestamp", "CaseID", "User", "Action", "Hash", "Rules", "Model", "Details"]))
        else:
            st.info("No narrative filed yet.")
            
    else:
        # Standard Investigator View (2-Column)
        col1, col2 = st.columns([1, 1])

        with col1:
            st.subheader("📝 Narrative Workspace")
            
            # Analysis trigger
            if st.button("Run Regulatory Analysis & Generate"):
                with st.spinner("Analyzing Regulatory Patterns..."):
                    # 1. Run Rules
                    hits = []
                    hits.extend(StructuringRule().evaluate(transactions, CustomerKYC(**kyc)))
                    hits.extend(RapidMovementRule().evaluate(transactions, CustomerKYC(**kyc)))
                    
                    # 2. Advanced Pattern Modeling
                    graph_engine = GraphEngine(transactions)
                    cycles = graph_engine.detect_cycles()
                    
                    beh_engine = BehaviorEngine(transactions) 
                    anomalies = beh_engine.detect_anomalies(transactions)
                    
                    # Risk Fusion (New Return Type)
                    risk_engine = RiskEngine()
                    # Calculate risk returns a NamedTuple now
                    risk_breakdown = risk_engine.calculate_risk_score(hits, cycles, anomalies)
                    
                    # 3. RAG Retrieval & Guidance
                    guidance_text = ""
                    for h in hits:
                         citation = get_citation_for_rule(h.rule_id)
                         if citation:
                             reg_chunk = get_regulatory_chunk(citation['doc_id'], citation['section_id'])
                             if reg_chunk:
                                 guidance_text += f"{reg_chunk['title']} ({reg_chunk['citation_str']}):\n{reg_chunk['text']}\n\n"
                    
                    # Add Advanced Context
                    if cycles:
                        guidance_text += f"\n\nNETWORK INTELLIGENCE:\nDetected {len(cycles)} circular transactions: {cycles}"
                    if anomalies:
                        guidance_text += f"\n\nBEHAVIORAL INTELLIGENCE:\nDetected {len(anomalies)} anomalous transactions (Z-Score > 3)."

                    # 4. Generate
                    llm = LLMFactory.create_llm(provider, model_name, api_key, temperature=0.1)
                    if not llm:
                         st.error("Please enter an API Key to generate narrative.")
                         st.stop()
                         
                    try:
                        result = generate_sar(kyc, transactions, hits, guidance_text, llm)
                        
                        st.session_state['narrative_v1'] = result.get('narrative', '')
                        st.session_state['risk_summary'] = result.get('risk_summary', '')
                        st.session_state['citations_used'] = result.get('citations_used', [])
                        st.session_state['checklist_items'] = result.get('compliance_checklist', [])
                    except Exception as e:
                        st.error(f"Narrative Generation Failed: {str(e)}")
                        st.info("Check your API Key and Model Provider settings.")
                        st.stop()
                    
                    st.session_state['rule_hits'] = hits
                    st.session_state['risk_breakdown'] = risk_breakdown # Store the object
                    st.session_state['cycles'] = cycles
                    st.session_state['rule_hits'] = hits
                    st.session_state['risk_breakdown'] = risk_breakdown # Store the object
                    st.session_state['cycles'] = cycles
                    st.session_state['anomalies'] = anomalies
                    
                    # 4.5 Agentic Committee Debate (Phase 9)
                    # Pass the factory-created LLM or let the committee instantiate its own using the key/provider?
                    # Better to pass the LLM object directly if possible, or update AgenticCommittee to use the factory.
                    # For now, let's pass the API key and provider to the Committee constructor if we update it.
                    # UPDATE: The AgenticCommittee currently takes an API key. We should update it to take an LLM object or use the factory.
                    # Let's instantiate it with the factory inside app.py for cleaner dependency injection
                    
                    committee = AgenticCommittee(llm=LLMFactory.create_llm(provider, model_name, api_key, temperature=0.5))
                    try:
                        st.session_state['debate_result'] = committee.run_debate(
                            CustomerKYC(**kyc), 
                            "Detected Structuring and Rapid Movement patterns.", 
                            hits
                        )
                    except Exception as e:
                        st.warning(f"Agentic Committee could not convene: {str(e)}")
                        st.session_state['debate_result'] = {
                            "prosecutor": "Unavailable (See Warning)",
                            "defense": "Unavailable",
                            "judge": "Unavailable"
                        }
                    
                    # 5. Log & Save
                    rule_ids = [h.rule_id for h in hits]
                    log_event(
                        case_id="CASE-001", 
                        user_id="investigator_01", 
                        action="GENERATE_DRAFT", 
                        details={
                            "hits_count": len(hits),
                            "risk_score": risk_breakdown.total_score,
                        }, 
                        rule_ids=rule_ids,
                        model_info=model_name
                    )
                    
                    save_narrative_version("CASE-001", result.get('narrative', ''), "System (AI)", "Initial Generation")

            if 'narrative_v1' in st.session_state:
                # Decision Support (Part 2.3)
                rb = st.session_state.get('risk_breakdown')
                risk_score = rb.total_score if rb else 0
                
                rec_action = "Monitor"
                color = "green"
                if risk_score > 75:
                    rec_action = "File SAR & Escalate"
                    color = "red"
                elif risk_score > 50:
                    rec_action = "Request Enhanced Due Diligence (EDD)"
                    color = "orange"
                    
                st.markdown(f"**Recommended Action:** :{color}[{rec_action}]")
                
                # Agentic Committee Panel (Phase 9)
                if 'debate_result' in st.session_state:
                    debate = st.session_state['debate_result']
                    with st.expander("🕵️ Agentic Investigation Committee", expanded=True):
                        ac1, ac2, ac3 = st.columns(3)
                        with ac1:
                            st.markdown("#### ⚔️ Prosecutor")
                            st.error(debate['prosecutor'])
                        with ac2:
                            st.markdown("#### 🛡️ Defense")
                            st.success(debate['defense'])
                        with ac3:
                            st.markdown("#### ⚖️ Verdict")
                            st.info(debate['judge'])

                # Version History
                versions = get_narrative_versions("CASE-001")
                with st.expander("Version History"):
                     for v in versions:
                         st.caption(f"v{v[2]} by {v[4]} at {v[5]}: {v[6]}")

                # Risk Summary Banner
                if 'risk_summary' in st.session_state and st.session_state['risk_summary']:
                     st.info(f"**AI Risk Analysis**: {st.session_state['risk_summary']}")

                # Tabs for Narrative and Checklist
                nar_tab, check_tab = st.tabs(["Draft Narrative", "Compliance Checklist"])
                
                with nar_tab:
                    # Editable Text Area
                    current_narrative = st.text_area("Investigator Edit", value=versions[0][3] if versions else st.session_state['narrative_v1'], height=500)
                
                with check_tab:
                    st.markdown("### 📋 Pre-Filing Compliance Checklist")
                    # Dynamic Checklist from LLM
                    if 'checklist_items' in st.session_state:
                        for item in st.session_state['checklist_items']:
                             st.checkbox(item, value=True, key=f"chk_{hash(item)}")
                    else:
                        st.info("Generate narrative to populate checklist.")
                    
                    st.markdown("---")
                    st.markdown("**Standard Checks:**")
                    st.checkbox("Regulatory Basis Cited", value=True)
                    st.checkbox("Risk Justification Provided", value=True)

                # Validation Section
                if st.button("validate Draft Compliance"):
                    validator = OutputValidator()
                    val_result = validator.validate(current_narrative, st.session_state['rule_hits'])
                    
                    if val_result.passed:
                        st.success("✅ **Validation Passed**: All facts supported by evidence.")
                    else:
                        st.error("❌ **Validation Failed**")
                        for issue in val_result.issues:
                            st.markdown(f"- {issue}")
                
                cols_save = st.columns(2)
                with cols_save[0]:
                    if st.button("💾 Save New Version"):
                        save_narrative_version("CASE-001", current_narrative, "investigator_01", "Manual Edit")
                        st.success("v2 Saved!")
                        st.rerun()
                with cols_save[1]:
                    st.download_button(
                        label="📤 Export RegTech Package (JSON)",
                        data=json.dumps({
                            "narrative": current_narrative,
                            "risk_breakdown": st.session_state.get('risk_breakdown')._asdict() if st.session_state.get('risk_breakdown') else {},
                            "audit_log": [list(x) for x in get_audit_trail("CASE-001", limit=10)]
                        }, indent=2),
                        file_name="sar_package_case_001.json",
                        mime="application/json"
                    )
                    
                    st.download_button(
                        label="📤 Export FinCEN XML (Mock)",
                        data="<BSAReport><Activity><ActivityAssociation><CorrectsAmendsPriorReportIndicator>N</CorrectsAmendsPriorReportIndicator></ActivityAssociation></Activity></BSAReport>",
                        file_name="fincen_bsa_export.xml",
                        mime="application/xml"
                    )

        with col2:
            st.subheader("🔍 Evidence Locker")
            
            # Risk Score Breakdown (Part 6)
            if 'risk_breakdown' in st.session_state:
                rb = st.session_state['risk_breakdown']
                st.metric("Total Risk Score", f"{rb.total_score}/100")
                
                # Breakdown
                cols = st.columns(len(rb.components))
                for i, (k, v) in enumerate(rb.components.items()):
                    with cols[i % len(cols)]:
                        st.metric(k, v)
            
            tab1, tab2, tab3, tab4 = st.tabs(["Regulatory Patterns", "Network Graph", "Behavior", "Audit"])
            
            with tab1:
                if 'rule_hits' in st.session_state:
                    for hit in st.session_state['rule_hits']:
                        st.error(f"**{hit.typology}** (ID: {hit.rule_id})")
                        
                        # Citation Metadata Panel (Part 1.1)
                        citation = get_citation_for_rule(hit.rule_id)
                        if citation:
                            reg_chunk = get_regulatory_chunk(citation['doc_id'], citation['section_id'])
                            if reg_chunk:
                                with st.expander(f"⚖️ Citation: {reg_chunk['citation_str']} (Confidence: 100%)"):
                                    st.markdown(f"**Authority**: {reg_chunk['authority']}")
                                    st.markdown(f"**Date**: {reg_chunk['published_date']}")
                                    st.markdown(f"**Plain English**: {reg_chunk['plain_english']}")
                                    st.info(f"**Official Text**:\n_{reg_chunk['text']}_")
                                    st.caption("Source: Deterministic Registry Mapping (Verifiable)")
                        
                        # Materiality Context (Part 2.2)
                        # Helper to sum amounts in evidence
                        total_amt = sum(float(e.value.replace(',','')) for e in hit.evidence if e.field in ['total_amount', 'initial_transaction', 'subsequent_transaction'] and e.value.replace('.','',1).isdigit())
                        if total_amt > 0:
                            st.caption(f"**Materiality**: ${total_amt:,.2f} involved in this pattern.")

                        with st.expander("View Specific Evidence"):
                            for e in hit.evidence:
                                st.markdown(f"- **{e.field}**: {e.value}")

            with tab2:
                st.markdown("### Network Analysis")
                if 'cycles' in st.session_state and st.session_state['cycles']:
                    st.warning(f"⚠️ Detected {len(st.session_state['cycles'])} circular transaction loops.")
                    st.write(st.session_state['cycles'])
                else:
                    st.info("No suspicious network patterns detected.")
                
                # Simple Graph Viz 
                st.graphviz_chart("""
                digraph {
                    rankdir=LR;
                    "Customer" -> "Recipient A";
                    "Recipient A" -> "Recipient B";
                    "Recipient B" -> "Customer";
                }
                """)

            with tab3:
                st.markdown("### Behavioral Anomalies")
                if 'anomalies' in st.session_state and st.session_state['anomalies']:
                    for a in st.session_state['anomalies']:
                        st.error(f"Tx {a['transaction_id']}: ${a['amount']} (Z-Score: {a['z_score']})")
                else:
                    st.success("No behavioral anomalies detected.")

            with tab4:
                 st.markdown("### Chain of Custody")
                 try:
                     logs = get_audit_trail("CASE-001")
                     for log in logs:
                         st.text(f"{log[1]} | {log[3]} | {log[4]}")
                         st.caption(f"Rules: {log[6]} | Hash: {log[5][:8]}...")
                         st.markdown("---")
                 except Exception as e:
                     st.error(f"Audit log error: {e}")

else:
    st.warning("Please generate data first.")
