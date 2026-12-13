"""Unit tests for app/acl/acl_user_auth.py"""

import pytest
from fastapi import HTTPException

from app.acl.acl_user_auth import validate_user_email


def test_acl_valid_gmail_passes_without_exception():
    """
    Given a valid @gmail.com email address
    When validate_user_email is called
    Then no exception is raised
    """
    validate_user_email("alice@gmail.com")


def test_acl_default_user_raises_403():
    """
    Given the reserved identifier 'default_user'
    When validate_user_email is called
    Then an HTTPException with status 403 is raised
    """
    with pytest.raises(HTTPException) as exc_info:
        validate_user_email("default_user")
    assert exc_info.value.status_code == 403
    assert "required" in exc_info.value.detail.lower()


def test_acl_non_gmail_domain_raises_403():
    """
    Given an email address with a domain other than @gmail.com
    When validate_user_email is called
    Then an HTTPException with status 403 is raised
    """
    with pytest.raises(HTTPException) as exc_info:
        validate_user_email("alice@outlook.com")
    assert exc_info.value.status_code == 403
    assert "gmail" in exc_info.value.detail.lower()


def test_acl_company_domain_raises_403():
    """
    Given an email address with a corporate domain
    When validate_user_email is called
    Then an HTTPException with status 403 is raised
    """
    with pytest.raises(HTTPException) as exc_info:
        validate_user_email("alice@company.com")
    assert exc_info.value.status_code == 403


def test_acl_empty_string_raises_403():
    """
    Given an empty string as user_id
    When validate_user_email is called
    Then an HTTPException with status 403 is raised (no @gmail.com suffix)
    """
    with pytest.raises(HTTPException) as exc_info:
        validate_user_email("")
    assert exc_info.value.status_code == 403


def test_acl_gmail_uppercase_raises_403():
    """
    Given an email ending with '@GMAIL.COM' in uppercase
    When validate_user_email is called
    Then it raises a 403 because the endswith check is case-sensitive
    """
    with pytest.raises(HTTPException) as exc_info:
        validate_user_email("alice@GMAIL.COM")
    assert exc_info.value.status_code == 403


def test_acl_subdomain_of_gmail_raises_403():
    """
    Given an email address like 'alice@mail.gmail.com' (ends with 'gmail.com' but not '@gmail.com')
    When validate_user_email is called
    Then an HTTPException with status 403 is raised
    """
    with pytest.raises(HTTPException):
        validate_user_email("alice@mail.gmail.com")
