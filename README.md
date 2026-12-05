# API DevOps Stages

## API

Lancer l'API en local :
```bash
> cd back
> python -m uvicorn app.main:app --reload
```

Accéder au Swagger :
[http://localhost:8000/docs](http://localhost:8000/docs)

## Docker

1. Construire l'image Docker :
   ```bash
   > cd back
   > docker build -t stages-api:v1 .
   ```
2. Lancer l'image Docker :
   ```bash
   > docker run --name stages-api -p 8000:8000 stages-api:v1
   ```
   OU en toile de fond :
   ```bash
   > docker run -d --name stages-api -p 8000:8000 stages-api:v1
   ```

Accéder au Swagger :
[http://localhost:8000/docs](http://localhost:8000/docs)