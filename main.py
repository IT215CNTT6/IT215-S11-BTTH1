from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone


from database import Base, engine, get_db
from schemas import ParkingSlotCreate



app = FastAPI()



class ParkingSlot(Base):
    __tablename__ = "parking_slots"
    id = Column(Integer,primary_key=True, autoincrement=True)
    slot_code = Column(String(50),unique=True,nullable=False)
    zone_name = Column(String(255),nullable=False)
    max_weight = Column(Integer,nullable=False)
    is_available = Column(Boolean,default=True)


Base.metadata.create_all(bind=engine)


def response(
    statusCode,message,error,data,path):

    return {
        "statusCode": statusCode,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp":datetime.now(timezone.utc).isoformat()
    }



@app.post("/parking-slots")
def create_slot(slot: ParkingSlotCreate,db: Session = Depends(get_db)):

    try:
        new_slot = ParkingSlot(
            slot_code=slot.slot_code,
            zone_name=slot.zone_name,
            max_weight=slot.max_weight,
            is_available=slot.is_available
        )
        db.add(new_slot)
        db.commit()
        db.refresh(new_slot)

        return response(201,"Thêm vị trí đỗ xe thành công",None,
            {
                "id": new_slot.id,
                "slot_code": new_slot.slot_code,
                "zone_name": new_slot.zone_name,
                "max_weight": new_slot.max_weight,
                "is_available": new_slot.is_available
            },"/parking-slots"
)


    except IntegrityError:
        db.rollback()
        return response(400,"Mã vị trí đỗ đã tồn tại","Duplicate slot_code",None,"/parking-slots")
        
    except Exception as e:
        db.rollback()
        return response(500,"Database error", str(e),None, "/parking-slots")


@app.get("/parking-slots")
def get_slots(db: Session = Depends(get_db)):

    slots = db.query(ParkingSlot).all()
    data = []
    for slot in slots:
        data.append({
            "id": slot.id,
            "slot_code": slot.slot_code,
            "zone_name": slot.zone_name,
            "max_weight": slot.max_weight,
            "is_available": slot.is_available
        })

    return response(200,"Lấy danh sách thành công", None,data, "/parking-slots")


@app.get("/parking-slots/{slot_id}")
def get_detail(slot_id: int,db: Session = Depends(get_db)):

    slot = db.query(ParkingSlot).filter(ParkingSlot.id == slot_id).first()
    if slot is None:
        raise HTTPException(
            status_code=404,
            detail="Parking slot not found"
        )



    return response(200,"Lấy thông tin thành công",None,
        {
            "id": slot.id,
            "slot_code": slot.slot_code,
            "zone_name": slot.zone_name,
            "max_weight": slot.max_weight,
            "is_available": slot.is_available
        },
        f"/parking-slots/{slot_id}"
    )