from pydantic import BaseModel, Field

class CleanupProps(BaseModel):
    stack_id: str = Field(..., description="The ID of the CloudFormation stack to clean up.")