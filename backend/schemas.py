from typing import List
from typing import Dict
from venv import create
from pydantic import BaseModel,Field
from typing import Optional
import datetime

from sqlalchemy import update

"""USER FORM"""

class CreateUser(BaseModel):
    user_id: int
    first_name: str
    last_name: str
    user_name: str
    amount: int = 0
    channels: int = 0

# class UserUpdate(BaseModel):
#     user_id: int
#     amount: int
#     channels: int

class CreateChannel(BaseModel):
    channel_id: int
    user_id: int
    auto_approve: bool = False
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)
    updated_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)
    invite_link: str

class ChannelUpdate(BaseModel):
    channel_id: int
    auto_approve: bool
    updated_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)

class JoinRequest(BaseModel):
    channel_id: int
    user_ids: List[int]

class Approve(BaseModel):
    channel_id: int
    approve_type: str
    amount: Optional[int]
    start_time: Optional[datetime.datetime]
    end_time: Optional[datetime.datetime]

class ChannelToJoin(BaseModel):
    chat_id: int
    chat_type: str