from abc import ABC, abstractmethod
from typing import List
from src.domain.models import StudyNote


class StudyNotesProvider(ABC):
    """Port for study notes attached to verse ranges."""

    @abstractmethod
    def get_notes(self, book_code: str, chapter: int, verse: int) -> List[StudyNote]:
        """Every note whose range covers the verse, widest study note first, textual notes last."""
