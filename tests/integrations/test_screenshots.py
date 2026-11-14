import pytest, random
from pytest import param

standart_payload = {'screenshot_name':'new_screenshot', 'url': 'https://google.com'}
   
@pytest.mark.parametrize('payload', (
    param(standart_payload, id='standart google.com'),
    param(standart_payload | {'delete_after': 61}, id='google.com, no name'),
    param(standart_payload | {'url': 'google.com'}, id='google.com without https'),
    param(standart_payload | {'url': 'https://youtube.com'}, id='another website (youtube.com)'),
    param(standart_payload | {'url': 'youtube.com'}, id='another website (youtube.com) without https')
    ))
async def test_no_error_on_save_screenshot(payload: dict, client, token):
    response = await client.post('/screenshots/new', json=payload, headers={'Authorization': f'Bearer {token}'})
    assert response.status_code == 200

@pytest.mark.parametrize('payload', (
    param(standart_payload | {'screenshot_name': 'a'}, id='too short name'),
    param(standart_payload | {'screenshot_name': str(random.randbytes(51))}, id='too long name'),
    param(standart_payload | {'screenshot_name': '     '}, id='only whitespaces name'),
    param(standart_payload | {'url': ''}, id='empty string on url'),
    param(standart_payload | {'url': '           '}, id='only whitespaces url'),
))
async def test_422_error_on_save_screenshot(payload: dict, client, token):
    response = await client.post('/screenshots/new', json=payload, headers={'Authorization': f'Bearer {token}'})
    assert response.status_code == 422

@pytest.mark.parametrize('payload', (
        param(standart_payload | {'url': 'https://pop0-1mcndjaasdl.com'}, id='Non-existing website'),
        param(standart_payload | {'url': 'pop0-1mcndjaasdl.com'}, id='Non-existing website without https'),
))
async def test_404_error_on_save_screenshot(payload: dict, client, token):
    response = await client.post('/screenshots/new', json=payload, headers={'Authorization': f'Bearer {token}'})
    assert response.status_code == 404
#
#@pytest.mark.token
#def test_token():
#    global token
#    response = client.post('/test_token', headers={'Authorization': f'Bearer {token}'})
#    assert response.status_code == 200
#    assert 'sub' in response.json().keys() and response.json()['sub'] == '1'
#    assert 'exp' in response.json().keys()