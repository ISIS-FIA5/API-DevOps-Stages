from typing import List
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from . import models, schemas
from .database import engine, SessionLocal

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API de gestion des stages",
    description="Mini-projet Cloud Computing : gestion des stages des étudiants",
    version="1.0.0",
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Erreurs de validation : 400 au lieu de 422, avec le message de la spec
@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    if request.method == "POST":
        message = "Creation failed"
    elif request.method == "DELETE":
        message = "Delete failed"
    else:
        message = "Validation failed"
    return JSONResponse(
        status_code=400,
        content={"status": 400, "message": message,
                 "detail": jsonable_encoder(exc.errors())},
    )


@app.get("/", tags=["Accueil"])
def accueil():
    return {"message": "API de gestion des stages. Documentation sur /docs"}


# GET /internships : liste
@app.get("/internships", response_model=List[schemas.InternshipOut],
         tags=["Internships"])
def lister(db: Session = Depends(get_db)):
    return db.query(models.Internship).all()


# GET /internships/{id} : un stage
@app.get("/internships/{internship_id}", response_model=schemas.InternshipOut,
         tags=["Internships"])
def lire(internship_id: int, db: Session = Depends(get_db)):
    obj = db.get(models.Internship, internship_id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Internship not found")
    return obj


def _creer(data: schemas.InternshipCreate, db: Session):
    # Echec si l'id fourni existe déjà
    if data.id is not None and db.get(models.Internship, data.id) is not None:
        return JSONResponse(status_code=400,
                            content={"status": 400, "message": "Creation failed"})
    try:
        obj = models.Internship(**data.model_dump(exclude_none=True))
        db.add(obj)
        db.commit()
    except Exception:
        db.rollback()
        return JSONResponse(status_code=400,
                            content={"status": 400, "message": "Creation failed"})
    return {"status": 200, "message": "Creation successful"}


# POST /internships : création (id automatique ou fourni dans le body)
@app.post("/internships", response_model=schemas.StatusMessage,
          tags=["Internships"])
def creer(data: schemas.InternshipCreate, db: Session = Depends(get_db)):
    return _creer(data, db)


# POST /internships/{id} : création avec id dans l'URL (comme dans la spec)
@app.post("/internships/{internship_id}", response_model=schemas.StatusMessage,
          tags=["Internships"])
def creer_avec_id(internship_id: int, data: schemas.InternshipCreate,
                  db: Session = Depends(get_db)):
    data.id = internship_id
    return _creer(data, db)


# PUT /internships/{id} : modification
@app.put("/internships/{internship_id}", response_model=schemas.InternshipOut,
         tags=["Internships"])
def modifier(internship_id: int, data: schemas.InternshipUpdate,
             db: Session = Depends(get_db)):
    obj = db.get(models.Internship, internship_id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Internship not found")
    for champ, valeur in data.model_dump().items():
        setattr(obj, champ, valeur)
    db.commit()
    db.refresh(obj)
    return obj


# DELETE /internships/{id}
@app.delete("/internships/{internship_id}", response_model=schemas.StatusMessage,
            tags=["Internships"])
def supprimer(internship_id: int, db: Session = Depends(get_db)):
    obj = db.get(models.Internship, internship_id)
    if obj is None:
        return JSONResponse(status_code=400,
                            content={"status": 400, "message": "Delete failed"})
    db.delete(obj)
    db.commit()
    return {"status": 200, "message": "Delete successful"}