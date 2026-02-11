import os
import sys
sys.path.append(os.getcwd())

from src.llm_factory import LLMFactory

def test_openrouter_factory():
    print("Testing LLMFactory with OpenRouter...")
    API_KEY = os.getenv("OPENROUTER_API_KEY", "YOUR_KEY_HERE")
    
    # Create LLM via Factory
    llm = LLMFactory.create_llm(
        provider="OpenRouter", 
        model_name="perplexity/sonar-pro", 
        api_key=API_KEY
    )
    
    if not llm:
        print("❌ Factory failed to create LLM")
        return

    print(f"LLM Created: {type(llm)}")
    print(f"Base URL: {llm.openai_api_base}")
    
    try:
        response = llm.invoke("Test connection. Reply with 'Factory OK'.")
        print(f"✅ Response: {response.content}")
    except Exception as e:
        print(f"❌ Error invoking LLM: {e}")

if __name__ == "__main__":
    test_openrouter_factory()
