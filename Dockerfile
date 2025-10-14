FROM python:latest

WORKDIR /app

# Copie d'abord les dépendances
COPY requirements.txt .

# Installation des dépendances Python
RUN pip install --no-cache-dir -r requirements.txt

# Copie de tous les fichiers du projet dans l'image
#COPY . .

# Plus besoin de FLASK_APP ici
EXPOSE 5000

# Lancement de Flask
CMD ["python", "app.py"]
#CMD ["flask", "run", "--host=0.0.0.0"]
