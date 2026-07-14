from pydantic import BaseModel


class LoginRequest(BaseModel):
    username: str
    identification: str
    password: str


class RegisterRequest(BaseModel):
    username: str
    identification: str
    password: str
    email: str


class VerifyCodeRequest(BaseModel):
    code: str


class VerifySmartSchoolRequest(BaseModel):
    idcard: str
    password: str


class RegisterSmartSchoolRequest(BaseModel):
    idcard_identification:  str
    rsa_identification: str
    username: str
    password: str
