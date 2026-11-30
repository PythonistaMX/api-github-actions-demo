"""Configuración común de pytest.

Los secretos se inyectan con ``monkeypatch.setenv`` y valores de prueba,
nunca reales. ``create_app()`` vuelve a leer ``settings.py`` con
``from_pyfile``, así que toma estas variables en cada prueba nueva.

También se asignan al importar este módulo cuando la variable no existe o
está vacía (GitHub Actions exporta una cadena vacía si el secreto no está
definido), para que los módulos de prueba que aún crean la aplicación al
importarse vean ``APP_ENV=test`` y los secretos de prueba.
"""

import os

import pytest
from flask.testing import FlaskClient

from apiflaskdemo.project.models import Alumno, User, db
from data.alumnos import data_alumnos

SECRETOS_DE_PRUEBA = {
    "APP_SECRET_KEY": "prueba-clave-api-github-actions",
    "APP_SECURITY_PASSWORD_SALT": "prueba-salt-api-github-actions",
    "APP_ENV": "test",
    "APP_TESTING": "1",
    "APP_SEED_DATA": "1",
}

for _variable, _valor in SECRETOS_DE_PRUEBA.items():
    if not os.environ.get(_variable):
        os.environ[_variable] = _valor


@pytest.fixture
def secretos_de_prueba(monkeypatch):
    """Inyecta secretos y entorno de prueba mediante el entorno."""
    for variable, valor in SECRETOS_DE_PRUEBA.items():
        monkeypatch.setenv(variable, valor)


@pytest.fixture
def app(secretos_de_prueba):
    """Aplicación Flask de prueba, creada después de inyectar el entorno."""
    from apiflaskdemo import create_app

    return create_app()


@pytest.fixture
def base_de_datos(app):
    """Reinicia la base de datos antes de cada prueba para garantizar independencia."""
    with app.app_context():
        db.drop_all()
        db.create_all()
        for alumno in data_alumnos:
            db.session.add(Alumno(**alumno))
        admin = User(username="admin", email="example@example.com", active=True)
        admin.set_password("admin")
        db.session.add(admin)
        db.session.commit()
    yield


@pytest.fixture
def cliente(app, base_de_datos) -> FlaskClient:  # type: ignore[misc]
    """Cliente HTTP de prueba para la API."""
    with app.test_client() as cliente:
        yield cliente


@pytest.fixture
def sesion_admin(cliente):
    """Cliente con una sesión iniciada como admin."""
    respuesta = cliente.post(
        "/auth/login", json={"username": "admin", "password": "admin"}
    )
    assert respuesta.status_code == 200
    return cliente


@pytest.fixture
def cuenta_inexistente() -> int:
    """Número de cuenta válido en el esquema, pero ausente de la base."""
    return 9999999


@pytest.fixture
def alumno_valido() -> dict:
    """Cuerpo mínimo válido para crear o sustituir un alumno."""
    return {
        "nombre": "Amaranta",
        "primer_apellido": "González",
        "segundo_apellido": "García",
        "carrera": "Arquitectura",
        "semestre": 5,
        "promedio": 9.0,
        "al_corriente": True,
    }
