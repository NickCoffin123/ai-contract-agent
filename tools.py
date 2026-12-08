import json

def get_contract(company_name: str) -> dict| None:
    print(f"[TOOL EXECUTED] get_contract({company_name})")
    """Retrieves contract information for a specified company.

        Args:
            company_name: The name of the company whose contract
                should be retrieved.
        """
    with open("contracts.json", "r") as file:
        contracts = json.load(file)

    for contract in contracts:
        if contract["company_name"].lower() == company_name.lower():
            return contract
    return None

# def get_expiring_contract(days):
#
# def get_renewal_risks():