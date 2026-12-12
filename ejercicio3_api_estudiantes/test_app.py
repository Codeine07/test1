import pytest
from app import app, init_db


@pytest.fixture
def client(tmp_path):
    app.config["DATABASE"] = str(tmp_path / "test_estudiantes.db")
    app.config["TESTING"] = True
    init_db()
    with app.test_client() as test_client:
        yield test_client


def test_listar_estudiantes_vacio(client):
    respuesta = client.get("/estudiantes")
    assert respuesta.status_code == 200
    assert respuesta.get_json() == []


def test_registrar_y_consultar_estudiante(client):
    creado = client.post(
        "/estudiantes",
        json={"nombre": "Ana", "carrera": "Sistemas", "nota": 17},
    )
    assert creado.status_code == 201
    datos = creado.get_json()
    assert datos["id"] == 1
    assert datos["nombre"] == "Ana"

    consulta = client.get("/estudiantes/1")
    assert consulta.status_code == 200
    assert consulta.get_json()["carrera"] == "Sistemas"


def test_validar_campos_invalidos(client):
    sin_nombre = client.post(
        "/estudiantes",
        json={"nombre": "", "carrera": "Industrial", "nota": 15},
    )
    assert sin_nombre.status_code == 400

    nota_fuera_de_rango = client.post(
        "/estudiantes",
        json={"nombre": "Carlos", "carrera": "Industrial", "nota": 25},
    )
    assert nota_fuera_de_rango.status_code == 400


def test_actualizar_estudiante(client):
    client.post(
        "/estudiantes",
        json={"nombre": "Lucia", "carrera": "Sistemas", "nota": 15},
    )
    actualizado = client.put(
        "/estudiantes/1",
        json={"nombre": "Lucia", "carrera": "Sistemas", "nota": 19},
    )
    assert actualizado.status_code == 200
    assert actualizado.get_json()["nota"] == 19.0


def test_eliminar_estudiante(client):
    client.post(
        "/estudiantes",
        json={"nombre": "Pedro", "carrera": "Industrial", "nota": 12},
    )
    eliminado = client.delete("/estudiantes/1")
    assert eliminado.status_code == 200

    consulta = client.get("/estudiantes/1")
    assert consulta.status_code == 404


def test_consultar_estudiante_inexistente(client):
    respuesta = client.get("/estudiantes/999")
    assert respuesta.status_code == 404
