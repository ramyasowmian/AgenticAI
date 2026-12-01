from dotenv import load_dotenv, dotenv_values
import os

# Load the variables from the .env file into os.environ
load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")


if __name__ == "__main__":
    secret_keys = dotenv_values(".env")

    print("")
    print("Single API KE", os.getenv("GOOGLE_API_KEY"))
    print("")
    print("Single API KEY", secret_keys["GOOGLE_API_KEY"])
    print("")
    print("Complete Dictionary", secret_keys)



