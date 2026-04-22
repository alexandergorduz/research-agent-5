from pydantic import BaseModel, Field




class WriteReportSchema(BaseModel):

    filename: str = Field(description="The markdown filename to write the report to with extension .md.")
    content: str = Field(description="The markdown content to write to the report.")