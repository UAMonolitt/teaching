import pytest

standard_payload_change_password = {"old_password": "test_password", "new_password": "new_test_password"}
standard_payload_change_settings = {"new_username": "new_test_user", "password": "test_password"}

@pytest.mark.integration
@pytest.mark.asyncio
@pytest.mark.parametrize('username, password', (
        pytest.param('test_user', 'test_password', id='Right inputs'),
))
async def test_no_error_login(username, password, client):
    credentials = {'username': username , 'password': password}
    await client.post('/register', json=credentials)
    response = await client.post('/login', json=credentials)
    assert not response.is_error

@pytest.mark.integration
@pytest.mark.asyncio
@pytest.mark.parametrize('username, password, status_code', (
        pytest.param('Some', 'wrong_pass', 400, id='Wrong inputs'),
        pytest.param('', 'some_password', 422, id='Empty username'),
        pytest.param('some_username', '', 422, id='Empty password')
))
async def test_error_on_login(username, password, status_code, client):
    register_credentials = {"username": "test_user", "password": "test_password"}
    credentials = {'username': username, 'password': password}
    await client.post('/register', json=register_credentials)
    response = await client.post('/login', json=credentials)
    assert response.status_code == status_code

@pytest.mark.integration
@pytest.mark.asyncio
async def test_no_error_on_register(client):
    response = await client.post('/register', json={'username': 'test_user', 'password': 'test_password'})
    assert response.status_code == 200

@pytest.mark.integration
@pytest.mark.asyncio
@pytest.mark.parametrize("n, username, password, status_code", (
    pytest.param(2, "test_user", "test_password", 400, id="User exists error"),
    pytest.param(1, list(range(2)), "test_password", 422, id="Username too short"),
    pytest.param(1, "test_username", list(range(7)), 422, id="Password too short"),
    pytest.param(1, "", "", 422, id="Empty username and password"),
))
async def test_error_on_register(n, username, password, status_code, client):
    for i in range(n):
        response = await client.post('/register', json={'username': username, 'password': password})
    assert response.status_code == status_code

@pytest.mark.integration
@pytest.mark.asyncio
async def test_no_error_on_user_change_password(client, token):
    response = await client.patch("/account/change-password", json=standard_payload_change_password, headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"})
    assert response.status_code == 200

@pytest.mark.integration
@pytest.mark.asyncio
@pytest.mark.parametrize("payload, token_to_check, status_code",  (
    pytest.param(standard_payload_change_password | {"old_password": "wrong_old_password"}, "", 400, id="Wrong old password"),
    pytest.param(standard_payload_change_password | {"new_password": "test_password"}, "", 400, id="Old password is the same as new password"),
    pytest.param(standard_payload_change_password | {"old_password": ""}, "", 422, id="Too short old password"),
    pytest.param(standard_payload_change_password | {"old_password": list(range(130))}, "", 422, id="Too long old password"),
    pytest.param(standard_payload_change_password | {"new_password": list(range(130))}, "", 422, id="Too long new password"),
    pytest.param(standard_payload_change_password | {"new_password": ""}, "", 422, id="Too short new password"),
    pytest.param(standard_payload_change_password, "wrong_token", 401, id="Wrong bearer token")
))
async def test_error_on_user_change_password(payload, token_to_check, status_code, client, token):
    token_to_check = token if not token_to_check else token_to_check
    response = await client.patch("/account/change-password", json=payload, headers={"Content-Type": "application/json", "Authorization": f"Bearer {token_to_check}"})
    assert response.status_code == status_code

async def test_no_error_on_delete_account(client, token):
    response = await client.patch("/account/delete", json={"password": "test_password"}, headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"})
    assert response.status_code == 200

@pytest.mark.asyncio
@pytest.mark.integration
@pytest.mark.parametrize("password, token_to_check, status_code", (
    pytest.param("wrong_password", "", 400, id="Wrong password"),
    pytest.param("", "", 422, id="Too short password"),
    pytest.param(list(range(130)), "", 422, id="Too long password"),
    pytest.param("test_password", "wrong_token", 401, id="Wrong token")
))
async def test_error_on_delete_account(password, token_to_check, status_code, client, token):
    token_to_check = token_to_check if token_to_check else token    
    response = await client.patch("/account/delete", json={"password": password}, headers={"Content-Type": "application/json", "Authorization": f"Bearer {token_to_check}"})
    assert response.status_code == status_code

@pytest.mark.asyncio
@pytest.mark.integration
@pytest.mark.parametrize("payload", (
    pytest.param(standard_payload_change_settings, id="All right"),
    pytest.param(standard_payload_change_settings | {"new_username": None}, id="No new username")
))
async def test_no_error_on_change_settings(payload, client, token):
    response = await client.patch("/account/settings", json=payload, headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"})
    assert response.status_code == 200

@pytest.mark.asyncio
@pytest.mark.integration
@pytest.mark.parametrize("payload, token_to_check, status_code", (
    pytest.param(standard_payload_change_settings, "wrong_token", 401, id="Wrong token"),
    pytest.param(standard_payload_change_password | {"password": "Wrong password"}, "", 400, id="Wrong password"),
    pytest.param(standard_payload_change_settings | {"password": ""}, "", 422, id="Password too short"),
    pytest.param(standard_payload_change_settings | {"password": list(range(130))}, "", 422, id="Password to long"),
    pytest.param(standard_payload_change_settings | {"new_username": "1"}, "", 422, id="New username too short"),
    pytest.param(standard_payload_change_settings | {"new_username": list(range(65))}, "", 422, id="New username too long"),
    pytest.param("", "", 422, id="Empty payload")
))
async def test_error_on_change_settings(payload, token_to_check, status_code, client, token):
    token_to_check = token_to_check if token_to_check else token
    response = await client.patch("/account/settings", json=payload, headers={"Content-Type": "application/json", "Authorization": f"Bearer {token_to_check}"})
    assert response.status_code == status_code

@pytest.mark.asyncio
@pytest.mark.integration
@pytest.mark.parametrize("token_to_check, status_code", (
    pytest.param("", 200 ,id="Normal token"),
    pytest.param("wrong_token", 401, id="Wrong token")
))
async def test_check_token(token_to_check, status_code, client, token):
    token_to_check = token_to_check if token_to_check else token
    response = await client.get("/check-token", headers={"Authorization": f"Bearer {token_to_check}"})
    assert response.status_code == status_code