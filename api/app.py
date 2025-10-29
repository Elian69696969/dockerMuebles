from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
import os
import time
from datetime import datetime
from dotenv import load_dotenv
from functools import wraps
from urllib.parse import quote_plus

load_dotenv()

app = Flask(__name__)

# Configuración de la base de datos
db_user = os.getenv('DB_USER')
db_password = os.getenv('DB_PASSWORD')
db_host = os.getenv('DB_HOST', 'db')
db_name = os.getenv('DB_NAME', 'muebles_db')
db_port = os.getenv('DB_PORT', '1433')  # usa 1433 por defecto

# encode password (important si contiene caracteres especiales)
db_password_esc = quote_plus(db_password)

connection_string = (
    f"mssql+pyodbc://{db_user}:{db_password_esc}@{db_host}:{db_port}/{db_name}"
    "?driver=ODBC+Driver+17+for+SQL+Server"
)

app.config['SQLALCHEMY_DATABASE_URI'] = connection_string
#app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Modelo de Mueble
class Mueble(db.Model):
    __tablename__ = 'muebles'

    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(50), unique=True, nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    categoria = db.Column(db.String(50), nullable=False)
    material = db.Column(db.String(50))
    precio = db.Column(db.Numeric(10, 2), nullable=False)
    stock = db.Column(db.Integer, default=0)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    activo = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {
            'id': self.id,
            'codigo': self.codigo,
            'nombre': self.nombre,
            'categoria': self.categoria,
            'material': self.material,
            'precio': float(self.precio),
            'stock': self.stock,
            'fecha_creacion': self.fecha_creacion.isoformat(),
            'activo': self.activo
        }

# Esperar a que SQL Server esté listo
def wait_for_db():
    for i in range(10):
        try:
            with app.app_context():
                db.create_all()
            print("✅ Conexión exitosa a la base de datos.")
            return True
        except Exception as e:
            print(f"Intento {i+1}: error al conectar -> {e}")
            time.sleep(5)
    return False

# Decorador de manejo de errores
def handle_errors(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    return wrapper

# Rutas CRUD
@app.route('/api/muebles', methods=['GET'])
@handle_errors
def obtener_muebles():
    categoria = request.args.get('categoria')
    activos = request.args.get('activo', 'true').lower() == 'true'

    query = Mueble.query.filter_by(activo=activos)
    if categoria:
        query = query.filter(Mueble.categoria.ilike(f'%{categoria}%'))

    muebles = query.all()
    return jsonify([m.to_dict() for m in muebles])

@app.route('/api/muebles/<int:id>', methods=['GET'])
@handle_errors
def obtener_mueble(id):
    mueble = Mueble.query.get_or_404(id)
    return jsonify(mueble.to_dict())

@app.route('/api/muebles', methods=['POST'])
@handle_errors
def crear_mueble():
    data = request.get_json()
    if not data.get('codigo') or not data.get('nombre') or not data.get('categoria') or 'precio' not in data:
        return jsonify({'error': 'Faltan campos requeridos'}), 400

    if Mueble.query.filter_by(codigo=data['codigo']).first():
        return jsonify({'error': 'El código ya existe'}), 400

    nuevo = Mueble(
        codigo=data['codigo'],
        nombre=data['nombre'],
        categoria=data['categoria'],
        material=data.get('material'),
        precio=data['precio'],
        stock=data.get('stock', 0),
        activo=data.get('activo', True)
    )

    db.session.add(nuevo)
    db.session.commit()
    return jsonify(nuevo.to_dict()), 201

@app.route('/api/muebles/<int:id>', methods=['PUT'])
@handle_errors
def actualizar_mueble(id):
    mueble = Mueble.query.get_or_404(id)
    data = request.get_json()

    for field in ['codigo', 'nombre', 'categoria', 'material', 'precio', 'stock', 'activo']:
        if field in data:
            setattr(mueble, field, data[field])

    db.session.commit()
    return jsonify(mueble.to_dict())

@app.route('/api/muebles/<int:id>', methods=['DELETE'])
@handle_errors
def eliminar_mueble(id):
    mueble = Mueble.query.get_or_404(id)
    mueble.activo = False
    db.session.commit()
    return jsonify({'mensaje': 'Mueble desactivado correctamente'})

@app.route('/')
def index():
    return jsonify({
        'mensaje': 'API de Inventario de Muebles',
        'version': '1.0.0',
        'endpoints': {
            'listar': '/api/muebles',
            'detalle': '/api/muebles/<id>',
            'crear': '/api/muebles (POST)',
            'actualizar': '/api/muebles/<id> (PUT)',
            'eliminar': '/api/muebles/<id> (DELETE)'
        }
    })

if __name__ == '__main__':
    if wait_for_db():
        app.run(host='0.0.0.0', port=5000, debug=True)
