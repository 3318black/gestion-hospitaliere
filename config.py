import os
import secrets

from dotenv import load_dotenv

load_dotenv()


class Config:
    # Sans SECRET_KEY fournie, une clé aléatoire par processus : les sessions ne
    # survivent pas à un redémarrage, mais aucune clé connue n'est jamais en jeu.
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

    # SQLite par défaut pour démarrer sans serveur ; SQL Server via DATABASE_URL
    # (exemple dans .env.example).
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///hospital.db")

    SQLALCHEMY_TRACK_MODIFICATIONS = False
