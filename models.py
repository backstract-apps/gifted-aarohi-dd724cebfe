from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class ChallanItems(Base):
    __tablename__ = "challan_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    challan_id = Column(Integer)
    product_id = Column(Integer, nullable=True)
    description = Column(String)
    hsn_code = Column(String, nullable=True)
    quantity = Column(Float)
    unit = Column(String, nullable=True)
    weight_kg = Column(Float, nullable=True)
    rate = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Challans(Base):
    __tablename__ = "challans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    challan_number = Column(String)
    customer_id = Column(Integer)
    challan_date = Column(String)
    delivery_address = Column(String, nullable=True)
    transport_mode = Column(String, nullable=True)
    vehicle_number = Column(String, nullable=True)
    driver_name = Column(String, nullable=True)
    status = Column(String, nullable=True)
    remarks = Column(String, nullable=True)
    created_by = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Customers(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    phone = Column(String, nullable=True)
    email = Column(String, nullable=True)
    gstin = Column(String, nullable=True)
    address = Column(String, nullable=True)
    city = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FirmSettings(Base):
    __tablename__ = "firm_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    firm_name = Column(String)
    address = Column(String, nullable=True)
    city = Column(String, nullable=True)
    state = Column(String, nullable=True)
    pincode = Column(String, nullable=True)
    gstin = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    email = Column(String, nullable=True)
    logo_url = Column(String, nullable=True)
    challan_prefix = Column(String, nullable=True)
    challan_series_start = Column(Integer, nullable=True)
    financial_year = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Products(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    grade = Column(String, nullable=True)
    hsn_code = Column(String, nullable=True)
    default_unit = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


