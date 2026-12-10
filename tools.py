import json
from datetime import datetime, timedelta


def get_contract(company_name: str) -> dict| None:
    """Retrieves contract information for a specified company.

        Args:
            company_name: The name of the company whose contract
                should be retrieved.
        """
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

# def get_renewal_risks():