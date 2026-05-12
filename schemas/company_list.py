from pydantic import BaseModel, Field

from .company import Company


class CompanyList(BaseModel):
    company_list: list[Company] = Field(description="A list of companies")
