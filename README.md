# API DevOps Stages

## Groupe

- **Aïolah VAÏTI, Lucie GUEYVELIAN, Aimé GOETSCHEL, Alexandre DESOUTTER, Gabin DURAND**
  
 ## Ressources

- **API publique** : [https://api-devops-stages.onrender.com](https://api-devops-stages.onrender.com)
- **Documentation interactive (Swagger)** : [https://api-devops-stages.onrender.com/docs](https://api-devops-stages.onrender.com/docs)
- **Front** : [https://isis-fia5.github.io/API-DevOps-Stages](https://isis-fia5.github.io/API-DevOps-Stages)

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
[https://api-devops-stages.onrender.com/docs](https://api-devops-stages.onrender.com/docs)

## Endpoints API

### Swagger

> GET /docs

Cet endpoint permet d'accéder au Swagger de l'application et de tester les différents endpoints.
Le Swagger est fourni par OpenAPI.

### Liste des stages

> GET /internships

Cet endpoint retourne la liste des stages présents dans la base de données SQLite.
Si aucun stage n'existe dans la table, l'API renvoie un tableau vide.

### Accéder à un stage précis

> GET /internships/{internship_id}

Cet endpoint retourne un stage dont l'identifiant est spécifié dans l'URL.
Si le stage n'existe pas, l'API renvoie une erreur 404.

### Créer un stage

> POST /internships

Cet endpoint permet de créer un stage. Le corps de la requête doit contenir un objet JSON respectant le schéma InternshipCreate.

### Modifier un stage

> PUT /internships/{internship_id}

Cet endpoint permet de modifier un stage dont l'identifiant est spécifié dans l'URL. Le corps de la requête doit contenir un objet JSON respectant le schéma InternshipCreate.
Si le stage n'existe pas, l'API renvoie une erreur 404.

### Supprimer un stage

> DELETE /internships/{internship_id}

Cet endpoint permet de supprimer un stage dont l'identifiant est spécifié dans l'URL.
Si le stage à supprimer n'existe pas, l'API renvoie une erreur 404.

## Frontend sur GitHub Pages

Le workflow GitHub Actions publie le contenu du dossier `front/` à chaque push sur `main`.
Dans les paramètres du dépôt, choisir **Settings > Pages > Source > GitHub Actions**.

## Captures d'écran

### Dépôt GitHub
![Arborescence du dépôt GitHub](captures_ecran/depot_github.png)

### Déploiement sur Render
![Service Render en statut Live](captures_ecran/render_live.png)

![Configuration du Web Service (Root Directory, Docker, plan Free)](captures_ecran/render_config_01.png)
![Configuration du Web Service (Root Directory, Docker, plan Free)](captures_ecran/render_config_02.png)

### Swagger de l'API déployée
![Swagger sur l'URL Render](captures_ecran/swagger.png)

### Tests des endpoints
**GET /internships**

![GET /internships](captures_ecran/get_internships.png)

**GET /internships/{id}**

![GET /internships](captures_ecran/get_one_internship.png)

**POST /internships**

![POST /internships](captures_ecran/post_internship.png)

**PUT /internships/{id}**

![PUT /internships/{id}](captures_ecran/put_internships.png)

**DELETE /internships/{id}**

![DELETE /internships/{id}](captures_ecran/delete_internship.png)

### Front connecté à l'API
![Front GitHub Pages affichant les stages](captures_ecran/front.png)
