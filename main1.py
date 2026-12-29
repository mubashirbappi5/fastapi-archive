
import random

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr



app = FastAPI()







# Pydantic Model
class CustomerUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    age: int | None = None
    city: str | None = None
    country: str | None = None
    is_active: bool | None = None


customers = [
    {
        "id": 1,
        "name": "John Doe",
        "email": "john@example.com",
        "phone": "+8801712345678",
        "age": 25,
        "city": "Dhaka",
        "country": "Bangladesh",
        "is_active": True
    },
    {
        "id": 2,
        "name": "Sarah Ahmed",
        "email": "sarah@example.com",
        "phone": "+8801812345678",
        "age": 28,
        "city": "Sylhet",
        "country": "Bangladesh",
        "is_active": True
    },
    {
        "id": 3,
        "name": "Michael Smith",
        "email": "michael@example.com",
        "phone": "+8801912345678",
        "age": 32,
        "city": "Chittagong",
        "country": "Bangladesh",
        "is_active": False
    },
    {
        "id": 4,
        "name": "Fatima Rahman",
        "email": "fatima@example.com",
        "phone": "+8801612345678",
        "age": 24,
        "city": "Rajshahi",
        "country": "Bangladesh",
        "is_active": True
    },
    {
        "id": 5,
        "name": "David Wilson",
        "email": "david@example.com",
        "phone": "+8801512345678",
        "age": 35,
        "city": "Khulna",
        "country": "Bangladesh",
        "is_active": True
    }
]


@app.get("/")
def root():
    return {"message": "Our FastAPI project"}


# Get all customers
@app.get("/customer")
def get_customer(active: bool | None = None):

    result = []

    for customer in customers:
        if active is not None and customer["is_active"] != active:
            continue

        result.append(customer)

    return result


@app.get("/customer/random")
def random_customer():

    if len(customers) == 0:
        raise HTTPException(
            status_code=404,
            detail="No customer yet"
        )

    return random.choice(customers)


# Get customer by ID
@app.get("/customer/{id}")
def get_customer_details(id: int):

    for customer in customers:
        if customer["id"] == id:
            return customer

    raise HTTPException(
        status_code=404,
        detail="Customer not found"
    )


# Create new customer using Pydantic
@app.post("/make_customer", status_code=201)
def add_customer(customer: CustomerUpdate):


     # Check existing customer by email
    for existing_customer in customers:
        if existing_customer["email"] == customer.email:
            raise HTTPException(
                status_code=409,
                detail="Customer already exists with this email"
            )

        
    new_id = max(c["id"] for c in customers) + 1
    new_customer = {
        "id":  new_id,
        **customer.model_dump()
    }

    customers.append(new_customer)

    return new_customer


@app.patch("/make_customer/{id}")
def update_customer(id: int, changes: CustomerUpdate):

    for customer in customers:
        if customer["id"] == id:

            customer.update(
                changes.model_dump(exclude_unset=True)
            )

            return customer

    raise HTTPException(
        status_code=404,
        detail="Customer not found"
    )




@app.delete("/customer/{id}")
def delete_customer(id:int):
    for customer in customers:
        if customer['id'] == id:
            customers.remove(customer)

            return



