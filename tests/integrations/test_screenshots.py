import pytest, random
from pytest import param

standard_new_screenshot_payload = {'screenshot_name':'new_screenshot', 'url': 'https://google.com'}
standard_edit_screenshot_payload = {"screenshot_id": 1, "is_deleted": False, "name": "New name", "public": False}

@pytest.mark.asyncio
@pytest.mark.integration   
@pytest.mark.parametrize('payload', (
    param(standard_new_screenshot_payload, id='standard google.com'),
    param(standard_new_screenshot_payload | {'delete_after': 61}, id='google.com, no name'),
    param(standard_new_screenshot_payload | {'url': 'google.com'}, id='google.com without https'),
    param(standard_new_screenshot_payload | {'url': 'https://youtube.com'}, id='another website (youtube.com)'),
    param(standard_new_screenshot_payload | {'url': 'youtube.com'}, id='another website (youtube.com) without https')
    ))
async def test_no_error_on_save_screenshot(payload: dict, client, token):
    response = await client.post('/screenshots/new', json=payload, headers={'Authorization': f'Bearer {token}'})
    assert response.status_code == 200


@pytest.mark.asyncio
@pytest.mark.integration
@pytest.mark.parametrize('payload', (
    param(standard_new_screenshot_payload | {'screenshot_name': 'a'}, id='too short name'),
    param(standard_new_screenshot_payload | {'screenshot_name': str(random.randbytes(51))}, id='too long name'),
    param(standard_new_screenshot_payload | {'screenshot_name': '     '}, id='only whitespaces name'),
    param(standard_new_screenshot_payload | {'url': ''}, id='empty string on url'),
    param(standard_new_screenshot_payload | {'url': '           '}, id='only whitespaces url'),
))
async def test_422_error_on_save_screenshot(payload: dict, client, token):
    response = await client.post('/screenshots/new', json=payload, headers={'Authorization': f'Bearer {token}'})
    assert response.status_code == 422


@pytest.mark.asyncio
@pytest.mark.integration
@pytest.mark.parametrize('payload', (
        param(standard_new_screenshot_payload | {'url': 'https://pop0-1mcndjaasdl.com'}, id='Non-existing website'),
        param(standard_new_screenshot_payload | {'url': 'pop0-1mcndjaasdl.com'}, id='Non-existing website without https'),
))
async def test_404_error_on_save_screenshot(payload: dict, client, token):
    response = await client.post('/screenshots/new', json=payload, headers={'Authorization': f'Bearer {token}'})
    assert response.status_code == 404


@pytest.mark.asyncio
@pytest.mark.integration
@pytest.mark.parametrize("ids, payload", (
    pytest.param([1,], standard_new_screenshot_payload, id="Right inputs"),
    pytest.param([1,2], standard_new_screenshot_payload, id="Two times"),
    pytest.param([1,], standard_new_screenshot_payload | {"screenshot_name": None}, id="Empty screenshot name")
))
async def test_no_error_on_delete_screenshots(ids, payload, client, token):
    for i in range(len(ids)):
        await client.post('/screenshots/new', json=payload, headers={'Authorization': f'Bearer {token}'})
    response = await client.patch("/screenshots/delete", json={"screenshot_ids": ids}, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    

@pytest.mark.asyncio
@pytest.mark.integration
@pytest.mark.parametrize("payload, status_code", (
    pytest.param({"screenshot_ids": []}, 422, id="Empty 'screenshot_ids'"),
    pytest.param({}, 422, id="Empty payload"),
    pytest.param({"screenshot_ids": "string"}, 422, id="String instead of int"),
    pytest.param({"screenshot_ids": [999, 888, 1000]}, 400, id="Not-existing ids")
))
async def test_error_on_delete_screenshots(payload, status_code, client, token):
    response = await client.patch("screenshots/delete", json=payload, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == status_code


@pytest.mark.asyncio
@pytest.mark.integration
@pytest.mark.parametrize("payload", (
    pytest.param(standard_edit_screenshot_payload, id="Standard payload (all right)", marks=pytest.mark.smoke),
    pytest.param(standard_edit_screenshot_payload | {"is_deleted": None}, id="No 'is_deleted' param"),
    pytest.param(standard_edit_screenshot_payload | {"name": None}, id="No 'name' param"),
    pytest.param(standard_edit_screenshot_payload | {"public": None}, id="No 'public' param"),
    pytest.param({"screenshot_id": 1}, id="No parameters except id")
))
async def test_no_error_on_edit_screenshots(payload, client, token):
    await client.post("/screenshots/new", json=standard_new_screenshot_payload, headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"})
    response = await client.patch("/screenshots/edit", json=payload, headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"})
    assert response.status_code == 200


@pytest.mark.asyncio
@pytest.mark.integration
@pytest.mark.parametrize("payload, token_to_check, status_code", (
    pytest.param(standard_edit_screenshot_payload | {"screenshot_id": 1000}, "", 400, id="Not-existing id"),
    pytest.param(standard_edit_screenshot_payload | {"screenshot_id": None}, "", 422, id="No 'screenshot_id' param"),
    pytest.param({"screenshot_id": "", "is_deleted": "", "name": 1, "is_deleted": ""}, "", 422, id="Fail input types"),
    pytest.param(standard_edit_screenshot_payload, "fail_token", 401, id="Fail bearer token")
))
async def test_error_on_edit_screenshots(payload, token_to_check, status_code, client, token):
    token_to_check = token_to_check if token_to_check else token
    await client.post("/screenshots/new", json=standard_new_screenshot_payload, headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"})
    response = await client.patch("/screenshots/edit", json=payload, headers={"Content-Type": "application/json", "Authorization": f"Bearer {token_to_check}"})
    assert response.status_code == status_code


@pytest.mark.asyncio
@pytest.mark.integration
async def test_no_error_on_get_user_screenshots_without_screenshots(client, token):
    response = await client.get("/screenshots/", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert len(response.json()["screenshots"]) == 0


@pytest.mark.asyncio
@pytest.mark.integration
@pytest.mark.parametrize("screenshots", (
    pytest.param(1, id="One screenshot"),
    pytest.param(2, id="Two screenshots"),
))
async def test_no_error_on_get_user_screenshots_with_screenshots(screenshots, client, token):
    response = await client.get("/screenshots/", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    for i in range(screenshots):
        await client.post("/screenshots/new", json=standard_new_screenshot_payload, headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"})
    response = await client.get("/screenshots/", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    

@pytest.mark.asyncio
@pytest.mark.integration
@pytest.mark.parametrize("token_to_check, status_code", (
    pytest.param("fail_token", 401, id="Fail token"),
))
async def test_error_on_get_user_screenshots(token_to_check, status_code, client, token):
    token_to_check = token_to_check if token_to_check else token
    await client.post("/screenshots/new", json=standard_new_screenshot_payload, headers={"Content-Type": "application/json", "Authorization": f"Bearer {token_to_check}"})
    response = await client.get("/screenshots/", headers={"Authorization": f"Bearer {token_to_check}"})
    assert response.status_code == status_code