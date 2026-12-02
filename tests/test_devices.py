import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import DEFAULT_PAGE_SIZE, app
from app.models import Device
from scripts.seed_devices import DEVICES, seed


@pytest.fixture
def db():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with sessionmaker(bind=engine, expire_on_commit=False)() as session:
        yield session
    engine.dispose()


@pytest.fixture
def client(db):
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_seed_is_idempotent_and_preserves_existing(db):
    db.add(Device(name="Original", device_type="router", ip_address="10.0.0.1", status="online"))
    db.commit()
    assert seed(db) == (15, 0)
    assert seed(db) == (0, 15)
    devices = db.query(Device).all()
    assert len(devices) == 16
    assert {(d.name, d.device_type, d.ip_address, d.status) for d in devices if d.name != "Original"} == set(DEVICES)


def test_list_filters_and_pagination(client, db):
    seed(db)
    devices = client.get("/devices").json()
    assert len(devices) == 15
    assert [device["device_id"] for device in devices] == sorted(device["device_id"] for device in devices)
    assert len(client.get("/devices", params={"status": "offline"}).json()) == 4
    assert len(client.get("/devices", params={"device_type": "router"}).json()) == 5
    assert len(client.get("/devices", params={"search": "Cisco"}).json()) == 2
    assert client.get("/devices", params={"limit": 5, "offset": 5}).json() == devices[5:10]
    assert client.get("/devices", params={"offset": 2}).json() == devices[2:2 + DEFAULT_PAGE_SIZE]


@pytest.mark.parametrize("params", [{"limit": 0}, {"limit": 101}, {"offset": -1}])
def test_invalid_pagination(client, params):
    assert client.get("/devices", params=params).status_code == 422


def test_create_update_and_request_id(client):
    response = client.post("/devices", headers={"X-Request-ID": "test-123"}, json={
        "name": "Test", "device_type": "router", "ip_address": "10.0.0.2"
    })
    assert response.status_code == 201
    assert response.headers["X-Request-ID"] == "test-123"
    device = response.json()
    assert device["device_id"]
    assert device["status"] == "offline"
    updated = client.patch(f"/devices/{device['device_id']}/status", json={"status": "online"})
    assert updated.json()["status"] == "online"