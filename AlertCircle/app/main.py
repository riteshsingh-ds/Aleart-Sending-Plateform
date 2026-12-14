from datetime import datetime, timezone
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.config import settings
from app.database import Base, engine, get_db, SessionLocal
from app.models import User, Contact, Group, Incident, IncidentRecipient
from app.schemas import RegisterIn, LoginIn, ContactIn, GroupIn, SosIn, AckIn
from app.security import hash_password, verify_password, make_token, current_user
from app.providers import send_push, send_sms, place_call

Base.metadata.create_all(bind=engine)
app = FastAPI(title="AlertCircle API", version="1.0.0",
              description="Emergency communication starter API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=False,
                   allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def create_admin():
    db = SessionLocal()
    try:
        if not db.query(User).filter(User.email == settings.admin_email.lower()).first():
            db.add(User(name="AlertCircle Admin", email=settings.admin_email.lower(),
                        password_hash=hash_password(settings.admin_password), role="admin"))
            db.commit()
    finally:
        db.close()

@app.get("/")
def home():
    return FileResponse(Path(__file__).parent.parent / "web" / "index.html")

@app.get("/health")
def health():
    return {"status": "ok", "service": "AlertCircle", "time": datetime.now(timezone.utc).isoformat()}

@app.post("/api/auth/register")
def register(data: RegisterIn, db: Session = Depends(get_db)):
    email = data.email.lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(409, "Email already registered")
    user = User(name=data.name, email=email, password_hash=hash_password(data.password))
    db.add(user); db.commit(); db.refresh(user)
    return {"access_token": make_token(user.id), "token_type": "bearer",
            "user": {"id": user.id, "name": user.name, "email": user.email, "role": user.role}}

@app.post("/api/auth/login")
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email.lower()).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Incorrect email or password")
    return {"access_token": make_token(user.id), "token_type": "bearer",
            "user": {"id": user.id, "name": user.name, "email": user.email, "role": user.role}}

@app.get("/api/me")
def me(user: User = Depends(current_user)):
    return {"id": user.id, "name": user.name, "email": user.email, "role": user.role}

@app.post("/api/contacts")
def add_contact(data: ContactIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    contact = Contact(owner_id=user.id, **data.model_dump())
    db.add(contact); db.commit(); db.refresh(contact)
    return contact_out(contact)

def contact_out(c):
    return {"id": c.id, "name": c.name, "phone": c.phone, "email": c.email,
            "consented": c.consented, "has_push_token": bool(c.fcm_token)}

@app.get("/api/contacts")
def list_contacts(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return [contact_out(c) for c in db.query(Contact).filter_by(owner_id=user.id).all()]

@app.delete("/api/contacts/{contact_id}")
def delete_contact(contact_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    c = db.query(Contact).filter_by(id=contact_id, owner_id=user.id).first()
    if not c: raise HTTPException(404, "Contact not found")
    db.delete(c); db.commit()
    return {"deleted": True}

@app.post("/api/groups")
def create_group(data: GroupIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    contacts = db.query(Contact).filter(Contact.owner_id == user.id, Contact.id.in_(data.contact_ids)).all()
    if len(contacts) != len(set(data.contact_ids)):
        raise HTTPException(400, "One or more contacts are invalid")
    group = Group(owner_id=user.id, name=data.name, contact_ids=",".join(map(str, data.contact_ids)))
    db.add(group); db.commit(); db.refresh(group)
    return {"id": group.id, "name": group.name, "contact_ids": data.contact_ids}

@app.get("/api/groups")
def list_groups(db: Session = Depends(get_db), user: User = Depends(current_user)):
    result = []
    for g in db.query(Group).filter_by(owner_id=user.id).all():
        result.append({"id": g.id, "name": g.name,
                       "contact_ids": [int(x) for x in g.contact_ids.split(",") if x]})
    return result

@app.post("/api/sos")
def create_sos(data: SosIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    contacts = db.query(Contact).filter(Contact.owner_id == user.id,
                                         Contact.id.in_(data.contact_ids)).all()
    if len(contacts) != len(set(data.contact_ids)):
        raise HTTPException(400, "One or more selected contacts are invalid")
    if any(not c.consented for c in contacts):
        raise HTTPException(400, "Every selected contact must have opted in to emergency alerts")
    incident = Incident(owner_id=user.id, message=data.message, category=data.category,
                        latitude=data.latitude, longitude=data.longitude)
    db.add(incident); db.flush()
    outcomes = []
    for c in contacts:
        rec = IncidentRecipient(incident_id=incident.id, contact_id=c.id,
                                contact_name=c.name, phone=c.phone)
        db.add(rec); db.flush()
        channels = []
        if c.fcm_token:
            status, detail = send_push(c.fcm_token, "ALERTCIRCLE EMERGENCY", data.message)
            rec.provider_status = status
            rec.provider_detail = detail
            channels.append({"channel":"push", "status":status, "detail":detail})
        else:
            channels.append({"channel":"push", "status":"not_configured", "detail":"No device token"})
        if data.send_sms:
            status, detail = send_sms(c.phone, f"ALERTCIRCLE EMERGENCY: {data.message}")
            channels.append({"channel":"sms", "status":status, "detail":detail})
        if data.place_call:
            status, detail = place_call(c.phone, incident.id)
            channels.append({"channel":"voice", "status":status, "detail":detail})
        outcomes.append({"contact_id":c.id, "name":c.name, "channels":channels})
    db.commit()
    return {"incident_id":incident.id, "status":"active",
            "message":"Incident created. Provider acceptance is not proof of recipient acknowledgement.",
            "recipients":outcomes}

@app.get("/api/incidents")
def incidents(db: Session = Depends(get_db), user: User = Depends(current_user)):
    rows = db.query(Incident).filter_by(owner_id=user.id).order_by(desc(Incident.created_at)).limit(100).all()
    return [incident_out(x) for x in rows]

def incident_out(x):
    return {"id":x.id, "message":x.message, "category":x.category, "status":x.status,
            "created_at":x.created_at.isoformat(),
            "latitude":x.latitude, "longitude":x.longitude,
            "recipients":[{"id":r.id,"contact_id":r.contact_id,"name":r.contact_name,
                           "acknowledged":r.acknowledged,"provider_status":r.provider_status}
                          for r in x.recipients]}

@app.get("/api/incidents/{incident_id}")
def get_incident(incident_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    x = db.query(Incident).filter_by(id=incident_id, owner_id=user.id).first()
    if not x: raise HTTPException(404, "Incident not found")
    return incident_out(x)

@app.post("/api/incidents/{incident_id}/acknowledge")
def acknowledge(incident_id: int, data: AckIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    x = db.query(Incident).filter_by(id=incident_id).first()
    if not x: raise HTTPException(404, "Incident not found")
    rec = db.query(IncidentRecipient).filter_by(incident_id=incident_id, contact_id=data.contact_id).first()
    if not rec: raise HTTPException(403, "This contact is not a recipient")
    rec.acknowledged = True
    rec.acknowledged_at = datetime.now(timezone.utc)
    db.commit()
    return {"acknowledged":True, "incident_id":incident_id}

@app.post("/api/incidents/{incident_id}/resolve")
def resolve(incident_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    x = db.query(Incident).filter_by(id=incident_id, owner_id=user.id).first()
    if not x: raise HTTPException(404, "Incident not found")
    x.status = "resolved"; db.commit()
    return {"resolved":True}

@app.get("/voice/incident/{incident_id}")
def voice_incident(incident_id: int):
    from fastapi.responses import Response
    from xml.sax.saxutils import escape
    db = SessionLocal()
    try:
        incident = db.get(Incident, incident_id)
        message = escape(incident.message if incident else "An emergency alert was sent.")
    finally:
        db.close()
    xml = f'<?xml version="1.0" encoding="UTF-8"?><Response><Say voice="alice">{message}</Say></Response>'
    return Response(content=xml, media_type="application/xml")
