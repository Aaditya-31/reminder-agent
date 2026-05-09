from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from .models import Appointment, Patient, Visit


def seed_data(db: Session) -> None:
    db.query(Appointment).delete()
    db.query(Visit).delete()
    db.query(Patient).delete()
    db.commit()

    patients = [
        Patient(full_name="Ananya Rao", age=28, email="ananya@example.com", phone="+919000000001"),
        Patient(full_name="Rakesh Mehta", age=71, email="rakesh@example.com", phone="+919000000002"),
        Patient(full_name="Priya Sharma", age=45, email="priya@example.com", phone="+919000000003"),
    ]
    db.add_all(patients)
    db.flush()

    visits = [
        Visit(patient_id=patients[0].id, status="completed"),
        Visit(patient_id=patients[0].id, status="completed"),
        Visit(patient_id=patients[1].id, status="no_show"),
        Visit(patient_id=patients[1].id, status="no_show"),
        Visit(patient_id=patients[1].id, status="completed"),
        Visit(patient_id=patients[2].id, status="completed"),
        Visit(patient_id=patients[2].id, status="no_show"),
    ]
    db.add_all(visits)
    db.flush()

    upcoming = [
        Appointment(
            patient_id=patients[0].id,
            appointment_type="Annual Checkup",
            scheduled_for=datetime.utcnow() + timedelta(days=1, hours=2),
        ),
        Appointment(
            patient_id=patients[1].id,
            appointment_type="Procedure",
            scheduled_for=datetime.utcnow() + timedelta(days=2, hours=1),
        ),
        Appointment(
            patient_id=patients[2].id,
            appointment_type="Follow-up",
            scheduled_for=datetime.utcnow() + timedelta(days=1, hours=5),
        ),
    ]
    db.add_all(upcoming)
    db.commit()
