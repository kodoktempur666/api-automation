import pytest
from jsonschema import validate


STRIPE_ERROR_SCHEMA = {
    "type": "object",
    "required": ["error"],
    "properties": {
        "error": {
            "type": "object",
            "required": ["type", "message"],
            "properties": {
                "type": {"type": "string"},
                "message": {"type": "string"},
                "code": {"type": "string"},
                "param": {"type": "string"},
            },
            "additionalProperties": True,
        }
    },
    "additionalProperties": True,
}


CUSTOMER_LIST_SCHEMA = {
    "type": "object",
    "required": ["object", "data", "has_more", "url"],
    "properties": {
        "object": {"const": "list"},
        "data": {"type": "array"},
        "has_more": {"type": "boolean"},
        "url": {"const": "/v1/customers"},
    },
    "additionalProperties": True,
}


@pytest.mark.negative
@pytest.mark.schema
def test_invalid_api_key_returns_authentication_error(invalid_stripe_client):
    api_response = invalid_stripe_client.request("GET", "/v1/customers", params={"limit": 1})

    assert api_response.response.status_code == 401
    body = api_response.json()
    validate(instance=body, schema=STRIPE_ERROR_SCHEMA)
    assert body["error"]["type"] == "invalid_request_error"
    assert "API Key" in body["error"]["message"] or "api key" in body["error"]["message"].lower()


@pytest.mark.positive
@pytest.mark.schema
@pytest.mark.performance
def test_valid_api_key_can_list_customers_with_expected_values(stripe_client):
    api_response = stripe_client.request("GET", "/v1/customers", params={"limit": 1})

    assert api_response.response.status_code == 200
    body = api_response.json()
    validate(instance=body, schema=CUSTOMER_LIST_SCHEMA)
    assert body["object"] == "list"
    assert body["url"] == "/v1/customers"
    assert len(body["data"]) <= 1


@pytest.mark.negative
@pytest.mark.schema
def test_missing_required_parameter_returns_validation_error(stripe_client):
    api_response = stripe_client.request("POST", "/v1/payment_intents", data={"currency": "usd"})

    assert api_response.response.status_code == 400
    body = api_response.json()
    validate(instance=body, schema=STRIPE_ERROR_SCHEMA)
    assert body["error"]["type"] == "invalid_request_error"
    assert body["error"].get("param") == "amount"
    assert "amount" in body["error"]["message"].lower()
