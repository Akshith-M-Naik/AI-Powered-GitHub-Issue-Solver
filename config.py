import os
from dotenv import load_dotenv


def load_environment() -> None:
    """Load environment variables from a .env file if present."""
    # This is a tiny helper so the rest of the code can just rely on os.environ.
    # It is safe to call multiple times; dotenv will no-op on subsequent calls.
    load_dotenv()


def get_groq_settings() -> dict:
    """Return Groq / LLM related settings from environment variables."""
    load_environment()
    groq_api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not groq_api_key:
        raise RuntimeError(
            "GROQ_API_KEY is missing. Please set it in your environment or in a .env file."
        )

    # Default to a lightweight, widely available Groq Llama 3.1 model.
    # You can override this via the GROQ_MODEL_NAME env var based on the
    # latest supported models listed in the Groq console.
    # Common models: llama-3.1-8b-instant, llama-3.3-70b-versatile, llama-3.1-70b-versatile
    model_name = os.getenv("GROQ_MODEL_NAME", "llama-3.1-8b-instant").strip()
    
    # Warn if using deprecated model
    if "70b-versatile" in model_name and "3.3" not in model_name:
        print(f"Warning: Model '{model_name}' may be deprecated. Consider using 'llama-3.3-70b-versatile' or 'llama-3.1-8b-instant'")

    return {
        "api_key": groq_api_key,
        "model_name": model_name,
    }


def get_github_settings() -> dict:
    """Return GitHub related settings from environment variables."""
    load_environment()
    github_token = os.getenv("GITHUB_TOKEN", "").strip()
    return {
        "token": github_token,
    }


