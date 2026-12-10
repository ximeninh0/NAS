import pytest
from pydantic import ValidationError

from app.schemas.user import UserCreate


def test_email_invalido():
    with pytest.raises(ValidationError):
        UserCreate(name="x", email="nao-e-email", password="1")