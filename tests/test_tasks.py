def test_create_task_failed(client):
    client.post("/api/auth/register", json={
                'email':'test@gmail.com',
                'password':'testpassword'
    })
    response = client.post("/api/auth/login", json={
        'email':'test@gmail.com',
        'password':'testpassword'
    })
    assert response.status_code == 200
    response_2 = client.post('/api/tasks', json={
        'title': 'مهمة اختبار',
        'description': 'وصف',
        'completed': False
    })
    assert response_2.status_code == 401

def test_create_success(auth_client):
    response = auth_client.post('/api/tasks', json={
        'title': 'مهمة اختبار',
        'description': 'وصف',
        'completed': False
    })
    assert response.status_code == 201
    data = response.get_json()
    assert data["task"]["title"] == "مهمة اختبار"

def test_create_task_empty_title(auth_client):
    response = auth_client.post('/api/tasks', json={
        'title':'',
        'description': 'وصف',
        'completed': False
    })
    assert response.status_code == 400

def test_get_tasks_empty(auth_client):
    response = auth_client.get('/api/tasks')
    assert response.status_code == 200
    data = response.get_json()
    assert data['count'] == 0

def test_get_tasks(auth_client):
    response = auth_client.post('/api/tasks', json={
        'title': 'مهمة اختبار',
        'description': 'وصف',
        'completed': False
    })
    assert response.status_code == 201

    response_2 = auth_client.get('/api/tasks')
    assert response_2.status_code == 200
    data = response_2.get_json()
    assert data['count'] == 1

def test_get_task(auth_client):
    response = auth_client.post('/api/tasks', json={
        'title': 'مهمة اختبار',
        'description': 'وصف',
        'completed': False
    })
    assert response.status_code == 201
    task_id = response.get_json()['task']['id']

    response_2 = auth_client.get(f'/api/tasks/{task_id}')
    assert response_2.status_code == 200
    data = response_2.get_json()
    assert data["task"]["title"] == "مهمة اختبار"
    
def test_get_task_not_found(auth_client):
    response = auth_client.get('/api/tasks/1')
    assert response.status_code == 404

def test_get_task_other_user(auth_client, auth_client2):
    response = auth_client.post('/api/tasks', json={
            'title': 'مهمة اختبار',
            'description': 'وصف',
            'completed': False
    })
    assert response.status_code == 201

    task_id = response.get_json()['task']['id']
    response_2 = auth_client2.get(f'/api/tasks/{task_id}')
    assert response_2.status_code == 404

def test_update_task(auth_client):
    response = auth_client.post('/api/tasks', json={
            'title': 'مهمة اختبار',
            'description': 'وصف',
            'completed': False
    })
    assert response.status_code == 201
    task_id = response.get_json()['task']['id']

    response_2 = auth_client.put(f'/api/tasks/{task_id}', json={
        'title': 'مهمة اختبار تعديل',
        'description': 'وصف',
        'completed': False
    })
    assert response_2.status_code == 200
    data = response_2.get_json()
    assert data["task"]["title"] == 'مهمة اختبار تعديل'

def test_update_task_not_found(auth_client):
    response = auth_client.put('/api/tasks/1', json={
            'title': 'مهمة اختبار تعديل',
            'description': 'وصف',
            'completed': False
    })
    assert response.status_code == 404

def test_update_task_other_user(auth_client, auth_client2):
    response = auth_client.post('/api/tasks', json={
            'title': 'مهمة اختبار',
            'description': 'وصف',
            'completed': False
    })
    assert response.status_code == 201
    task_id = response.get_json()['task']['id']

    response_2 = auth_client2.put(f'/api/tasks/{task_id}', json={
            'title': 'مهمة اختبار تعديل',
            'description': 'وصف',
            'completed': False
    })
    assert response_2.status_code == 404

def test_delete_task(auth_client):
    response = auth_client.post('/api/tasks', json={
            'title': 'مهمة اختبار',
            'description': 'وصف',
            'completed': False
    })
    assert response.status_code == 201
    task_id = response.get_json()['task']['id']

    response_2 = auth_client.delete(f'/api/tasks/{task_id}')
    assert response_2.status_code == 200
    # تحقق أن المهمة لم تعد موجودة
    response_3 = auth_client.get(f'/api/tasks/{task_id}')
    assert response_3.status_code == 404


def test_delete_task_not_found(auth_client):
    response = auth_client.delete('/api/tasks/1')
    assert response.status_code == 404

def test_delete_task_other_user(auth_client, auth_client2):
    response = auth_client.post('/api/tasks', json={
            'title': 'مهمة اختبار',
            'description': 'وصف',
            'completed': False
    })
    assert response.status_code == 201
    task_id = response.get_json()['task']['id']

    response_2 = auth_client2.delete(f'/api/tasks/{task_id}')
    assert response_2.status_code == 404

def test_create_tasks_more_than_20_in_minute(auth_client):
    for i in range(0, 21):
        response = auth_client.post('/api/tasks', json={
            'title': f' {i}مهمة اختبار',
            'description': 'وصف',
            'completed': False
        })
    assert response.status_code == 429
