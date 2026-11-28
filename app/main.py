from fastapi import FastAPI



app = FastAPI(
    title="BloodConnect",
    description="Blood Donor and Recipient Network",
    version="1.0.0"
)


@app.get("/")
def home():
    return {"message": "Welcome to BloodConnect!"}