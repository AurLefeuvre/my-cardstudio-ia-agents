"""Schemas for the Face Image Analysis Agent"""

from typing import Literal, Optional

from pydantic import BaseModel, Field


class FaceImageAnalysis(BaseModel):
    """Result of the face image analysis"""

    have_faceimage: bool = Field(description="Whether a face image was provided")
    gender: Optional[Literal["man", "woman"]] = Field(None, description="Detected gender")
    person_is_alone_in_photo: bool = Field(description="True if only one person face is visible")
    face_visibility: bool = Field(description="True if face is visible in the image")
    is_real_photo: bool = Field(
        description="True for real photographs, false for illustrations/cartoons/drawings"
    )
