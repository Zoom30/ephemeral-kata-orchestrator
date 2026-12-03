from pydantic import BaseModel, Field


class CleanupProps(BaseModel):
    stack_id: str = Field(
        ..., description="The ID of the CloudFormation stack to clean up."
    )
    wait_duration_mins: int = Field(default=2, description="Wait duration in minutes")
