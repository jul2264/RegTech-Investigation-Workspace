import os
from langchain_openai import ChatOpenAI

class LLMFactory:
    @staticmethod
    def create_llm(provider="OpenAI", model_name="gpt-4o", api_key=None, temperature=0):
        """
        Creates a ChatOpenAI instance configured for the specified provider.
        
        Args:
            provider (str): "OpenAI" or "OpenRouter"
            model_name (str): e.g. "gpt-4o" or "perplexity/sonar-pro"
            api_key (str): The API key for the provider
            temperature (float): Model temperature
            
        Returns:
            ChatOpenAI: Configured LLM instance
        """
        if not api_key:
            return None
            
        if provider == "OpenRouter":
            # Direct alignment with working debug script results
            return ChatOpenAI(
                model=model_name,
                temperature=temperature,
                openai_api_key=api_key,
                openai_api_base="https://openrouter.ai/api/v1",
                # validation_request=False, # Disable internal validation calls
                max_tokens=1000, 
                default_headers={
                    "HTTP-Referer": "http://localhost:8501", 
                    "X-Title": "RegTech Debugger"
                }
            )
        else:
            # Default to standard OpenAI
            return ChatOpenAI(
                model=model_name,
                temperature=temperature,
                openai_api_key=api_key
            )
