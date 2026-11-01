import json
import os
from dataclasses import dataclass
from decimal import Decimal

import httpx
from dotenv import load_dotenv
from pydantic import BaseModel, ValidationError

MODEL = "reflection/beam-1.0-501b-a23b"

@dataclass
class Failure:
    reason: str

@dataclass
class EndPoint:
    name: str
    provider: str
    model: str

class MatchedInvoice(BaseModel):
    invoice: str
    paid: Decimal
    remaining: Decimal


class Match(BaseModel):
    customer: str
    matches: list[MatchedInvoice]

class Hold(BaseModel):
    customer: str
    reason: str

SYSTEM_PROMPT = """You are a helpful assistant."""
URL = "https://openrouter.ai/api/v1/chat/completions"
ENDPOINTS = [
    EndPoint("nebius_fp4", "nebius/fp4", MODEL),
    EndPoint("coreweave_fp4", "coreweave/fp4", MODEL),
    EndPoint("baseten_fp4", "baseten/fp4", MODEL),
    EndPoint("digitalocean", "digitalocean", MODEL),
    EndPoint("together", "together", MODEL),
]

class OpenRouterClient():
    def __init__(self, endpoint, api_key, timeout=60):
        self.endpoint = endpoint
        self.api_key = api_key
        self.timeout = timeout
        self.usage = 0

    # takes a text from the user(the prompt) and turns it into a string
    def complete(self, text) -> str:
        body = {
            "model": self.endpoint.model,
            "messages": [{"role": "system", "content": SYSTEM_PROMPT},{"role": "user", "content": text},],
            "provider": {"order": [self.endpoint.provider], "allow_fallbacks": False},
            "temperature": 0,
            "max_tokens": 1024,
        }

        response =  httpx.post(URL, json=body, headers={"Authorization": f"Bearer {self.api_key}"}, timeout=self.timeout)
        response.raise_for_status
        data = response.json()        
        self.last_usage = data.get("usage")
        return data["choices"][0]["message"]["content"]

def load_cases(file) -> list[dict]:
    ...

def build_prompt(case) -> str:
    ...

def extract(case, client)-> Match | Failure | Hold:
    ...


if __name__ == "__main__":
    load_dotenv()
    key = os.environ["OPENROUTER_API_KEY"]
    for endpoint in ENDPOINTS:
        client = OpenRouterClient(endpoint, key)
        client.complete("Say OK")