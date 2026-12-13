"""ACL for user authentication"""

import logging

from fastapi import HTTPException

logger = logging.getLogger(__name__)


def validate_user_email(user_id: str) -> None:
    """
    Simple ACL to validate user email
    Currently only allows @gmail.com emails
    """
    if user_id == "default_user":
        raise HTTPException(status_code=403, detail="User email is required")

    if not user_id.endswith("@gmail.com"):
        logger.warning(f"Unauthorized email domain attempted: {user_id}")
        raise HTTPException(status_code=403, detail="Access restricted to Gmail accounts")

    logger.info(f"User validated: {user_id}")
