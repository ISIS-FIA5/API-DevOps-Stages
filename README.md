# API DevOps Stages

## API

Lancer l'API en local :
```bash
python -m uvicorn app.main:app --reload
```

Accéder au Swagger :
[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## Docker

1. Construire l'image Docker :
   ```bash
   docker build -t stages-api:v1 back
   ```
2. Lancer l'image Docker :
   ```bash
   docker run --name stages-api stages-api:v1 -d
   ```
   OU en toile de fond :
   ```bash
   docker run -d --name stages-api stages-api:v1 -d
   ```