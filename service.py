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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJwYXJzaHZtZXRhbHN5bmRpY2F0ZUBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICI5NTlkZDA3M2M5OTQ0N2M0OTliODIzM2EzNmFmNzNmOCIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJQYXJzaHYgTWV0YWwgU3luZGljYXRlIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgxOTg0MzUyLCAiZXhwaXJ5X3RpbWUiOiAxNzgxOTg0MzUyfcwlIksIRX7wY5MnssfEOE-nvO1eG9OS0T6x6JvZeMfDrNFpbH0CCGKXYCAwxujsMZlP2YWHGI3p64vJ1k5dCgo",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_f3a1a5c158d2424ba7dbfba093689199",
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

    secret_key = """7MlH12riofwZAJ8bytnJSAM0iZmqbJJ3AW_qGFdMGEg="""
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


async def get_challan_items(
    request: Request,
    db: Session,
):

    query = db.query(models.ChallanItems)

    challan_items_all = query.all()
    challan_items_all = (
        [new_data.to_dict() for new_data in challan_items_all]
        if challan_items_all
        else challan_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challan_items_all": challan_items_all},
    }
    return res


async def get_challan_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChallanItems)
    query = query.filter(and_(models.ChallanItems.id == id))

    challan_items_one = query.first()

    challan_items_one = (
        (
            challan_items_one.to_dict()
            if hasattr(challan_items_one, "to_dict")
            else vars(challan_items_one)
        )
        if challan_items_one
        else challan_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challan_items_one": challan_items_one},
    }
    return res


async def post_challan_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostChallanItems,
):
    challan_id: Union[int, float] = raw_data.challan_id
    product_id: Union[int, float] = raw_data.product_id
    description: str = raw_data.description
    hsn_code: str = raw_data.hsn_code
    quantity: float = raw_data.quantity
    unit: str = raw_data.unit
    weight_kg: float = raw_data.weight_kg
    rate: float = raw_data.rate
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "rate": rate,
        "unit": unit,
        "hsn_code": hsn_code,
        "quantity": quantity,
        "weight_kg": weight_kg,
        "challan_id": challan_id,
        "product_id": product_id,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_challan_items = models.ChallanItems(**record_to_be_added)
    db.add(new_challan_items)
    db.commit()
    db.refresh(new_challan_items)
    challan_items_inserted_record = new_challan_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challan_items_inserted_record": challan_items_inserted_record},
    }
    return res


async def put_challan_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChallanItemsId,
):
    id: str = raw_data.id
    challan_id: Union[int, float] = raw_data.challan_id
    product_id: Union[int, float] = raw_data.product_id
    description: str = raw_data.description
    hsn_code: str = raw_data.hsn_code
    quantity: float = raw_data.quantity
    unit: str = raw_data.unit
    weight_kg: float = raw_data.weight_kg
    rate: float = raw_data.rate
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ChallanItems)
    query = query.filter(and_(models.ChallanItems.id == id))
    challan_items_edited_record = query.first()

    if challan_items_edited_record:
        for key, value in {
            "id": id,
            "rate": rate,
            "unit": unit,
            "hsn_code": hsn_code,
            "quantity": quantity,
            "weight_kg": weight_kg,
            "challan_id": challan_id,
            "product_id": product_id,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(challan_items_edited_record, key, value)

        db.commit()

        db.refresh(challan_items_edited_record)

        challan_items_edited_record = (
            challan_items_edited_record.to_dict()
            if hasattr(challan_items_edited_record, "to_dict")
            else vars(challan_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challan_items_edited_record": challan_items_edited_record},
    }
    return res


async def delete_challan_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChallanItems)
    query = query.filter(and_(models.ChallanItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        challan_items_deleted = record_to_delete.to_dict()
    else:
        challan_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challan_items_deleted": challan_items_deleted},
    }
    return res


async def get_firm_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.FirmSettings)

    firm_settings_all = query.all()
    firm_settings_all = (
        [new_data.to_dict() for new_data in firm_settings_all]
        if firm_settings_all
        else firm_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"firm_settings_all": firm_settings_all},
    }
    return res


async def get_firm_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FirmSettings)
    query = query.filter(and_(models.FirmSettings.id == id))

    firm_settings_one = query.first()

    firm_settings_one = (
        (
            firm_settings_one.to_dict()
            if hasattr(firm_settings_one, "to_dict")
            else vars(firm_settings_one)
        )
        if firm_settings_one
        else firm_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"firm_settings_one": firm_settings_one},
    }
    return res


async def get_products(
    request: Request,
    db: Session,
):

    query = db.query(models.Products)

    products_all = query.all()
    products_all = (
        [new_data.to_dict() for new_data in products_all]
        if products_all
        else products_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_all": products_all},
    }
    return res


async def post_firm_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostFirmSettings,
):
    firm_name: str = raw_data.firm_name
    address: str = raw_data.address
    city: str = raw_data.city
    state: str = raw_data.state
    pincode: str = raw_data.pincode
    gstin: str = raw_data.gstin
    phone: str = raw_data.phone
    email: str = raw_data.email
    logo_url: str = raw_data.logo_url
    challan_prefix: str = raw_data.challan_prefix
    challan_series_start: Union[int, float] = raw_data.challan_series_start
    financial_year: str = raw_data.financial_year
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "city": city,
        "email": email,
        "gstin": gstin,
        "phone": phone,
        "state": state,
        "address": address,
        "pincode": pincode,
        "logo_url": logo_url,
        "firm_name": firm_name,
        "updated_at_dt": updated_at_dt,
        "challan_prefix": challan_prefix,
        "financial_year": financial_year,
        "challan_series_start": challan_series_start,
    }
    new_firm_settings = models.FirmSettings(**record_to_be_added)
    db.add(new_firm_settings)
    db.commit()
    db.refresh(new_firm_settings)
    firm_settings_inserted_record = new_firm_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"firm_settings_inserted_record": firm_settings_inserted_record},
    }
    return res


async def put_firm_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFirmSettingsId,
):
    id: str = raw_data.id
    firm_name: str = raw_data.firm_name
    address: str = raw_data.address
    city: str = raw_data.city
    state: str = raw_data.state
    pincode: str = raw_data.pincode
    gstin: str = raw_data.gstin
    phone: str = raw_data.phone
    email: str = raw_data.email
    logo_url: str = raw_data.logo_url
    challan_prefix: str = raw_data.challan_prefix
    challan_series_start: Union[int, float] = raw_data.challan_series_start
    financial_year: str = raw_data.financial_year
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.FirmSettings)
    query = query.filter(and_(models.FirmSettings.id == id))
    firm_settings_edited_record = query.first()

    if firm_settings_edited_record:
        for key, value in {
            "id": id,
            "city": city,
            "email": email,
            "gstin": gstin,
            "phone": phone,
            "state": state,
            "address": address,
            "pincode": pincode,
            "logo_url": logo_url,
            "firm_name": firm_name,
            "updated_at_dt": updated_at_dt,
            "challan_prefix": challan_prefix,
            "financial_year": financial_year,
            "challan_series_start": challan_series_start,
        }.items():
            setattr(firm_settings_edited_record, key, value)

        db.commit()

        db.refresh(firm_settings_edited_record)

        firm_settings_edited_record = (
            firm_settings_edited_record.to_dict()
            if hasattr(firm_settings_edited_record, "to_dict")
            else vars(firm_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"firm_settings_edited_record": firm_settings_edited_record},
    }
    return res


async def delete_firm_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FirmSettings)
    query = query.filter(and_(models.FirmSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        firm_settings_deleted = record_to_delete.to_dict()
    else:
        firm_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"firm_settings_deleted": firm_settings_deleted},
    }
    return res


async def get_customers(
    request: Request,
    db: Session,
):

    query = db.query(models.Customers)

    customers_all = query.all()
    customers_all = (
        [new_data.to_dict() for new_data in customers_all]
        if customers_all
        else customers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_all": customers_all},
    }
    return res


async def get_challans(
    request: Request,
    db: Session,
):

    query = db.query(models.Challans)

    challans_all = query.all()
    challans_all = (
        [new_data.to_dict() for new_data in challans_all]
        if challans_all
        else challans_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challans_all": challans_all},
    }
    return res


async def get_customers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))

    customers_one = query.first()

    customers_one = (
        (
            customers_one.to_dict()
            if hasattr(customers_one, "to_dict")
            else vars(customers_one)
        )
        if customers_one
        else customers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_one": customers_one},
    }
    return res


async def post_customers(
    request: Request,
    db: Session,
    raw_data: schemas.PostCustomers,
):
    name: str = raw_data.name
    phone: str = raw_data.phone
    email: str = raw_data.email
    gstin: str = raw_data.gstin
    address: str = raw_data.address
    city: str = raw_data.city
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "city": city,
        "name": name,
        "email": email,
        "gstin": gstin,
        "phone": phone,
        "address": address,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_customers = models.Customers(**record_to_be_added)
    db.add(new_customers)
    db.commit()
    db.refresh(new_customers)
    customers_inserted_record = new_customers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_inserted_record": customers_inserted_record},
    }
    return res


async def put_customers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCustomersId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    phone: str = raw_data.phone
    email: str = raw_data.email
    gstin: str = raw_data.gstin
    address: str = raw_data.address
    city: str = raw_data.city
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))
    customers_edited_record = query.first()

    if customers_edited_record:
        for key, value in {
            "id": id,
            "city": city,
            "name": name,
            "email": email,
            "gstin": gstin,
            "phone": phone,
            "address": address,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(customers_edited_record, key, value)

        db.commit()

        db.refresh(customers_edited_record)

        customers_edited_record = (
            customers_edited_record.to_dict()
            if hasattr(customers_edited_record, "to_dict")
            else vars(customers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_edited_record": customers_edited_record},
    }
    return res


async def delete_customers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        customers_deleted = record_to_delete.to_dict()
    else:
        customers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_deleted": customers_deleted},
    }
    return res


async def get_challans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Challans)
    query = query.filter(and_(models.Challans.id == id))

    challans_one = query.first()

    challans_one = (
        (
            challans_one.to_dict()
            if hasattr(challans_one, "to_dict")
            else vars(challans_one)
        )
        if challans_one
        else challans_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challans_one": challans_one},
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


async def post_challans(
    request: Request,
    db: Session,
    raw_data: schemas.PostChallans,
):
    challan_number: str = raw_data.challan_number
    customer_id: Union[int, float] = raw_data.customer_id
    challan_date: str = convert_to_datetime(raw_data.challan_date)
    delivery_address: str = raw_data.delivery_address
    transport_mode: str = raw_data.transport_mode
    vehicle_number: str = raw_data.vehicle_number
    driver_name: str = raw_data.driver_name
    status: str = raw_data.status
    remarks: str = raw_data.remarks
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "remarks": remarks,
        "created_by": created_by,
        "customer_id": customer_id,
        "driver_name": driver_name,
        "challan_date": challan_date,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "challan_number": challan_number,
        "transport_mode": transport_mode,
        "vehicle_number": vehicle_number,
        "delivery_address": delivery_address,
    }
    new_challans = models.Challans(**record_to_be_added)
    db.add(new_challans)
    db.commit()
    db.refresh(new_challans)
    challans_inserted_record = new_challans.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challans_inserted_record": challans_inserted_record},
    }
    return res


async def put_challans_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChallansId,
):
    id: str = raw_data.id
    challan_number: str = raw_data.challan_number
    customer_id: Union[int, float] = raw_data.customer_id
    challan_date: str = convert_to_datetime(raw_data.challan_date)
    delivery_address: str = raw_data.delivery_address
    transport_mode: str = raw_data.transport_mode
    vehicle_number: str = raw_data.vehicle_number
    driver_name: str = raw_data.driver_name
    status: str = raw_data.status
    remarks: str = raw_data.remarks
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Challans)
    query = query.filter(and_(models.Challans.id == id))
    challans_edited_record = query.first()

    if challans_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "remarks": remarks,
            "created_by": created_by,
            "customer_id": customer_id,
            "driver_name": driver_name,
            "challan_date": challan_date,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "challan_number": challan_number,
            "transport_mode": transport_mode,
            "vehicle_number": vehicle_number,
            "delivery_address": delivery_address,
        }.items():
            setattr(challans_edited_record, key, value)

        db.commit()

        db.refresh(challans_edited_record)

        challans_edited_record = (
            challans_edited_record.to_dict()
            if hasattr(challans_edited_record, "to_dict")
            else vars(challans_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challans_edited_record": challans_edited_record},
    }
    return res


async def get_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    products_one = query.first()

    products_one = (
        (
            products_one.to_dict()
            if hasattr(products_one, "to_dict")
            else vars(products_one)
        )
        if products_one
        else products_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_one": products_one},
    }
    return res


async def post_products(
    request: Request,
    db: Session,
    raw_data: schemas.PostProducts,
):
    name: str = raw_data.name
    grade: str = raw_data.grade
    hsn_code: str = raw_data.hsn_code
    default_unit: str = raw_data.default_unit
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "grade": grade,
        "hsn_code": hsn_code,
        "is_active": is_active,
        "default_unit": default_unit,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_products = models.Products(**record_to_be_added)
    db.add(new_products)
    db.commit()
    db.refresh(new_products)
    products_inserted_record = new_products.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_inserted_record": products_inserted_record},
    }
    return res


async def put_products_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    grade: str = raw_data.grade
    hsn_code: str = raw_data.hsn_code
    default_unit: str = raw_data.default_unit
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))
    products_edited_record = query.first()

    if products_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "grade": grade,
            "hsn_code": hsn_code,
            "is_active": is_active,
            "default_unit": default_unit,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(products_edited_record, key, value)

        db.commit()

        db.refresh(products_edited_record)

        products_edited_record = (
            products_edited_record.to_dict()
            if hasattr(products_edited_record, "to_dict")
            else vars(products_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_edited_record": products_edited_record},
    }
    return res


async def delete_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        products_deleted = record_to_delete.to_dict()
    else:
        products_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_deleted": products_deleted},
    }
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

    secret_key = """7MlH12riofwZAJ8bytnJSAM0iZmqbJJ3AW_qGFdMGEg="""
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


async def delete_challans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Challans)
    query = query.filter(and_(models.Challans.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        challans_deleted = record_to_delete.to_dict()
    else:
        challans_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challans_deleted": challans_deleted},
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
            """7MlH12riofwZAJ8bytnJSAM0iZmqbJJ3AW_qGFdMGEg=""",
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
