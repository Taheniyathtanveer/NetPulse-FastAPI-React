import logging
import os
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Device
from app.schemas import DeviceCreate, DeviceRead, DeviceStatus, DeviceType, StatusUpdate

logger = logging.getLogger("netpulse")
DEFAULT_PAGE_SIZE = int(os.getenv("DEFAULT_PAGE_SIZE", "20"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="NetPulse", lifespan=lifespan)


@app.middleware("http")
async def request_logging(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or str(uuid4())
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    logger.info("%s %s %s request_id=%s", request.method, request.url.path, response.status_code, request_id)
    return response


@app.get("/devices", response_model=list[DeviceRead])
def list_devices(
    status: DeviceStatus | None = None,
    device_type: DeviceType | None = None,
    search: str | None = None,
    limit: int | None = Query(default=None, ge=1, le=100),
    offset: int | None = Query(default=None, ge=0),
    db: Session = Depends(get_db),
):
    statement = select(Device)
    if status is not None:
        statement = statement.where(Device.status == status)
    if device_type is not None:
        statement = statement.where(Device.device_type == device_type)
    if search:
        term = f"%{search}%"
        statement = statement.where(or_(Device.name.ilike(term), Device.ip_address.ilike(term)))
    statement = statement.order_by(Device.device_id)
    if offset is not None:
        statement = statement.offset(offset).limit(limit or DEFAULT_PAGE_SIZE)
    elif limit is not None:
        statement = statement.limit(limit)
    return db.scalars(statement).all()


@app.post("/devices", response_model=DeviceRead, status_code=201)
def create_device(device: DeviceCreate, db: Session = Depends(get_db)):
    record = Device(**device.model_dump())
    db.add(record)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Device name or IP address already exists")
    db.refresh(record)
    return record


@app.patch("/devices/{device_id}/status", response_model=DeviceRead)
def update_status(device_id: str, update: StatusUpdate, db: Session = Depends(get_db)):
    device = db.get(Device, device_id)
    if device is None:
        raise HTTPException(status_code=404, detail="Device not found")
    device.status = update.status
    db.commit()
    db.refresh(device)
    return device