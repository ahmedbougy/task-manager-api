from app.models import User

def test_register(client, app):
    response =  client.post("/api/auth/register", json={
            'email':'test@gmail.com',
            'password':'testpassword'
        })
    with app.app_context():
        user = User.query.filter_by(email='test@gmail.com').first()

    assert response.status_code == 201
    assert user is not None

def test_register_with_existing_email(client):
    first = client.post("/api/auth/register", json={
            'email':'test@gmail.com',
            'password':'testpassword'
        })
    assert first.status_code == 201
    response = client.post("/api/auth/register", json={
                'email':'test@gmail.com',
                'password':'testpassword'
            })
    assert response.status_code == 409

def test_register_invalid_email(client, app):
    response =  client.post("/api/auth/register", json={
                'email':'testgmail.com', # without "@"
                'password':'testpassword'
            })

    assert response.status_code == 400

def test_register_short_password(client, app)  :
    response =  client.post("/api/auth/register", json={
                'email':'test@gmail.com',
                'password':'123' # short_password
            })
    
    assert response.status_code == 400
 
def test_login_success(client):
    client.post("/api/auth/register", json={
            'email':'test@gmail.com',
            'password':'testpassword'
    })
    response = client.post("/api/auth/login", json={
        'email':'test@gmail.com',
        'password':'testpassword'
    })
    assert response.status_code == 200

    data = response.get_json()
    assert 'user' in data
    assert 'access_token' in data
    assert 'refresh_token' in data

def test_login_wrong_password(client):
    client.post("/api/auth/register", json={
            'email':'test@gmail.com',
            'password':'testpassword'
    })
    response = client.post("/api/auth/login", json={
        'email':'test@gmail.com',
        'password':'wrongpassword'
    })
    assert response.status_code == 401

def test_login_nonexistent_email(client):

    response = client.post("/api/auth/login", json={
        'email':'nobody@gmail.com',
        'password':'testpassword'
    })
    assert response.status_code == 401

def test_login_missing_fields(client):
    response = client.post("/api/auth/login", json={})
    assert response.status_code == 400

def test_refresh_success(client):
    client.post("/api/auth/register", json={
            'email':'test@gmail.com',
            'password':'testpassword'
    })
    response = client.post("/api/auth/login", json={
        'email':'test@gmail.com',
        'password':'testpassword'
    })
    assert response.status_code == 200

    data = response.get_json()
    refresh_token = data.get("refresh_token")
    response_2 = client.post("/api/auth/refresh", json={"refresh_token": refresh_token})
    
    assert response_2.status_code == 200
    data = response_2.get_json()
    assert "access_token" in data

def test_refresh_invalid_token(auth_client):
    response = auth_client.post("/api/auth/refresh", json={"refresh_token": "dkjlkjdsqlkjsqljlqsjqskjlsqjklkieaoaisfdkl"})# wrong refresh token
    assert response.status_code == 401

def test_refresh_revoked_token(client):
    client.post("/api/auth/register", json={
            'email':'test@gmail.com',
            'password':'testpassword'
    })
    response = client.post("/api/auth/login", json={
        'email':'test@gmail.com',
        'password':'testpassword'
    })
    assert response.status_code == 200

    data = response.get_json()
    refresh_token = data.get("refresh_token")

    client.post('/api/auth/logout', json={"refresh_token": refresh_token})

    response_2 = client.post("/api/auth/refresh", json={"refresh_token": refresh_token})
    
    assert response_2.status_code == 401

def test_logout_success(client):
    client.post("/api/auth/register", json={
            'email':'test@gmail.com',
            'password':'testpassword'
    })
    response = client.post("/api/auth/login", json={
        'email':'test@gmail.com',
        'password':'testpassword'
    })
    assert response.status_code == 200

    data = response.get_json()
    refresh_token = data.get("refresh_token")

    response_2 = client.post('/api/auth/logout', json={"refresh_token": refresh_token})
    assert response_2.status_code == 200

def test_logout_invalid_token(auth_client):
    response = auth_client.post("/api/auth/logout", json={"refresh_token": "dsqjhksqdhksqdJKSQJDHKSQK"}) #wrong
    assert response.status_code == 401

def test_refresh_returns_new_refresh_token(client):
    client.post("/api/auth/register", json={
            'email':'test@gmail.com',
            'password':'testpassword'
    })
    response = client.post("/api/auth/login", json={
        'email':'test@gmail.com',
        'password':'testpassword'
    })
    assert response.status_code == 200

    data = response.get_json()
    old_refresh_token = data.get("refresh_token")

    response_2 = client.post("/api/auth/refresh", json={
        "refresh_token":old_refresh_token
    })
    assert response_2.status_code == 200
    data = response_2.get_json()
    new_refresh_token = data.get("refresh_token")
    assert new_refresh_token != old_refresh_token

def test_refresh_old_token_revoked(client):
    client.post("/api/auth/register", json={
            'email':'test@gmail.com',
            'password':'testpassword'
    })
    response = client.post("/api/auth/login", json={
        'email':'test@gmail.com',
        'password':'testpassword'
    })
    assert response.status_code == 200

    data = response.get_json()
    old_refresh_token = data.get("refresh_token")

    response_1 = client.post("/api/auth/refresh", json={
        "refresh_token":old_refresh_token
    })
    assert response_1.status_code == 200

    response_2 = client.post("/api/auth/refresh", json={
            "refresh_token":old_refresh_token
        })
    assert response_2.status_code == 401

def test_refresh_reuse_detection(client):
    client.post("/api/auth/register", json={
            'email':'test@gmail.com',
            'password':'testpassword'
    })
    response = client.post("/api/auth/login", json={
        'email':'test@gmail.com',
        'password':'testpassword'
    })
    assert response.status_code == 200

    data = response.get_json()
    old_refresh_token = data.get("refresh_token")

    response_1 = client.post("/api/auth/refresh", json={
        "refresh_token":old_refresh_token
    })
    assert response_1.status_code == 200

    data = response_1.get_json()
    new_refresh_token = data.get("refresh_token")

    response_2 = client.post("/api/auth/refresh", json={
            "refresh_token":old_refresh_token
        })
    assert response_2.status_code == 401

    response_3 = client.post("/api/auth/refresh", json={
            "refresh_token":new_refresh_token
        })
    
    assert response_3.status_code == 401

def test_login_more_than_5_in_minute(client):
    for i in range(0,6):
        client.post("/api/auth/register", json={
                'email':f'test{i}@gmail.com',
                'password':'testpassword'
        })
        response = client.post("/api/auth/login", json={
            'email':f'{i}test@gmail.com',
            'password':'testpassword'
        })
    assert response.status_code == 429
