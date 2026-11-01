from decimal import Decimal

from client import Failure, Hold, Match, MatchedInvoice, build_prompt, extract, load_cases

CASES = load_cases("cases.jsonl")
C01 = CASES[0]
A01 = CASES[16]

GOOD_MATCH = '{"outcome": "match", "customer": "Harbour Lane Construction", "matches": [{"invoice": "INV-1042", "paid": "1250.00", "remaining": "0.00"}]}'
GOOD_HOLD = '{"outcome": "hold", "customer": "Oakridge Property Maintenance", "reason": "ambiguous"}'
BAD_JSON = "Sure! The payment is for INV-1042."
NOT_OBJECT = "[1, 2, 3]"
UNKNOWN_OUTCOME = '{"outcome": "maybe", "customer": "Harbour Lane Construction"}'
BAD_SCHEMA = '{"outcome": "match", "customer": "Harbour Lane Construction", "matches": [{"invoice": "INV-1042", "remaining": "0.00"}]}'

EXPECTED_MATCH = Match(
    customer="Harbour Lane Construction",
    matches=[MatchedInvoice(invoice="INV-1042", paid=Decimal("1250.00"), remaining=Decimal("0.00"))],
)


class FakeLLMClient:
    def __init__(self, replies):
        self.replies = replies
        self.counter = 0

    def complete(self, text) -> str:
        self.counter += 1
        return self.replies[self.counter - 1]


def test_load_cases_count_and_split():
    assert len(CASES) == 48
    assert sum(c["split"] == "held" for c in CASES) == 12


def test_build_prompt_contains_email_and_ledger():
    prompt = build_prompt(C01)
    assert "Remittance INV-1042" in prompt
    assert "Paying INV-1042 today in full" in prompt
    assert "INV-1042  1250.00  2026-09-14" in prompt
    assert "expected" not in prompt


def test_good_match():
    client = FakeLLMClient([GOOD_MATCH])
    assert extract(C01, client) == EXPECTED_MATCH
    assert client.counter == 1


def test_good_hold():
    client = FakeLLMClient([GOOD_HOLD])
    assert extract(A01, client) == Hold(customer="Oakridge Property Maintenance", reason="ambiguous")
    assert client.counter == 1


def test_bad_json_twice_is_failure():
    client = FakeLLMClient([BAD_JSON, BAD_JSON])
    assert extract(C01, client) == Failure(reason="decoding error, not json")
    assert client.counter == 2


def test_not_object_twice_is_failure():
    client = FakeLLMClient([NOT_OBJECT, NOT_OBJECT])
    assert extract(C01, client) == Failure(reason="not a json object")
    assert client.counter == 2


def test_unknown_outcome_twice_is_failure():
    client = FakeLLMClient([UNKNOWN_OUTCOME, UNKNOWN_OUTCOME])
    assert extract(C01, client) == Failure(reason="outcome missing or unknown")
    assert client.counter == 2


def test_bad_schema_twice_is_failure_naming_field():
    client = FakeLLMClient([BAD_SCHEMA, BAD_SCHEMA])
    result = extract(C01, client)
    assert isinstance(result, Failure)
    assert result.reason.startswith("schema:")
    assert client.counter == 2


def test_bad_then_good_retries_once():
    client = FakeLLMClient([BAD_JSON, GOOD_MATCH])
    assert extract(C01, client) == EXPECTED_MATCH
    assert client.counter == 2
