from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json()['ok'] is True


def test_text_to_image():
    response = client.post('/api/text-to-image', data={'prompt': 'test image'})
    assert response.status_code == 200
    data = response.json()
    assert data['type'] == 'image'
    assert data['url'].startswith('/media/')


def test_text_to_video():
    response = client.post('/api/text-to-video', data={'prompt': 'test video'})
    assert response.status_code == 200
    assert response.json()['type'] == 'video'


def test_text_to_voice():
    response = client.post('/api/text-to-voice', data={'text': 'hello'})
    assert response.status_code == 200
    assert response.json()['type'] == 'audio'
