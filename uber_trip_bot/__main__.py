"""
Permite executar o bot com: python -m uber_trip_bot
"""

from dotenv import load_dotenv

load_dotenv()

if __name__ == "__main__":
    from .main import main
    main()
