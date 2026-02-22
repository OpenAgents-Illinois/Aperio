import os

# Override database URL to use in-memory SQLite before any imports
os.environ["APERIO_DATABASE_URL"] = "sqlite://"
