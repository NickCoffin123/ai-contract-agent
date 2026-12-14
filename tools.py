import json
import requests
from datetime import datetime, timedelta


def get_contract(company_name: str) -> dict| None:
    """Retrieves structured contract information for a specified company,
including contract value, start date, expiration date, automatic renewal
status, and renewal notice period.

Use this tool for contract metadata and automatic renewal questions.
The renewal notice period is not the termination notice period.
Do not use this tool to answer questions about termination,
confidentiality, or payment terms."""
    print(f"[TOOL EXECUTED] get_contract({company_name})")
    with open("contracts.json", "r") as file:
        contracts = json.load(file)

    for contract in contracts:
        if contract["company_name"].lower() == company_name.lower():
            return contract
    return None

def calculate_notice_deadline(date: str, notice_in_days: int) -> str:
    """Calculates notice deadline for a given date FORMAT: YYYY-MM-DD.
    Args:
        date: The date to calculate notice deadline for FORMAT: YYYY-MM-DD.
        notice_in_days: The number of days before notice deadline is.
        """
    print(f"[TOOL EXECUTED] calculate_notice_deadline({date}, {notice_in_days})")
    new_date = datetime.strptime(date, "%Y-%m-%d") - timedelta(days=notice_in_days)
    formatted_new_date = new_date.strftime("%Y-%m-%d")
    return formatted_new_date

def convert_currency(value: float, from_currency: str, to_currency: str) -> float:
    """Communicates with external API to obtain exchange rate and converts to desired currency.
        Args:
            value: The initial amount.
            from_currency: The currency to convert from. FORMAT: Three-letter ISO currency code.
            to_currency: The currency to convert to. FORMAT: Three-letter ISO currency code.
            """
    print(f"[TOOL EXECUTED] conver_currency({value}, {from_currency}, {to_currency})")
    if value < 0:
        raise ValueError("Value cannot be negative.")
    to_currency_length = len(to_currency)
    from_currency_length = len(from_currency)
    if to_currency_length | from_currency_length != 3:
        raise ValueError("Currency must be three letter ISO currency code.")
    if from_currency == to_currency:
        return value
    try:
        response = requests.get(
            f"https://api.frankfurter.dev/v2/rate/{from_currency}/{to_currency}",
            timeout=10
        )
        response.raise_for_status()

    except requests.exceptions.HTTPError as error:
        if error.response.status_code == 400:
            print("Invalid parameter or malformed request.")
        elif error.response.status_code == 404:
            print("Currency, rate, or resource not found.")
        elif error.response.status_code == 422:
            print("Request understood but cannot be processed.")
        raise

    except requests.exceptions.Timeout:
        print("Request timed out.")
        raise

    except requests.exceptions.ConnectionError:
        print("Unable to connect to API.")
        raise

    data = response.json()
    rate = data["rate"]
    converted_value = rate * value

    return converted_value