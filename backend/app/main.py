from datetime import datetime

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .agent import decide_channel_and_message
from .database import Base, SessionLocal, engine
from .models import Appointment, Patient, Visit
from .schemas import AppointmentOut, GenerateQueueRequest, ReviewUpdateRequest, SeedResponse
from .seed import seed_data

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Appointment Reminder Agent")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _to_out(a: Appointment) -> AppointmentOut:
    return AppointmentOut(
        id=a.id,
        patient_id=a.patient_id,
        patient_name=a.patient.full_name,
        age=a.patient.age,
        appointment_type=a.appointment_type,
        scheduled_for=a.scheduled_for,
        status=a.status,
        channel=a.channel,
        draft_message=a.draft_message,
        approved_message=a.approved_message,
        dispatched_at=a.dispatched_at,
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/seed", response_model=SeedResponse)
def seed(db: Session = Depends(get_db)):
    seed_data(db)
    return SeedResponse(message="Seed data created.")


@app.get("/appointments", response_model=list[AppointmentOut])
def list_appointments(db: Session = Depends(get_db)):
    rows = db.query(Appointment).join(Patient).order_by(Appointment.scheduled_for.asc()).all()
    return [_to_out(r) for r in rows]


@app.post("/generate-queue", response_model=list[AppointmentOut])
def generate_queue(payload: GenerateQueueRequest, db: Session = Depends(get_db)):
    rows = db.query(Appointment).filter(Appointment.id.in_(payload.appointment_ids)).all()
    if not rows:
        raise HTTPException(status_code=404, detail="No appointments found for provided IDs.")

    def history_fetcher(patient_id: int) -> list[Visit]:
        return db.query(Visit).filter(Visit.patient_id == patient_id).all()

    for appt in rows:
        channel, message = decide_channel_and_message(appt, history_fetcher)
        appt.channel = channel
        appt.draft_message = message
        appt.status = "drafted"
    db.commit()
    for appt in rows:
        db.refresh(appt)
    return [_to_out(r) for r in rows]


@app.put("/appointments/{appointment_id}/review", response_model=AppointmentOut)
def review_appointment(appointment_id: int, payload: ReviewUpdateRequest, db: Session = Depends(get_db)):
    appt = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found.")

    appt.channel = payload.channel
    appt.approved_message = payload.approved_message
    appt.status = "approved"
    db.commit()
    db.refresh(appt)
    return _to_out(appt)


@app.post("/appointments/{appointment_id}/dispatch", response_model=AppointmentOut)
def dispatch_appointment(appointment_id: int, db: Session = Depends(get_db)):
    appt = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found.")
    if appt.status != "approved":
        raise HTTPException(status_code=400, detail="Appointment must be approved before dispatch.")

    appt.status = "dispatched"
    appt.dispatched_at = datetime.utcnow()
    db.commit()
    db.refresh(appt)
    return _to_out(appt)
