from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import random
import asyncio
from pathlib import Path


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


async def get_stories(request: Request, db: Session):

    query = db.query(models.Stories)

    stories_all = query.all()
    stories_all = (
        [new_data.to_dict() for new_data in stories_all] if stories_all else stories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_all": stories_all},
    }
    return res


async def get_stories_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Stories)
    query = query.filter(and_(models.Stories.id == id))

    stories_one = query.first()

    stories_one = (
        (
            stories_one.to_dict()
            if hasattr(stories_one, "to_dict")
            else vars(stories_one)
        )
        if stories_one
        else stories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_one": stories_one},
    }
    return res


async def post_stories(
    request: Request,
    db: Session,
    raw_data: schemas.PostStories,
):
    user_id: Union[int, float] = raw_data.user_id
    voice_id: Union[int, float] = raw_data.voice_id
    content_text: str = raw_data.content_text
    audio_url: str = raw_data.audio_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "voice_id": voice_id,
        "audio_url": audio_url,
        "content_text": content_text,
        "created_at_dt": created_at_dt,
    }
    new_stories = models.Stories(**record_to_be_added)
    db.add(new_stories)
    db.commit()
    # db.refresh(new_stories)
    stories_inserted_record = new_stories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_inserted_record": stories_inserted_record},
    }
    return res


async def get_users(request: Request, db: Session):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    # db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        # db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_voices(request: Request, db: Session):

    query = db.query(models.Voices)

    voices_all = query.all()
    voices_all = (
        [new_data.to_dict() for new_data in voices_all] if voices_all else voices_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voices_all": voices_all},
    }
    return res


async def get_voices_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Voices)
    query = query.filter(and_(models.Voices.id == id))

    voices_one = query.first()

    voices_one = (
        (voices_one.to_dict() if hasattr(voices_one, "to_dict") else vars(voices_one))
        if voices_one
        else voices_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voices_one": voices_one},
    }
    return res


async def post_voices(
    request: Request,
    db: Session,
    raw_data: schemas.PostVoices,
):
    name: str = raw_data.name
    provider_voice_id: str = raw_data.provider_voice_id
    preview_url: str = raw_data.preview_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "preview_url": preview_url,
        "created_at_dt": created_at_dt,
        "provider_voice_id": provider_voice_id,
    }
    new_voices = models.Voices(**record_to_be_added)
    db.add(new_voices)
    db.commit()
    # db.refresh(new_voices)
    voices_inserted_record = new_voices.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voices_inserted_record": voices_inserted_record},
    }
    return res


async def get_profiles(request: Request, db: Session):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    child_name: str = raw_data.child_name
    favorite_theme: str = raw_data.favorite_theme
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "child_name": child_name,
        "created_at_dt": created_at_dt,
        "favorite_theme": favorite_theme,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    # db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    child_name: str = raw_data.child_name
    favorite_theme: str = raw_data.favorite_theme
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "child_name": child_name,
            "created_at_dt": created_at_dt,
            "favorite_theme": favorite_theme,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        # db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def put_voices_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVoicesId,
):
    id: Union[int, float] = raw_data.id
    name: str = raw_data.name
    provider_voice_id: str = raw_data.provider_voice_id
    preview_url: str = raw_data.preview_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Voices)
    query = query.filter(and_(models.Voices.id == id))
    voices_edited_record = query.first()

    if voices_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "preview_url": preview_url,
            "created_at_dt": created_at_dt,
            "provider_voice_id": provider_voice_id,
        }.items():
            setattr(voices_edited_record, key, value)

        db.commit()

        # db.refresh(voices_edited_record)

        voices_edited_record = (
            voices_edited_record.to_dict()
            if hasattr(voices_edited_record, "to_dict")
            else vars(voices_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voices_edited_record": voices_edited_record},
    }
    return res


async def delete_voices_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Voices)
    query = query.filter(and_(models.Voices.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        voices_deleted = record_to_delete.to_dict()
    else:
        voices_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voices_deleted": voices_deleted},
    }
    return res


async def delete_profiles_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def put_stories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStoriesId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    voice_id: Union[int, float] = raw_data.voice_id
    content_text: str = raw_data.content_text
    audio_url: str = raw_data.audio_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Stories)
    query = query.filter(and_(models.Stories.id == id))
    stories_edited_record = query.first()

    if stories_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "voice_id": voice_id,
            "audio_url": audio_url,
            "content_text": content_text,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(stories_edited_record, key, value)

        db.commit()

        # db.refresh(stories_edited_record)

        stories_edited_record = (
            stories_edited_record.to_dict()
            if hasattr(stories_edited_record, "to_dict")
            else vars(stories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_edited_record": stories_edited_record},
    }
    return res


async def delete_stories_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Stories)
    query = query.filter(and_(models.Stories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stories_deleted = record_to_delete.to_dict()
    else:
        stories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_deleted": stories_deleted},
    }
    return res
