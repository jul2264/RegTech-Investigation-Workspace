import sys
import os

# Add project root to path just in case
sys.path.append(os.getcwd())

print("Attempting to import src.generation...")
try:
    import src.generation
    print(f"Successfully imported src.generation from {src.generation.__file__}")
except ImportError as e:
    print(f"Failed to import src.generation: {e}")

print("\nAttempting to import generate_sar directly...")
try:
    from src.generation import generate_sar
    print("Successfully imported generate_sar")
except ImportError as e:
    print(f"Failed to import generate_sar: {e}")

print("\nAttempting to import ChatOpenAI...")
try:
    from langchain_openai import ChatOpenAI
    print("Successfully imported ChatOpenAI")
except ImportError as e:
    print(f"Failed to import ChatOpenAI: {e}")

print("\nChecking Pydantic version...")
import pydantic
print(f"Pydantic version: {pydantic.VERSION}")
