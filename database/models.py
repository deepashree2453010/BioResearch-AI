from pydantic import BaseModel, Field

class FeedbackInput(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    rating: str = Field(pattern="^(helpful|not_helpful)$")
    comment: str = Field(default="", max_length=1000)
