"""Schemas for Card Modification System"""

from typing import Optional

from pydantic import BaseModel, Field


class CustomElementAgentResponse(BaseModel):
    """Custom element to add to a card"""

    elementName: str = Field(description="Name of the custom element id_custom_element")
    position: str = Field(
        description="Position of the custom element (title-left, title-right, family-left, family-right, bottom-left, bottom-right, bottom-middle, description-middle)"
    )
    scale: float = Field(default=1.0, description="Scale of the custom element")
    overlayText: Optional[str] = Field(default=None, description="Text of the overlay text")
    overlayBold: bool = Field(default=False, description="Bold text of the overlay text")
    hueShift: Optional[int] = Field(default=None, description="Hue shift of the custom element")
    xOffsetcustomElement: int = Field(default=0, description="X offset from the base position")
    yOffsetcustomElement: int = Field(default=0, description="Y offset from the base position")


class CardFamilyFormattingAgentResponse(BaseModel):
    """Card family formatting"""

    text: str = Field(description="Text to highlight")
    bold: bool = Field(default=False, description="Bold text")
    italic: bool = Field(default=False, description="Italic text")
    color: str = Field(description="Hexadecimal color")


class DescriptionFormattingAgentResponse(BaseModel):
    """Description formatting"""

    text: str = Field(description="Text to highlight")
    bold: bool = Field(default=False, description="Bold text")
    italic: bool = Field(default=False, description="Italic text")
    color: str = Field(description="Hexadecimal color")


class CardMetadataModificationAgentResponse(BaseModel):
    """Modified card metadata"""

    title: Optional[str] = Field(default=None, description="Modified title")
    description: Optional[str] = Field(default=None, description="Modified description")
    cardFamily: Optional[str] = Field(default=None, description="Modified family name")
    titleColor: Optional[str] = Field(default=None, description="Modified title color")
    textColor: Optional[str] = Field(default=None, description="Modified text color")
    cardFamilyColor: Optional[str] = Field(default=None, description="Modified family color")
    titleX: Optional[int] = Field(default=None, description="Modified title x position")
    descriptionY: Optional[int] = Field(default=None, description="Modified description y position")
    cardFamilyX: Optional[int] = Field(default=None, description="Modified family x position")
    hueShift: Optional[int] = Field(default=None, description="Modified hue shift")
    customElements: Optional[list[CustomElementAgentResponse]] = Field(
        default=None, description="Modified custom elements"
    )
    cardFamilyFormatting: Optional[list[CardFamilyFormattingAgentResponse]] = Field(
        default=None, description="Modified card family formatting"
    )
    descriptionFormatting: Optional[list[DescriptionFormattingAgentResponse]] = Field(
        default=None, description="Modified description formatting"
    )


class CardModificationResponse(BaseModel):
    """Complete output from Card Modification Agent"""

    response: str = Field(
        description="Natural language response explaining the modifications to the user"
    )
    card_metadata_modified: Optional[CardMetadataModificationAgentResponse] = Field(
        default=None, description="Modified card metadata fields (only fields that changed)"
    )


class CustomElementOutputAPI(BaseModel):
    """Custom element to add to a card"""

    elementName: str = Field(
        default=None, description="Name of the custom element id_custom_element"
    )
    position: str = Field(
        description="Position of the custom element (title-left, title-right, family-left, family-right, bottom-left, bottom-right, bottom-middle, description-middle)"
    )
    scale: float = Field(default=1.0, description="Scale of the custom element")
    overlayColor: Optional[str] = Field(default=None, description="Color of the overlay text")
    overlayText: Optional[str] = Field(default=None, description="Text of the overlay text")
    overlayBold: Optional[bool] = Field(default=False, description="Bold text of the overlay text")
    hueShift: Optional[int] = Field(default=None, description="Hue shift of the custom element")
    x: int = Field(default=None, description="X position of the custom element")
    y: int = Field(default=None, description="Y position of the custom element")
    id: str = Field(default=None, description="ID of the custom element")
    opacity: int = Field(default=None, description="Opacity of the custom element")
    type: str = Field(default=None, description="Type of the custom element")
    hueShift: int = Field(default=None, description="Hue shift of the custom element")
    scale: float = Field(default=None, description="Scale of the custom element")
    category: str = Field(default=None, description="Category of the custom element")
    overlaySize: int = Field(default=None, description="Size of the overlay text")
    overlayColor: str = Field(default=None, description="Color of the overlay text")
    saturationScale: float = Field(
        default=None, description="Saturation scale of the custom element"
    )
    src: str = Field(default=None, description="Source path of the custom element")
    xOffsetcustomElement: int = Field(default=0, description="X offset from the base position")
    yOffsetcustomElement: int = Field(default=0, description="Y offset from the base position")


class CardFamilyFormattingOutputAPI(BaseModel):
    """Card family formatting"""

    text: str = Field(description="Text to highlight")
    bold: bool = Field(default=False, description="Bold text")
    italic: bool = Field(default=False, description="Italic text")
    color: str = Field(description="Hexadecimal color")
    wordIndex: int = Field(default=None, description="Index of the word to highlight")


class DescriptionFormattingOutputAPI(BaseModel):
    """Description formatting"""

    text: str = Field(description="Text to highlight")
    bold: bool = Field(default=False, description="Bold text")
    italic: bool = Field(default=False, description="Italic text")
    color: str = Field(description="Hexadecimal color")
    wordIndex: int = Field(default=None, description="Index of the word to highlight")


class CardMetadataModificationOutputAPI(BaseModel):
    """Modified card metadata"""

    title: Optional[str] = Field(default=None, description="Modified title")
    description: Optional[str] = Field(default=None, description="Modified description")
    cardFamily: Optional[str] = Field(default=None, description="Modified family name")
    titleColor: Optional[str] = Field(default=None, description="Modified title color")
    textColor: Optional[str] = Field(default=None, description="Modified text color")
    cardFamilyColor: Optional[str] = Field(default=None, description="Modified family color")
    titleX: Optional[int] = Field(default=None, description="Modified title x position")
    descriptionY: Optional[int] = Field(default=None, description="Modified description y position")
    cardFamilyX: Optional[int] = Field(default=None, description="Modified family x position")
    hueShift: Optional[int] = Field(default=None, description="Modified hue shift")
    customElements: Optional[list[CustomElementOutputAPI]] = Field(
        default=None, description="Modified custom elements"
    )
    cardFamilyFormatting: Optional[list[CardFamilyFormattingOutputAPI]] = Field(
        default=None, description="Modified card family formatting"
    )
    descriptionFormatting: Optional[list[DescriptionFormattingOutputAPI]] = Field(
        default=None, description="Modified description formatting"
    )


class CardModificationOutputAPI(BaseModel):
    """Complete output from Card Modification Agent"""

    response: str = Field(
        description="Natural language response explaining the modifications to the user"
    )
    card_metadata_modified: Optional[CardMetadataModificationOutputAPI] = Field(
        default=None, description="Modified card metadata fields (only fields that changed)"
    )
