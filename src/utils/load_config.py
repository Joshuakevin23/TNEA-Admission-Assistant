
import os
from dotenv import load_dotenv
import yaml
from pyprojroot import here
from groq import Groq
from langchain_groq import ChatGroq

load_dotenv()  # load from .env

print("Environment variables are loaded:", load_dotenv())


class LoadConfig:
    def __init__(self) -> None:
        # Compute project root based on this file location (…/src/utils -> project root)
        self.project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        cfg_path = os.path.join(self.project_root, "configs", "app_config.yml")
        with open(cfg_path) as cfg:
            app_config = yaml.load(cfg, Loader=yaml.FullLoader)

        self.load_directories(app_config=app_config)
        self.load_llm_configs(app_config=app_config)
        # Defer loading Groq models until they are actually needed to avoid
        # import-time dependency/version issues (e.g., httpx/groq mismatch).
        # Call `load_groq_models()` explicitly or use `get_groq_clients()`.

    def load_directories(self, app_config):
        # Resolve all directories relative to the computed project root to avoid src/ prefix issues
        def resolve(rel_path: str) -> str:
            return os.path.abspath(os.path.join(self.project_root, rel_path))

        self.stored_csv_xlsx_directory = resolve(
            app_config["directories"]["stored_csv_xlsx_directory"])
        self.stored_csv_xlsx_sqldb_directory = resolve(
            app_config["directories"]["stored_csv_xlsx_sqldb_directory"])
        self.uploaded_files_sqldb_directory = resolve(
            app_config["directories"]["uploaded_files_sqldb_directory"])
        self.sql_db_search_directory = resolve(
            app_config["directories"].get("sql_db_search_directory", "data/sql"))

        # Debug: print resolved absolute paths
        print("[DEBUG] project_root:", self.project_root)
        print("[DEBUG] stored_csv_xlsx_directory:", self.stored_csv_xlsx_directory)
        print("[DEBUG] stored_csv_xlsx_sqldb_directory:", self.stored_csv_xlsx_sqldb_directory)
        print("[DEBUG] uploaded_files_sqldb_directory:", self.uploaded_files_sqldb_directory)
        print("[DEBUG] sql_db_search_directory:", self.sql_db_search_directory)

    def load_llm_configs(self, app_config):
        self.model_name = os.getenv("GROQ_MODEL_NAME", app_config["llm_config"]["engine"])
        self.temperature = app_config["llm_config"]["temperature"]

    def load_groq_models(self):
        groq_api_key = os.getenv("GROQ_API_KEY")
        
        if not groq_api_key:
            raise ValueError("GROQ_API_KEY environment variable is required. Please set it in your .env file.")
        
        if not groq_api_key.startswith("gsk_"):
            raise ValueError(f"Invalid Groq API key format. API key should start with 'gsk_'. Current key starts with: {groq_api_key[:10]}...")

        try:
            self.groq_client = Groq(api_key=groq_api_key)
            self.langchain_llm = ChatGroq(
                groq_api_key=groq_api_key,
                model_name=self.model_name,
                temperature=self.temperature,
            )
            print(f"✅ Groq models loaded successfully with API key: {groq_api_key[:10]}...")
        except TypeError as e:
            print("Failed to initialize Groq client:", e)
            print(
                "This error often comes from an incompatible `httpx`/`groq` version.\n"
                "Possible fixes: install a compatible httpx version or upgrade/downgrade groq.\n"
                "Example: `pip install 'httpx==0.23.0'` or upgrade `groq` to match your httpx.`",
            )
            raise
        except Exception as e:
            print(f"Failed to initialize Groq models: {e}")
            raise

    def get_groq_clients(self):
        """Lazily initialize and return Groq client and LangChain wrapper."""
        if not hasattr(self, "groq_client") or not hasattr(self, "langchain_llm"):
            self.load_groq_models()
        return self.groq_client, self.langchain_llm