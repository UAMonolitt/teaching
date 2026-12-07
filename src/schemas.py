from pydantic import BaseModel as Base
from pydantic import Field, ConfigDict

class BaseModel(Base):
    model_config = ConfigDict(str_strip_whitespace=True)

class SRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    password: str = Field(..., min_length=8, max_length=128)

class SLogin(SRegister):
    username: str = Field(..., min_length=1, max_length=64)
    password: str = Field(..., min_length=1, max_length=128)

class SNewScreenshot(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    url: str = Field(..., min_length=1, max_length=128)
    screenshot_name: str | None = Field(None, min_length=2, max_length=50)

class SScreenshots(BaseModel):
    screenshot_ids: list[int] = Field(..., min_length=1)

class SAccountSettings(BaseModel):
    new_username: str | None = Field(None, min_length=2, max_length=64)
    password: str = Field(..., min_length=1, max_length=128)

class SNewPassword(BaseModel):
    old_password: str = Field(..., min_length=1, max_length=128)
    new_password: str = Field(..., min_length=8, max_length=128)

class SDeleteAccount(BaseModel):
    password: str = Field(..., min_length=1, max_length=128)

class SEditScreenshot(BaseModel):
    screenshot_id: int
    is_deleted: bool | None = None
    name: str | None = None
    public: bool | None = None