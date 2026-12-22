from database.db import save_feedback
from database.models import FeedbackInput

def submit_feedback(session_id: str, question: str, rating: str, comment: str = ""):
    payload = FeedbackInput(question=question, rating=rating, comment=comment)
    save_feedback(session_id, payload.question, payload.rating, payload.comment)
