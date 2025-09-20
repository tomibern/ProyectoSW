from src.web import create_app

app = create_app()
app.testing = True
client = app.test_client()

def test_home():
    response = client.get('/')
    assert response.status_code == 200
    assert b"Hola mundo!" in response.data

def test_error_404():
    response = client.get("/test-404")
    assert response.status_code == 404
    assert b"Acceso no autorizado" in response.data

def test_error_401():
    response = client.get("/test-401")
    assert response.status_code == 401
    assert b"Acceso no autorizado" in response.data

def test_error_500():
    response = client.get("/test-500")
    assert response.status_code == 500
    assert b"Error interno" in response.data
