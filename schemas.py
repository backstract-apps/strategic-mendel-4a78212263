from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Clients(BaseModel):
    client_name: str
    address: str
    contact_person: Optional[str]=None
    mobile_number: str
    site_type: str
    amc_status: str
    next_service_date: Optional[str]=None
    installer_name: Optional[str]=None
    total_amount: float
    amount_paid: float
    balance: float
    payment_status: str
    payment_mode: Optional[str]=None
    installation_date: Optional[str]=None
    warranty: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadClients(BaseModel):
    client_name: str
    address: str
    contact_person: Optional[str]=None
    mobile_number: str
    site_type: str
    amc_status: str
    next_service_date: Optional[str]=None
    installer_name: Optional[str]=None
    total_amount: float
    amount_paid: float
    balance: float
    payment_status: str
    payment_mode: Optional[str]=None
    installation_date: Optional[str]=None
    warranty: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ComplaintLogs(BaseModel):
    client_id: int
    description: Optional[str]=None
    technician_notes: Optional[str]=None
    resolution_status: str
    complaint_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadComplaintLogs(BaseModel):
    client_id: int
    description: Optional[str]=None
    technician_notes: Optional[str]=None
    resolution_status: str
    complaint_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Devices(BaseModel):
    client_id: int
    device_type: str
    brand_model: Optional[str]=None
    device_serial: Optional[str]=None
    admin_username: Optional[str]=None
    admin_password: Optional[str]=None
    ip_address_or_app: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadDevices(BaseModel):
    client_id: int
    device_type: str
    brand_model: Optional[str]=None
    device_serial: Optional[str]=None
    admin_username: Optional[str]=None
    admin_password: Optional[str]=None
    ip_address_or_app: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostComplaintLogs(BaseModel):
    client_id: int = Field(...)
    description: Optional[str]=None
    technician_notes: Optional[str]=None
    resolution_status: str = Field(..., max_length=20)
    complaint_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutComplaintLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    client_id: int = Field(...)
    description: Optional[str]=None
    technician_notes: Optional[str]=None
    resolution_status: str = Field(..., max_length=20)
    complaint_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDevices(BaseModel):
    client_id: int = Field(...)
    device_type: str = Field(..., max_length=20)
    brand_model: Optional[str]=None
    device_serial: Optional[str]=None
    admin_username: Optional[str]=None
    admin_password: Optional[str]=None
    ip_address_or_app: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDevicesId(BaseModel):
    id: str = Field(..., max_length=100)
    client_id: int = Field(...)
    device_type: str = Field(..., max_length=20)
    brand_model: Optional[str]=None
    device_serial: Optional[str]=None
    admin_username: Optional[str]=None
    admin_password: Optional[str]=None
    ip_address_or_app: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostClients(BaseModel):
    client_name: str = Field(..., max_length=150)
    address: str = Field(..., max_length=100)
    contact_person: Optional[str]=None
    mobile_number: str = Field(..., max_length=20)
    site_type: str = Field(..., max_length=30)
    amc_status: str = Field(..., max_length=20)
    next_service_date: Optional[str]=None
    installer_name: Optional[str]=None
    total_amount: Any = Field(...)
    amount_paid: Any = Field(...)
    balance: Any = Field(...)
    payment_status: str = Field(..., max_length=20)
    payment_mode: Optional[str]=None
    installation_date: Optional[str]=None
    warranty: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutClientsId(BaseModel):
    id: str = Field(..., max_length=100)
    client_name: str = Field(..., max_length=150)
    address: str = Field(..., max_length=100)
    contact_person: Optional[str]=None
    mobile_number: str = Field(..., max_length=20)
    site_type: str = Field(..., max_length=30)
    amc_status: str = Field(..., max_length=20)
    next_service_date: Optional[str]=None
    installer_name: Optional[str]=None
    total_amount: Any = Field(...)
    amount_paid: Any = Field(...)
    balance: Any = Field(...)
    payment_status: str = Field(..., max_length=20)
    payment_mode: Optional[str]=None
    installation_date: Optional[str]=None
    warranty: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetComplaintLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_complaint_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteComplaintLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_complaint_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDevicesIdQueryParams(BaseModel):
    """Query parameter validation for get_devices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDevicesIdQueryParams(BaseModel):
    """Query parameter validation for delete_devices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetClientsIdQueryParams(BaseModel):
    """Query parameter validation for get_clients_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteClientsIdQueryParams(BaseModel):
    """Query parameter validation for delete_clients_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
