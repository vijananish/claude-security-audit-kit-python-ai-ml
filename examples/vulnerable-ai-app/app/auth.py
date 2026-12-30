# INTENTIONALLY VULNERABLE TEST FIXTURE — do not deploy.
import jwt
from fastapi import Header
from app import config


def get_current_user(authorization: str = Header(...)):
    token = authorization.removeprefix("Bearer ")
    return jwt.decode(token, config.JWT_SECRET, options={"verify_signature": False})     # V21
