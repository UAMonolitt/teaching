import pytest

@pytest.mark.integration
@pytest.mark.asyncio
@pytest.mark.parametrize('username, password', (
        pytest.param('test_user', 'test_password', id='Right inputs'),
))
async def test_no_error_login(username, password, client):
     register_info = {'username': 'test_user', 'password': 'test_password'}
     login_info = {'username': username, 'password': password}
     await client.post('/register', json=register_info)
     response = await client.post('/login', json=login_info)
     assert not response.is_error

@pytest.mark.integration
@pytest.mark.asyncio
@pytest.mark.parametrize('username, password', (
        pytest.param('Some', 'wrong_pass', id='Wrong inputs'),
        pytest.param('', 'some_password', id='Empty username'),
        pytest.param('some_username', '', id='Empty password')
))
async def test_fail_login(username, password, client):
    register_info = {'username': 'test_user', 'password': 'test_password'}
    login_info = {'username': username, 'password': password}
    await client.post('/register', json=register_info)
    response = await client.post('/login', json=login_info)
    assert response.is_error

@pytest.mark.integration
@pytest.mark.asyncio
async def test_on_error_on_register(client):
    response = await client.post('/register', json={'username': 'test_user', 'password': 'test_password'})
    assert response.status_code == 200

@pytest.mark.integration
@pytest.mark.asyncio
async def test_user_exists_error_on_register(client):
    for i in range(2):
        response = await client.post('/register', json={'username': 'test_user', 'password': 'test_password'})
    assert response.status_code == 400