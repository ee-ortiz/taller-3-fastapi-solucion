from datetime import datetime
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pymongo import MongoClient
from dotenv import load_dotenv

app = FastAPI()

# Configuración de CORS para permitir peticiones desde cualquier cliente
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# ==========================================
# Configuración de Base de Datos
# ==========================================

# NOTA: Para despliegue, utilice la variable de entorno MONGO_URI:
load_dotenv()
client = MongoClient(os.environ["MONGO_URI"])

# Conexión local al cluster Admonsis
# client = MongoClient("mongodb://<usuario>:<contraseña>@157.253.236.88:8087")
#client = MongoClient("")

# Conexión a la base de datos asignada
# db = client["ISIS*******"]
db = client["EE_ORTIZ"]

# ==========================================
# Endpoints
# ==========================================

@app.get("/")
def inicio():
    """Endpoint de verificación de estado y documentación."""
    return {
        "estado": "API funcionando correctamente",
        "documentacion": "/docs"
    }

@app.get('/bares/{bar_id}/comentarios')
def get_comentarios(bar_id: int):
    """Retorna la lista de comentarios asociados a un bar."""
    comentarios = list(db["comentarios_bares"].find(
        {"bar_id": bar_id},
        {"_id": 0}
    ))
    if not comentarios:
        raise HTTPException(status_code=404, detail=f"No se encontraron comentarios para el bar con ID {bar_id}")
    return comentarios

@app.post('/bares/{bar_id}/comentarios')
def post_comentario(bar_id: int, datos: dict):
    """Crea un nuevo comentario para un bar específico."""
    datos['bar_id'] = bar_id
    datos['fecha'] = datetime.now().isoformat()
    db["comentarios_bares"].insert_one(datos)
    return {'mensaje': 'Comentario guardado'}

@app.get('/bares/{bar_id}/eventos')
def get_eventos(bar_id: int):
    """Retorna todos los eventos programados en un bar específico."""
    eventos = list(db["eventos"].find(
        {"bar_id": bar_id},
        {"_id": 0}
    ))
    if not eventos:
        raise HTTPException(status_code=404, detail=f"No se encontraron eventos para el bar con ID {bar_id}")
    return eventos

@app.post('/bares/{bar_id}/eventos')
def post_evento(bar_id: int, datos: dict):
    """Registra un nuevo evento para un bar."""
    datos['bar_id'] = bar_id
    datos['fecha_creacion'] = datetime.now().isoformat()
    db["eventos"].insert_one(datos)
    return {'mensaje': 'Evento registrado'}