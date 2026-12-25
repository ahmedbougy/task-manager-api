from app import create_app
from app.config import TestingConfig
from app.extensions import db
import pytest
@pytest.fixture
def app():
    app = create_app(TestingConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def client2(app):
    return app.test_client()


@pytest.fixture
def auth_client(client):
    client.post("/api/auth/register", json={
        'email':'test@gmail.com',
        'password':'testpassword'
    })
    response = client.post("/api/auth/login", json={
        'email':'test@gmail.com',
        'password':'testpassword'
    })
    token = response.get_json()["access_token"]
    client.environ_base['HTTP_AUTHORIZATION'] = f'Bearer {token}'

    return client

@pytest.fixture
def auth_client2(client2):
    client2.post("/api/auth/register", json={
        'email':'test2@gmail.com',
        'password':'testpassword'
    })
    response = client2.post("/api/auth/login", json={
        'email':'test2@gmail.com',
        'password':'testpassword'
    })
    token = response.get_json()["access_token"]
    client2.environ_base['HTTP_AUTHORIZATION'] = f'Bearer {token}'

    return client2

