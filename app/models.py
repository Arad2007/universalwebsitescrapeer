
from pydantic import BaseModel, HttpUrl
from typing import List, Optional, Any, Dict
from datetime import datetime
from enum import Enum
import typing

class SectionType(str, Enum):
    HERO = "hero"
    SECTION = "section"
    NAV = "nav"
    FOOTER = "footer"
    LIST = "list"
    GRID = "grid"
    FAQ = "faq"
    PRICING = "pricing"
    UNKNOWN = "unknown"

class Link(BaseModel):
    text: str
    href: str

class Image(BaseModel):
    src: str
    alt: str


class Content(BaseModel):
    headings: List[str] = []
    text: str = ""
    links: List[Link] = []
    images: List[Image] = []
    lists: List[List[str]] = []
    tables: List[Any] = []

class Section(BaseModel):
    id: str
    type: SectionType
    label: str
    sourceUrl: str
    content: Content
    rawHtml: str
    truncated: bool

class Meta(BaseModel):
    title: str = ""
    description: str = ""
    language: str = ""
    canonical: Optional[str] = None

class InteractionError(BaseModel):
    message: str
    phase: str

class Interactions(BaseModel):
    clicks: List[str] = []
    scrolls: int = 0
    pages: List[str] = []

class ScrapeResult(BaseModel):
    url: str
    scrapedAt: datetime
    meta: Meta
    sections: List[Section]
    interactions: Interactions
    errors: List[InteractionError] = []

class ScrapeRequest(BaseModel):
    url: str

class HealthResponse(BaseModel):
    status: str
