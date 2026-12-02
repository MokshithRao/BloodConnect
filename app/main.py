from fastapi import FastAPI
from app.auth.routes import router as auth_router


app = FastAPI(
    title="BloodConnect",
    description="Blood Donor and Recipient Network",
    version="1.0.0"
)


app.include_router(auth_router)

@app.get("/")
def home():
    return {"message": "Welcome to BloodConnect!"}