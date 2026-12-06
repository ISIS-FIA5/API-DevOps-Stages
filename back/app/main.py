from typing import List
from fastapi import FastAPI, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from datetime import date

from . import models, schemas
from .database import engine, SessionLocal

# Création de la table internships
models.Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def add_three_internships():
    """
    Ajout de 5 stages au lancement de l'appli
    """
    all_internships = [
        models.Internship(
            studentName="Steve LePoisson",
            companyName="Midegec",
            internshipTitle="Stage de recherche en Machine Learning",
            startDate=date(2026, 12, 12),
            endDate=date(2027, 3, 25)
        ),
        models.Internship(
            studentName="Nicolas Klein",
            companyName="ESN Lambda",
            internshipTitle="Stage de développement mobile",
            startDate=date(2026, 12, 12),
            endDate=date(2027, 3, 25)
        ),
        models.Internship(
            studentName="Jean-Pierre Ahuri",
            companyName="TrySanté Mutuelle",
            internshipTitle="Stage de consulting",
            startDate=date(2027, 2, 1),
            endDate=date(2027, 6, 20)
        ),
        models.Internship(
            studentName="Alexis Chantebois",
            companyName="Himun France",
            internshipTitle="Stage d'interopérabilité",
            startDate=date(2027, 4, 1),
            endDate=date(2027, 8, 1)
        ),
        models.Internship(
            studentName="Yolande Bernard",
            companyName="Bergon-Latoile",
            internshipTitle="Stage de recherche en deep learning",
            startDate=date(2027, 5, 12),
            endDate=date(2027, 9, 1)
        )
    ]

    db = SessionLocal()

    # Ajout des 5 stages si la table est vide
    if db.query(models.Internship).count() == 0:
        db.add_all(all_internships)
        db.commit()

    db.close()

app = FastAPI(
    title="API de gestion des stages",
    description="Mini-projet Cloud Computing : gestion des stages des étudiants",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "https://isis-fia5.github.io",
    ],
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type"],
)

add_three_internships()

# Erreurs de validation : 400 au lieu de 422, avec le message de la spec
@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    if request.method == "POST":
        message = "Creation failed"
    elif request.method == "DELETE":
        message = "Deletion failed"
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
        responses={
            404: {
                "model": schemas.ErrorMessage,
                "description": "Internship not found"
            }
        },
        tags=["Internships"])
def lire(internship_id: int, db: Session = Depends(get_db)):
    obj = db.get(models.Internship, internship_id)
    if obj is None:
        return JSONResponse(status_code=404,
                            content={"status": 404, "error": "Internship not found"})
    return obj


def _creer(data: schemas.InternshipCreate, db: Session):
    # Echec si l'id fourni existe déjà
    if data.id is not None and db.get(models.Internship, data.id) is not None:
        return JSONResponse(status_code=400,
                            content={"status": 400, "error": "Creation failed, internship already exists"})
    try:
        obj = models.Internship(**data.model_dump(exclude_none=True))
        db.add(obj)
        db.commit()
    except Exception:
        db.rollback()
        return JSONResponse(status_code=400,
                            content={"status": 400, "error": "Creation failed"})
    return {"status": 200, "message": "Internship created successfully"}


# POST /internships : création (id automatique ou fourni dans le body)
@app.post("/internships", response_model=schemas.StatusMessage,
          responses={
                400: {
                    "model": schemas.ErrorMessage,
                    "description": "Internship already exists"
                }
            },
          tags=["Internships"])
def creer(data: schemas.InternshipCreate, db: Session = Depends(get_db)):
    return _creer(data, db)


# PUT /internships/{id} : modification
@app.put("/internships/{internship_id}", response_model=schemas.StatusMessage,
        responses={
            404: {
                "model": schemas.ErrorMessage,
                "description": "Internship not found"
            }
        },
        tags=["Internships"])
def modifier(internship_id: int, data: schemas.InternshipUpdate,
             db: Session = Depends(get_db)):
    obj = db.get(models.Internship, internship_id)
    if obj is None:
        return JSONResponse(status_code=404,
                            content={"status": 404, "error": "Internship not found"})
    for champ, valeur in data.model_dump().items():
        setattr(obj, champ, valeur)
    db.commit()
    db.refresh(obj)
    return JSONResponse(status_code=200,
                        content={"status": 200, "message": "Internship updated successfully"})


# DELETE /internships/{id}
@app.delete("/internships/{internship_id}", response_model=schemas.StatusMessage,
            responses={
                404: {
                    "model": schemas.ErrorMessage,
                    "description": "Internship doesn't exist"
                }
            },
            tags=["Internships"])
def supprimer(internship_id: int, db: Session = Depends(get_db)):
    obj = db.get(models.Internship, internship_id)
    if obj is None:
        return JSONResponse(status_code=404,
                            content={"status": 404, "error": "Deletion failed, the internship doesn't exist"})
    db.delete(obj)
    db.commit()
    return {"status": 200, "message": "Internship deleted successfully"}