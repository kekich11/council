from fastapi import FastAPI
from app.api.ask import router as ask_router


# Place at the start of application
# conn.execute("CREATE EXTENSION IF NOT EXISTS vector")



app = FastAPI()
app.include_router(ask_router)