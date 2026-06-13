from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ChallanItems(BaseModel):
    challan_id: int
    product_id: Optional[Union[int, float]]=None
    description: str
    hsn_code: Optional[str]=None
    quantity: float
    unit: Optional[str]=None
    weight_kg: Optional[float]=None
    rate: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadChallanItems(BaseModel):
    challan_id: int
    product_id: Optional[Union[int, float]]=None
    description: str
    hsn_code: Optional[str]=None
    quantity: float
    unit: Optional[str]=None
    weight_kg: Optional[float]=None
    rate: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Challans(BaseModel):
    challan_number: str
    customer_id: int
    challan_date: str
    delivery_address: Optional[str]=None
    transport_mode: Optional[str]=None
    vehicle_number: Optional[str]=None
    driver_name: Optional[str]=None
    status: Optional[str]=None
    remarks: Optional[str]=None
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadChallans(BaseModel):
    challan_number: str
    customer_id: int
    challan_date: str
    delivery_address: Optional[str]=None
    transport_mode: Optional[str]=None
    vehicle_number: Optional[str]=None
    driver_name: Optional[str]=None
    status: Optional[str]=None
    remarks: Optional[str]=None
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Customers(BaseModel):
    name: str
    phone: Optional[str]=None
    email: Optional[str]=None
    gstin: Optional[str]=None
    address: Optional[str]=None
    city: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCustomers(BaseModel):
    name: str
    phone: Optional[str]=None
    email: Optional[str]=None
    gstin: Optional[str]=None
    address: Optional[str]=None
    city: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FirmSettings(BaseModel):
    firm_name: str
    address: Optional[str]=None
    city: Optional[str]=None
    state: Optional[str]=None
    pincode: Optional[str]=None
    gstin: Optional[str]=None
    phone: Optional[str]=None
    email: Optional[str]=None
    logo_url: Optional[str]=None
    challan_prefix: Optional[str]=None
    challan_series_start: Optional[Union[int, float]]=None
    financial_year: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadFirmSettings(BaseModel):
    firm_name: str
    address: Optional[str]=None
    city: Optional[str]=None
    state: Optional[str]=None
    pincode: Optional[str]=None
    gstin: Optional[str]=None
    phone: Optional[str]=None
    email: Optional[str]=None
    logo_url: Optional[str]=None
    challan_prefix: Optional[str]=None
    challan_series_start: Optional[Union[int, float]]=None
    financial_year: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Products(BaseModel):
    name: str
    grade: Optional[str]=None
    hsn_code: Optional[str]=None
    default_unit: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProducts(BaseModel):
    name: str
    grade: Optional[str]=None
    hsn_code: Optional[str]=None
    default_unit: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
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



class PostChallanItems(BaseModel):
    challan_id: int = Field(...)
    product_id: Optional[int]=None
    description: str = Field(..., max_length=255)
    hsn_code: Optional[str]=None
    quantity: Any = Field(...)
    unit: Optional[str]=None
    weight_kg: Optional[Any]=None
    rate: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChallanItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    challan_id: Union[int, float] = Field(...)
    product_id: Optional[Union[int, float]]=None
    description: str = Field(..., max_length=255)
    hsn_code: Optional[str]=None
    quantity: Any = Field(...)
    unit: Optional[str]=None
    weight_kg: Optional[Any]=None
    rate: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFirmSettings(BaseModel):
    firm_name: str = Field(..., max_length=255)
    address: Optional[str]=None
    city: Optional[str]=None
    state: Optional[str]=None
    pincode: Optional[str]=None
    gstin: Optional[str]=None
    phone: Optional[str]=None
    email: Optional[str]=None
    logo_url: Optional[str]=None
    challan_prefix: Optional[str]=None
    challan_series_start: Optional[Union[int, float]]=None
    financial_year: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFirmSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    firm_name: str = Field(..., max_length=255)
    address: Optional[str]=None
    city: Optional[str]=None
    state: Optional[str]=None
    pincode: Optional[str]=None
    gstin: Optional[str]=None
    phone: Optional[str]=None
    email: Optional[str]=None
    logo_url: Optional[str]=None
    challan_prefix: Optional[str]=None
    challan_series_start: Optional[Union[int, float]]=None
    financial_year: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCustomers(BaseModel):
    name: str = Field(..., max_length=255)
    phone: Optional[str]=None
    email: Optional[str]=None
    gstin: Optional[str]=None
    address: Optional[str]=None
    city: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCustomersId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    phone: Optional[str]=None
    email: Optional[str]=None
    gstin: Optional[str]=None
    address: Optional[str]=None
    city: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChallans(BaseModel):
    challan_number: str = Field(..., max_length=50)
    customer_id: Union[int, float] = Field(...)
    challan_date: str = Field(..., max_length=100)
    delivery_address: Optional[str]=None
    transport_mode: Optional[str]=None
    vehicle_number: Optional[str]=None
    driver_name: Optional[str]=None
    status: Optional[str]=None
    remarks: Optional[str]=None
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChallansId(BaseModel):
    id: str = Field(..., max_length=100)
    challan_number: str = Field(..., max_length=50)
    customer_id: Union[int, float] = Field(...)
    challan_date: str = Field(..., max_length=100)
    delivery_address: Optional[str]=None
    transport_mode: Optional[str]=None
    vehicle_number: Optional[str]=None
    driver_name: Optional[str]=None
    status: Optional[str]=None
    remarks: Optional[str]=None
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProducts(BaseModel):
    name: str = Field(..., max_length=255)
    grade: Optional[str]=None
    hsn_code: Optional[str]=None
    default_unit: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    grade: Optional[str]=None
    hsn_code: Optional[str]=None
    default_unit: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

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



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetChallanItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_challan_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChallanItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_challan_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFirmSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_firm_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFirmSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_firm_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCustomersIdQueryParams(BaseModel):
    """Query parameter validation for get_customers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCustomersIdQueryParams(BaseModel):
    """Query parameter validation for delete_customers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChallansIdQueryParams(BaseModel):
    """Query parameter validation for get_challans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductsIdQueryParams(BaseModel):
    """Query parameter validation for get_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductsIdQueryParams(BaseModel):
    """Query parameter validation for delete_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChallansIdQueryParams(BaseModel):
    """Query parameter validation for delete_challans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
