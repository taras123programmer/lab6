from os import getenv

class DevConfig:
    # USERNAME = 'root'
    # PASSWORD = 'password'
    # DATABASE = 'MoviesDB'
    # HOST = getenv("DB_HOST", "localhost")
    SQLALCHEMY_DATABASE_URI = 'sqlite:///mydatabase.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SECRET_KEY = "secret-key-sdsfs"