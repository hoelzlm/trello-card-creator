import pytest

from trello_card_creator.models import CardInput
from trello_card_creator.schema import ValidationError, validate


def _card(title="My Card", due_date="2025-06-01T09:00:00", **extra):
    return {"title": title, "due_date": due_date, **extra}


def _payload(*cards):
    return {"cards": list(cards)}


# ---------------------------------------------------------------------------
# Valid inputs
# ---------------------------------------------------------------------------


def test_valid_input_returns_card_list():
    result = validate(_payload(_card()))
    assert len(result) == 1
    assert isinstance(result[0], CardInput)
    assert result[0].title == "My Card"
    assert result[0].due_date == "2025-06-01T09:00:00"


def test_valid_multiple_cards():
    result = validate(_payload(_card("A", "2025-01-01T00:00:00"), _card("B", "2025-02-01T00:00:00")))
    assert len(result) == 2
    assert result[0].title == "A"
    assert result[1].title == "B"


def test_title_is_stripped():
    result = validate(_payload(_card(title="  hello  ")))
    assert result[0].title == "hello"


def test_iso8601_z_suffix_accepted():
    result = validate(_payload(_card(due_date="2025-06-01T09:00:00Z")))
    assert result[0].due_date == "2025-06-01T09:00:00Z"


def test_iso8601_positive_offset_accepted():
    result = validate(_payload(_card(due_date="2025-06-01T09:00:00+05:30")))
    assert result[0].due_date == "2025-06-01T09:00:00+05:30"


def test_iso8601_negative_offset_accepted():
    result = validate(_payload(_card(due_date="2025-06-01T09:00:00-07:00")))
    assert result[0].due_date == "2025-06-01T09:00:00-07:00"


def test_unknown_fields_silently_ignored():
    result = validate(_payload(_card(extra_field="ignored", another="also ignored")))
    assert len(result) == 1
    assert result[0].title == "My Card"


# ---------------------------------------------------------------------------
# Invalid inputs — structure
# ---------------------------------------------------------------------------


def test_missing_cards_key_raises():
    with pytest.raises(ValidationError, match="cards"):
        validate({"other": []})


def test_not_a_dict_raises():
    with pytest.raises(ValidationError):
        validate([{"title": "x", "due_date": "2025-01-01T00:00:00"}])


def test_empty_cards_array_raises():
    with pytest.raises(ValidationError, match="non-empty"):
        validate({"cards": []})


# ---------------------------------------------------------------------------
# Invalid inputs — card-level
# ---------------------------------------------------------------------------


def test_blank_title_raises():
    with pytest.raises(ValidationError, match="title"):
        validate(_payload(_card(title="   ")))


def test_whitespace_only_title_raises():
    with pytest.raises(ValidationError, match="title"):
        validate(_payload(_card(title="\t\n")))


def test_missing_title_raises():
    with pytest.raises(ValidationError, match="title"):
        validate({"cards": [{"due_date": "2025-06-01T09:00:00"}]})


def test_missing_due_date_raises():
    with pytest.raises(ValidationError, match="due_date"):
        validate({"cards": [{"title": "Card"}]})


def test_invalid_due_date_string_raises():
    with pytest.raises(ValidationError, match="due_date"):
        validate(_payload(_card(due_date="not-a-date")))


def test_invalid_due_date_numeric_raises():
    with pytest.raises(ValidationError):
        validate({"cards": [{"title": "Card", "due_date": 20250601}]})
