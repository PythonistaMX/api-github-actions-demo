"""Casos de error de la API: 404, 403 tras logout y validación 422."""

import pytest

from apiflaskdemo import settings


def test_consultar_alumno_cuenta_inexistente_devuelve_404(cliente, cuenta_inexistente):
    # Preparar / Ejecutar
    respuesta = cliente.get(f"/api/alumno/{cuenta_inexistente}")

    # Verificar
    assert respuesta.status_code == 404


def test_sustituir_alumno_cuenta_inexistente_devuelve_404(
    cliente, cuenta_inexistente, alumno_valido
):
    # Preparar / Ejecutar
    respuesta = cliente.put(f"/api/alumno/{cuenta_inexistente}", json=alumno_valido)

    # Verificar
    assert respuesta.status_code == 404


def test_eliminar_alumno_cuenta_inexistente_devuelve_404(
    sesion_admin, cuenta_inexistente
):
    # Preparar / Ejecutar
    respuesta = sesion_admin.delete(f"/api/alumno/{cuenta_inexistente}")

    # Verificar
    assert respuesta.status_code == 404


def test_consultar_alumno_despues_de_eliminar_devuelve_404(sesion_admin):
    # Preparar
    from data.alumnos import data_alumnos

    cuenta = data_alumnos[0]["cuenta"]
    eliminacion = sesion_admin.delete(f"/api/alumno/{cuenta}")
    assert eliminacion.status_code == 200

    # Ejecutar
    respuesta = sesion_admin.get(f"/api/alumno/{cuenta}")

    # Verificar
    assert respuesta.status_code == 404


def test_eliminar_alumno_despues_de_cerrar_sesion_devuelve_403(sesion_admin):
    # Preparar
    from data.alumnos import data_alumnos

    cierre = sesion_admin.get("/auth/logout")
    assert cierre.status_code == 200

    # Ejecutar
    respuesta = sesion_admin.delete(f"/api/alumno/{data_alumnos[0]['cuenta']}")

    # Verificar
    assert respuesta.status_code == 403


@pytest.mark.parametrize(
    "ajustes, id_caso",
    [
        ({"carrera": "Natación"}, "carrera_ajena"),
        ({"semestre": -4}, "semestre_negativo"),
        ({"promedio": 20.0}, "promedio_mayor_a_10"),
        ({"nombre": None, "_quitar": "nombre"}, "sin_nombre"),
    ],
    ids=["carrera_ajena", "semestre_negativo", "promedio_mayor_a_10", "sin_nombre"],
)
def test_crear_alumno_campo_invalido_devuelve_422(
    cliente, alumno_valido, ajustes, id_caso
):
    # Preparar
    cuerpo = dict(alumno_valido)
    if ajustes.get("_quitar") == "nombre":
        cuerpo.pop("nombre")
    else:
        cuerpo.update({k: v for k, v in ajustes.items() if k != "_quitar"})

    # Ejecutar
    respuesta = cliente.post("/api/alumno/1234569", json=cuerpo)

    # Verificar
    assert respuesta.status_code == 422


def test_iniciar_sesion_sin_password_devuelve_422(cliente):
    # Preparar / Ejecutar
    respuesta = cliente.post("/auth/login", json={"username": "admin"})

    # Verificar
    assert respuesta.status_code == 422


def test_secretos_de_prueba_vienen_del_entorno(app):
    # Preparar / Verificar
    assert app.config["SECRET_KEY"] == "prueba-clave-api-github-actions"
    assert app.config["SECURITY_PASSWORD_SALT"] == "prueba-salt-api-github-actions"
    assert "prueba-clave-api-github-actions" not in settings.__file__
    assert app.config["SECRET_KEY"]
