from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel
from typing import Optional, List

app = FastAPI()

carriers = [
    {"id": 1, "code": "GHN", "name": "Giao Hang Nhanh", "max_weight_capacity": 5000, "status": "ACTIVE"},
    {"id": 2, "code": "GHTK", "name": "Giao Hang Tiet Kiem", "max_weight_capacity": 3000, "status": "ACTIVE"},
    {"id": 3, "code": "VTP", "name": "Viettel Post", "max_weight_capacity": 10000, "status": "SUSPENDED"}
]

shipments = [
    {"id": 1, "carrier_id": 1, "order_reference": "ORD-2026-001", "total_weight": 4200, "dispatch_date": "2026-07-01", "shift": "MORNING"}
]

class Carrier(BaseModel):
    code: str
    name: str
    max_weight_capacity: int
    status: str

class Shipment(BaseModel):
    carrier_id: int
    order_reference: str
    total_weight: int
    dispatch_date: str
    shift: str

@app.post("/carriers", status_code=status.HTTP_201_CREATED)
def create_carrier(data: Carrier):
    if any(c["code"] == data.code for c in carriers):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Carrier code already exists")
    if len(data.name.strip()) < 3:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Carrier name too short")
    if data.max_weight_capacity <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid weight capacity")
    if data.status not in {"ACTIVE", "INACTIVE", "SUSPENDED"}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid status")
    new_carrier = {"id": len(carriers) + 1, **data.dict()}
    carriers.append(new_carrier)
    return new_carrier

@app.get("/carriers")
def list_carriers(keyword: Optional[str] = None, status: Optional[str] = None, min_weight: Optional[int] = None):
    result = carriers
    if keyword:
        kw = keyword.lower()
        result = [c for c in result if kw in c["code"].lower() or kw in c["name"].lower()]
    if status:
        result = [c for c in result if c["status"] == status]
    if min_weight:
        result = [c for c in result if c["max_weight_capacity"] >= min_weight]
    return result

@app.get("/carriers/{carrier_id}")
def get_carrier(carrier_id: int):
    carrier = next((c for c in carriers if c["id"] == carrier_id), None)
    if not carrier:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Carrier not found")
    return carrier

@app.put("/carriers/{carrier_id}")
def update_carrier(carrier_id: int, data: Carrier):
    carrier = next((c for c in carriers if c["id"] == carrier_id), None)
    if not carrier:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Carrier not found")
    carrier.update(data.dict())
    return carrier

@app.delete("/carriers/{carrier_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_carrier(carrier_id: int):
    global carriers
    carriers = [c for c in carriers if c["id"] != carrier_id]
    return

@app.post("/shipments", status_code=status.HTTP_201_CREATED)
def create_shipment(data: Shipment):
    carrier = next((c for c in carriers if c["id"] == data.carrier_id), None)
    if not carrier:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Carrier not found")
    if carrier["status"] != "ACTIVE":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Carrier not active")
    if data.total_weight <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid shipment weight")
    if data.total_weight > carrier["max_weight_capacity"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Shipment exceeds carrier capacity")
    if any(s["carrier_id"] == data.carrier_id and s["dispatch_date"] == data.dispatch_date and s["shift"] == data.shift for s in shipments):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Duplicate schedule for carrier")
    if data.shift not in {"MORNING", "AFTERNOON", "NIGHT"}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid shift value")
    new_shipment = {"id": len(shipments) + 1, **data.dict()}
    shipments.append(new_shipment)
    return new_shipment

@app.get("/shipments")
def list_shipments():
    return shipments
