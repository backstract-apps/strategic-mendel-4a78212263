from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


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


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """VXxPcPbt-LDmHrhgSN5yB_UQ7iOFCnVyIku0R6rb0k8="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """VXxPcPbt-LDmHrhgSN5yB_UQ7iOFCnVyIku0R6rb0k8=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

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


async def get_clients(
    request: Request,
    db: Session,
):

    query = db.query(models.Clients)

    clients_all = query.all()
    clients_all = (
        [new_data.to_dict() for new_data in clients_all] if clients_all else clients_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"clients_all": clients_all},
    }
    return res


async def get_devices(
    request: Request,
    db: Session,
):

    query = db.query(models.Devices)

    devices_all = query.all()
    devices_all = (
        [new_data.to_dict() for new_data in devices_all] if devices_all else devices_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"devices_all": devices_all},
    }
    return res


async def get_complaint_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.ComplaintLogs)

    complaint_logs_all = query.all()
    complaint_logs_all = (
        [new_data.to_dict() for new_data in complaint_logs_all]
        if complaint_logs_all
        else complaint_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"complaint_logs_all": complaint_logs_all},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """VXxPcPbt-LDmHrhgSN5yB_UQ7iOFCnVyIku0R6rb0k8="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJuaXRpbmF3YXNydGhpMjdAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiNjE1NjU4NjM4NWUxNGU3Njg2OTEwMzdiNzU4ODg4ODYiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAibml0aW5hd2FzdGhpIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgxNjk1ODM3LCAiZXhwaXJ5X3RpbWUiOiAxNzgxNjk1ODM3ffudbsm9PadoKSSqgR-VrP2QOF7hUBB4zZMhVz1lCR8aZuzVlRM-55y0_6hih96MZYIHWeVhF1lucX4gp5dSaA0",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_17bc478f538d4caca5a9819744e4a5ae",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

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
    db.refresh(new_users)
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
    id: str = raw_data.id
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

        db.refresh(users_edited_record)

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


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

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


async def get_complaint_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ComplaintLogs)
    query = query.filter(and_(models.ComplaintLogs.id == id))

    complaint_logs_one = query.first()

    complaint_logs_one = (
        (
            complaint_logs_one.to_dict()
            if hasattr(complaint_logs_one, "to_dict")
            else vars(complaint_logs_one)
        )
        if complaint_logs_one
        else complaint_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"complaint_logs_one": complaint_logs_one},
    }
    return res


async def post_complaint_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostComplaintLogs,
):
    client_id: Union[int, float] = raw_data.client_id
    description: str = raw_data.description
    technician_notes: str = raw_data.technician_notes
    resolution_status: str = raw_data.resolution_status
    complaint_date_dt: str = convert_to_datetime(raw_data.complaint_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "client_id": client_id,
        "description": description,
        "created_at_dt": created_at_dt,
        "technician_notes": technician_notes,
        "complaint_date_dt": complaint_date_dt,
        "resolution_status": resolution_status,
    }
    new_complaint_logs = models.ComplaintLogs(**record_to_be_added)
    db.add(new_complaint_logs)
    db.commit()
    db.refresh(new_complaint_logs)
    complaint_logs_inserted_record = new_complaint_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"complaint_logs_inserted_record": complaint_logs_inserted_record},
    }
    return res


async def put_complaint_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutComplaintLogsId,
):
    id: str = raw_data.id
    client_id: Union[int, float] = raw_data.client_id
    description: str = raw_data.description
    technician_notes: str = raw_data.technician_notes
    resolution_status: str = raw_data.resolution_status
    complaint_date_dt: str = convert_to_datetime(raw_data.complaint_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ComplaintLogs)
    query = query.filter(and_(models.ComplaintLogs.id == id))
    complaint_logs_edited_record = query.first()

    if complaint_logs_edited_record:
        for key, value in {
            "id": id,
            "client_id": client_id,
            "description": description,
            "created_at_dt": created_at_dt,
            "technician_notes": technician_notes,
            "complaint_date_dt": complaint_date_dt,
            "resolution_status": resolution_status,
        }.items():
            setattr(complaint_logs_edited_record, key, value)

        db.commit()

        db.refresh(complaint_logs_edited_record)

        complaint_logs_edited_record = (
            complaint_logs_edited_record.to_dict()
            if hasattr(complaint_logs_edited_record, "to_dict")
            else vars(complaint_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"complaint_logs_edited_record": complaint_logs_edited_record},
    }
    return res


async def delete_complaint_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ComplaintLogs)
    query = query.filter(and_(models.ComplaintLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        complaint_logs_deleted = record_to_delete.to_dict()
    else:
        complaint_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"complaint_logs_deleted": complaint_logs_deleted},
    }
    return res


async def get_devices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Devices)
    query = query.filter(and_(models.Devices.id == id))

    devices_one = query.first()

    devices_one = (
        (
            devices_one.to_dict()
            if hasattr(devices_one, "to_dict")
            else vars(devices_one)
        )
        if devices_one
        else devices_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"devices_one": devices_one},
    }
    return res


async def post_devices(
    request: Request,
    db: Session,
    raw_data: schemas.PostDevices,
):
    client_id: Union[int, float] = raw_data.client_id
    device_type: str = raw_data.device_type
    brand_model: str = raw_data.brand_model
    device_serial: str = raw_data.device_serial
    admin_username: str = raw_data.admin_username
    admin_password: str = raw_data.admin_password
    ip_address_or_app: str = raw_data.ip_address_or_app
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "client_id": client_id,
        "brand_model": brand_model,
        "device_type": device_type,
        "created_at_dt": created_at_dt,
        "device_serial": device_serial,
        "admin_password": admin_password,
        "admin_username": admin_username,
        "ip_address_or_app": ip_address_or_app,
    }
    new_devices = models.Devices(**record_to_be_added)
    db.add(new_devices)
    db.commit()
    db.refresh(new_devices)
    devices_inserted_record = new_devices.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"devices_inserted_record": devices_inserted_record},
    }
    return res


async def put_devices_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDevicesId,
):
    id: str = raw_data.id
    client_id: Union[int, float] = raw_data.client_id
    device_type: str = raw_data.device_type
    brand_model: str = raw_data.brand_model
    device_serial: str = raw_data.device_serial
    admin_username: str = raw_data.admin_username
    admin_password: str = raw_data.admin_password
    ip_address_or_app: str = raw_data.ip_address_or_app
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Devices)
    query = query.filter(and_(models.Devices.id == id))
    devices_edited_record = query.first()

    if devices_edited_record:
        for key, value in {
            "id": id,
            "client_id": client_id,
            "brand_model": brand_model,
            "device_type": device_type,
            "created_at_dt": created_at_dt,
            "device_serial": device_serial,
            "admin_password": admin_password,
            "admin_username": admin_username,
            "ip_address_or_app": ip_address_or_app,
        }.items():
            setattr(devices_edited_record, key, value)

        db.commit()

        db.refresh(devices_edited_record)

        devices_edited_record = (
            devices_edited_record.to_dict()
            if hasattr(devices_edited_record, "to_dict")
            else vars(devices_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"devices_edited_record": devices_edited_record},
    }
    return res


async def delete_devices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Devices)
    query = query.filter(and_(models.Devices.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        devices_deleted = record_to_delete.to_dict()
    else:
        devices_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"devices_deleted": devices_deleted},
    }
    return res


async def get_clients_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Clients)
    query = query.filter(and_(models.Clients.id == id))

    clients_one = query.first()

    clients_one = (
        (
            clients_one.to_dict()
            if hasattr(clients_one, "to_dict")
            else vars(clients_one)
        )
        if clients_one
        else clients_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"clients_one": clients_one},
    }
    return res


async def post_clients(
    request: Request,
    db: Session,
    raw_data: schemas.PostClients,
):
    client_name: str = raw_data.client_name
    address: str = raw_data.address
    contact_person: str = raw_data.contact_person
    mobile_number: str = raw_data.mobile_number
    site_type: str = raw_data.site_type
    amc_status: str = raw_data.amc_status
    next_service_date: str = convert_to_datetime(raw_data.next_service_date)
    installer_name: str = raw_data.installer_name
    total_amount: float = raw_data.total_amount
    amount_paid: float = raw_data.amount_paid
    balance: float = raw_data.balance
    payment_status: str = raw_data.payment_status
    payment_mode: str = raw_data.payment_mode
    installation_date: str = convert_to_datetime(raw_data.installation_date)
    warranty: str = raw_data.warranty
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "address": address,
        "balance": balance,
        "warranty": warranty,
        "site_type": site_type,
        "amc_status": amc_status,
        "amount_paid": amount_paid,
        "client_name": client_name,
        "payment_mode": payment_mode,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
        "mobile_number": mobile_number,
        "updated_at_dt": updated_at_dt,
        "contact_person": contact_person,
        "installer_name": installer_name,
        "payment_status": payment_status,
        "installation_date": installation_date,
        "next_service_date": next_service_date,
    }
    new_clients = models.Clients(**record_to_be_added)
    db.add(new_clients)
    db.commit()
    db.refresh(new_clients)
    clients_inserted_record = new_clients.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"clients_inserted_record": clients_inserted_record},
    }
    return res


async def put_clients_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutClientsId,
):
    id: str = raw_data.id
    client_name: str = raw_data.client_name
    address: str = raw_data.address
    contact_person: str = raw_data.contact_person
    mobile_number: str = raw_data.mobile_number
    site_type: str = raw_data.site_type
    amc_status: str = raw_data.amc_status
    next_service_date: str = convert_to_datetime(raw_data.next_service_date)
    installer_name: str = raw_data.installer_name
    total_amount: float = raw_data.total_amount
    amount_paid: float = raw_data.amount_paid
    balance: float = raw_data.balance
    payment_status: str = raw_data.payment_status
    payment_mode: str = raw_data.payment_mode
    installation_date: str = convert_to_datetime(raw_data.installation_date)
    warranty: str = raw_data.warranty
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Clients)
    query = query.filter(and_(models.Clients.id == id))
    clients_edited_record = query.first()

    if clients_edited_record:
        for key, value in {
            "id": id,
            "address": address,
            "balance": balance,
            "warranty": warranty,
            "site_type": site_type,
            "amc_status": amc_status,
            "amount_paid": amount_paid,
            "client_name": client_name,
            "payment_mode": payment_mode,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
            "mobile_number": mobile_number,
            "updated_at_dt": updated_at_dt,
            "contact_person": contact_person,
            "installer_name": installer_name,
            "payment_status": payment_status,
            "installation_date": installation_date,
            "next_service_date": next_service_date,
        }.items():
            setattr(clients_edited_record, key, value)

        db.commit()

        db.refresh(clients_edited_record)

        clients_edited_record = (
            clients_edited_record.to_dict()
            if hasattr(clients_edited_record, "to_dict")
            else vars(clients_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"clients_edited_record": clients_edited_record},
    }
    return res


async def delete_clients_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Clients)
    query = query.filter(and_(models.Clients.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        clients_deleted = record_to_delete.to_dict()
    else:
        clients_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"clients_deleted": clients_deleted},
    }
    return res
