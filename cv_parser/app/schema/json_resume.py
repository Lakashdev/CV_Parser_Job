# file defines shape of data that we want from llms
# this shows the structure of a json resume according to json resume standard

from pydantic import BaseModel, EmailStr
from typing import List, Optional


class Location(BaseModel):
    # these fields are optional as not all resumes will have them
    city: Optional[str] = None
    # match the key that the LLM is producing: "countryCode"
    countryCode: Optional[str] = None


class Basics(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    location: Optional[Location] = None  # we use the Location class
    # for job title
    label: Optional[str] = None          # fixed spelling (was lable)
    summary: Optional[str] = None        # fixed spelling (was summarty)


class Work(BaseModel):  # represents a single work experience
    company: Optional[str] = None
    position: Optional[str] = None
    website: Optional[str] = None
    startDate: Optional[str] = None      # use "YYYY-MM" format ideally
    endDate: Optional[str] = None        # None if currently working
    summary: Optional[str] = None
    highlights: List[str] = []           # bullet points if they have added any


class Education(BaseModel):
    institution: Optional[str] = None
    area: Optional[str] = None           # field of study
    studyType: Optional[str] = None      # degree
    startDate: Optional[str] = None
    endDate: Optional[str] = None
    gpa: Optional[str] = None
    courses: List[str] = []              # list of relevant courses


class Skill(BaseModel):
    name: Optional[str] = None
    level: Optional[str] = None
    keywords: List[str] = []             # specific skills or tools


class Certification(BaseModel):
    name: Optional[str] = None
    date: Optional[str] = None           # date of issue (e.g. "2014-01")
    issuer: Optional[str] = None
    url: Optional[str] = None
    year: Optional[str] = None           # allow "2014" from the LLM output


class Language(BaseModel):
    language: Optional[str] = None
    fluency: Optional[str] = None


class Project(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    highlights: List[str] = []
    keywords: List[str] = []
    startDate: Optional[str] = None
    endDate: Optional[str] = None
    url: Optional[str] = None
    roles: List[str] = []
    entity: Optional[str] = None
    type: Optional[str] = None


class Reference(BaseModel):
    name: Optional[str] = None
    reference: Optional[str] = None


class JsonResume(BaseModel):
    basics: Optional[Basics] = None
    work: List[Work] = []
    education: List[Education] = []
    skills: List[Skill] = []
    # LLM is returning "certificates", not "certifications"
    certificates: List[Certification] = []
    languages: List[Language] = []
    projects: List[Project] = []
    references: List[Reference] = []
