from dataclasses import dataclass


@dataclass
class CardInput:
    title: str
    due_date: str


@dataclass
class CardResult:
    index: int  # 1-based
    title: str
    success: bool
    error: str | None
