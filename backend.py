from datetime import datetime
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI()
folder = Path(__file__).parent
app.mount("/static", StaticFiles(directory=folder / "static"), name="static")
records = []  # cleared when the server restarts


class Entry(BaseModel):
    name: str
    host: str


class SignOut(BaseModel):
    reference: str


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@app.get("/")
def home():
    return FileResponse(folder / "index.html")


@app.post("/visits")
def submit(entry: Entry):
    record = entry.model_dump()
    if any(not value.strip() for value in record.values()):
        return {"message": "Complete all fields."}
    reference = f"VIS-{len(records) + 1:03d}"
    record["reference"] = reference
    record["status"] = "Inside"
    record["arrived"] = now()
    records.append(record)
    return {"message": f"Visitor signed in. Reference: {reference}"}


@app.post("/signout")
def sign_out(data: SignOut):
    for record in records:
        if record["reference"] == data.reference.strip().upper():
            if record["status"] == "Signed out":
                return {"message": f"Already signed out at {record['departed']}"}
            record["status"] = "Signed out"
            record["departed"] = now()
            return {"message": f"Signed out at {record['departed']}"}
    return {"message": "Unknown reference."}


@app.get("/inside")
def inside():
    return [r for r in records if r["status"] == "Inside"]