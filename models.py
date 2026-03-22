from pydantic import BaseModel, Field, EmailStr, field_validator

# Задание 3.1
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    age: int | None = Field(None, gt=0)
    is_subscribed: bool = False

# Задание 3.2
class Product(BaseModel):
    product_id: int
    name: str
    category: str
    price: float

# Задание 5.5
class CommonHeaders(BaseModel):
    user_agent: str = Field(..., description="User-Agent заголовок")
    accept_language: str = Field(..., description="Accept-Language заголовок")
    
    @field_validator('accept_language')
    @classmethod
    def validate_accept_language(cls, v: str) -> str:
        if not v or len(v.strip()) == 0:
            raise ValueError('Accept-Language cannot be empty')
        return v