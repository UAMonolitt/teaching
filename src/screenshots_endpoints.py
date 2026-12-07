from fastapi import APIRouter, HTTPException, status
from src.schemas import SNewScreenshot, SScreenshots, SScreenshots, SEditScreenshot
from src.functions import save_screenshot, CurrentUser, url_handler
from src.database import Session
from src.models import User, Screenshot
from sqlalchemy import select, update, not_
from sqlalchemy.orm import selectinload

router = APIRouter(prefix='/api/screenshots')

@router.post('/new')
async def save_screenshot_endpoint(screenshot_info: SNewScreenshot, session: Session, user: CurrentUser):
    user_unfetched = await session.execute(select(User).where(User.id==user.id).options(selectinload(User.screenshots)))
    user = user_unfetched.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='User not found!')
    await url_handler(screenshot_info.url)
    screenshot_info.screenshot_name = screenshot_info.screenshot_name if screenshot_info.screenshot_name else f"ScreenshotN{len(user.screenshots)}"
    screenshot_name = screenshot_info.screenshot_name
    bad_characters = "/\*?|'<>:#%&+=@\$!~^{};` " + '"'
    for i in bad_characters:
        screenshot_info.screenshot_name = screenshot_info.screenshot_name.replace(i, "")
    image_url = await save_screenshot(user, screenshot_info)
    screenshot_info.screenshot_name = screenshot_name
    new_screenshot = Screenshot(name=screenshot_info.screenshot_name, image_url=image_url, website_url=screenshot_info.url, user=user)
    print(new_screenshot, "add")
    user.screenshots.append(new_screenshot)
    await session.commit()
    return {'msg': 'success', "screenshot": new_screenshot.to_dict()}


@router.patch('/delete')
async def delete_screenshots(ids: SScreenshots, session: Session, user: CurrentUser):
    print(ids)
    screenshots_to_delete_unfetched = await session.execute(select(Screenshot).where(Screenshot.id.in_(ids.screenshot_ids))) #позже сделать загрузку без атрибута is_deleted, user, user_id
    screenshots_to_delete = screenshots_to_delete_unfetched.scalars().all()
    if len(screenshots_to_delete) < 1:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='No screenshots with such id(s) found!')
    screenshots = [str(screenshot) for screenshot in screenshots_to_delete]
    await session.execute(update(Screenshot).where(Screenshot.id.in_(ids.screenshot_ids), user.id == Screenshot.user_id).values(is_deleted=True))
    await session.commit()
    return {'msg': 'success', 'screenshots deleted': screenshots}

@router.patch('/edit')
async def edit_screenshot(screenshot_info: SEditScreenshot, session: Session, user: CurrentUser):
    screenshot_unfetched = await session.execute(select(Screenshot).where(Screenshot.id == screenshot_info.screenshot_id, Screenshot.user_id == user.id))
    screenshot = screenshot_unfetched.scalar_one_or_none()
    if not screenshot:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='No screenshot with such id found')
    if screenshot_info.is_deleted:
        screenshot.is_deleted = screenshot_info.is_deleted
    if screenshot_info.name:
        screenshot.name = screenshot_info.name
    if screenshot_info.public:
        screenshot.public = screenshot_info.public
    await session.commit()
    return {'msg': f'Successfully changed screenshot with id {screenshot_info.screenshot_id}.', 'detail': screenshot_info.model_dump()}

@router.get('/{screenshot_id}')
async def get_user_screenshot_by_id(screenshot_id: int, session: Session, user: CurrentUser):
    user_id = 1
    unfetched_screenshot = await session.execute(select(Screenshot).where(Screenshot.id == screenshot_id, Screenshot.user_id == user_id, not_(Screenshot.is_deleted))) #Screenshot.user_id == user.id
    screenshot = unfetched_screenshot.scalar_one_or_none()
    if not screenshot:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='No screenshot with such id.')
    return {'msg': 'success', 'screenshot': screenshot}


@router.get('/')
async def get_user_screenshots(session: Session, user: CurrentUser):
    screenshots = [screenshot.to_dict() for screenshot in user.screenshots]
    return {'screenshots': screenshots}