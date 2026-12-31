from __future__ import annotations
from datetime import date
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator, model_validator

Category = Literal["web-design","ui-ux","frontend","components","animation","motion","gsap","threejs","webgl","video","cinematography","editing","color","sound","accessibility","performance","prompts","creative-direction"]
Status = Literal["pending","partially_reviewed","reviewed","inaccessible","restricted"]
class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

class Evidence(StrictModel):
    url: HttpUrl
    kind: Literal["documentation_excerpt","public_page","interactive_demo","licensed_code","authorized_video"]
    summary: str = Field(min_length=12,max_length=1000)
    checked: date

class Source(StrictModel):
    id: str = Field(pattern=r"^(ref-[0-9]{3}|extra-[a-z0-9-]+)$")
    number: int | None = Field(default=None, ge=1)
    name: str = Field(min_length=1,max_length=150)
    description: str = Field(min_length=1,max_length=250)
    url: HttpUrl
    group: str
    status: Status = "pending"
    scope: str = "Attribution link."
    evidence: list[Evidence] = Field(default_factory=list)
    discovered_pages: list[HttpUrl] = Field(default_factory=list)
    license_status: str = "unverified; no third-party reuse authorized"
    access_restrictions: str = "not yet assessed"
    remaining: str = "Check the publisher's current terms."
    last_verified: date | None = None
    @model_validator(mode="after")
    def check_evidence(self):
        if self.status in ("reviewed","partially_reviewed") and (not self.evidence or not self.last_verified):
            raise ValueError("Reviewed sources require evidence and a verification date.")
        if self.status == "reviewed" and not any(e.kind != "documentation_excerpt" for e in self.evidence):
            raise ValueError("Excerpt alone cannot establish a reviewed source.")
        return self

class MotionSpec(StrictModel):
    trigger: str
    initial: str
    intermediate: str
    final: str
    duration: str
    delay: str
    easing: str
    stagger: str
    exit: str
    interruption: str
    repeated: str
    touch: str
    mobile: str
    reduced_motion: str
    cost: str
    alternatives: list[str]

class Example(StrictModel):
    id: str = Field(pattern=r"^[a-z0-9-]+$")
    path: str = Field(pattern=r"^examples/[a-z0-9_./-]+$")
    language: str
    license: Literal["MIT"] = "MIT"
    description: str

class Entry(StrictModel):
    schema_version: Literal["1.0"] = "1.0"
    id: str = Field(pattern=r"^[a-z0-9-]+$",max_length=80)
    title: str = Field(min_length=5,max_length=160)
    category: Category
    subcategory: str
    description: str = Field(min_length=20,max_length=350)
    explanation: str = Field(min_length=40,max_length=3000)
    tags: list[str] = Field(min_length=2,max_length=24)
    difficulty: Literal["beginner","intermediate","advanced"]
    industries: list[str] = Field(default_factory=lambda:["cross-industry"])
    technologies: list[str] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)
    use_cases: list[str] = Field(min_length=1,max_length=8)
    avoid_when: list[str] = Field(min_length=1,max_length=8)
    steps: list[str] = Field(min_length=2,max_length=12)
    examples: list[Example] = Field(default_factory=list,max_length=4)
    animation: MotionSpec | None = None
    prompt_template: str | None = Field(default=None,max_length=2400)
    performance: list[str] = Field(min_length=1,max_length=10)
    accessibility: list[str] = Field(min_length=1,max_length=10)
    browser_support: str
    sources: list[str] = Field(default_factory=list,max_length=16)
    author: str = "Creative Intelligence project (original contribution)"
    license: Literal["MIT"] = "MIT"
    reuse_restrictions: str = "Original repository material is MIT; linked assets and third-party works are not included or licensed by this entry."
    research_date: date
    last_verified: date | None = None
    verification: Literal["original_guidance","documentation_referenced","tested_example"] = "original_guidance"
    related: list[str] = Field(default_factory=list,max_length=12)
    @field_validator("tags","technologies","sources","related")
    @classmethod
    def distinct(cls,v):
        if len(set(v)) != len(v):
            raise ValueError("Duplicate list values")
        return v
    @model_validator(mode="after")
    def verify_motion(self):
        if self.category in {"animation","motion","gsap"} and self.animation is None:
            raise ValueError("Motion entries require structured animation specifications")
        return self

class SourceBrief(StrictModel):
    id:str
    name:str
    url:HttpUrl
    status:Status
    license_status:str
    last_verified:date|None

class EntrySummary(StrictModel):
    id: str
    title: str
    category: Category
    description: str
    tags: list[str]
    license: str
    verification: str
    sources: list[SourceBrief]

class SearchPage(StrictModel):
    total: int
    offset: int
    limit: int
    next_offset: int | None
    results: list[EntrySummary]

class SourcePage(StrictModel):
    total: int
    offset: int
    limit: int
    next_offset: int | None
    results: list[Source]

class EntryDetail(StrictModel):
    entry: Entry
    provenance: list[Source]

class ExampleDetail(StrictModel):
    id: str
    language: str
    code: str
    path: str
    license: str
    entry_ids: list[str]
    provenance: list[Source]

class Comparison(StrictModel):
    decision_question: str
    approaches: list[EntryDetail]
    compare_on: list[str]
    note: str
