"""Tools for agent operations, including calculation utilities."""

from langchain_core.tools import tool

from workflow.browser import browse_airdna


@tool
def calculate_str_viability(
    down_payment: float, estimated_gross_revenue: float, property_price: float
) -> dict:
    """Calculate STR viability metrics following the STR Viability Fast Check.

    1. Estimate Monthly PITI (~$500 per $100K financed)
    2. Calculate Operating Expenses (40% of Gross Revenue)
    3. Calculate Annual Cashflow (Revenue - Opex - PITI)
    4. Check if revenue forecast is 15%+ of selling price
    5. Calculate optimal property price based on 15% revenue target

    Args:
        down_payment: The amount (USD) of down payment
        estimated_gross_revenue: The estimated annual gross revenue (USD) for the STR
        property_price: The total property purchase price (USD)

    Returns:
        dict: Complete breakdown of viability calculations including optimal price
    """
    # Calculate financed amount
    financed_amount = property_price - down_payment

    # Monthly PITI (~$500 per $100K financed)
    monthly_piti = (financed_amount / 100000) * 500
    annual_piti = monthly_piti * 12

    # Revenue calculations
    monthly_gross_revenue = estimated_gross_revenue / 12

    # Operating Expenses (40% of gross revenue)
    annual_opex = estimated_gross_revenue * 0.40
    monthly_opex = annual_opex / 12

    # Cashflow calculations
    annual_cashflow = estimated_gross_revenue - annual_opex - annual_piti
    monthly_cashflow = monthly_gross_revenue - monthly_opex - monthly_piti

    # Revenue percentage of property price (target: 15%+)
    revenue_percentage = (estimated_gross_revenue / property_price) * 100
    meets_target = revenue_percentage >= 15.0

    # Calculate optimal property price based on 15% revenue target
    optimal_property_price = estimated_gross_revenue / 0.15

    return {
        "property_price": property_price,
        "down_payment": down_payment,
        "financed_amount": financed_amount,
        "monthly_gross_revenue": monthly_gross_revenue,
        "annual_gross_revenue": estimated_gross_revenue,
        "monthly_piti": monthly_piti,
        "annual_piti": annual_piti,
        "monthly_opex": monthly_opex,
        "annual_opex": annual_opex,
        "monthly_cashflow": monthly_cashflow,
        "annual_cashflow": annual_cashflow,
        "revenue_percentage": revenue_percentage,
        "meets_15_percent_target": meets_target,
        "optimal_property_price": optimal_property_price,
        "price_difference": property_price - optimal_property_price,
        "viable": meets_target and annual_cashflow > 0,
    }


@tool
async def get_airdna_data(
    address: str, bedrooms: int | None = None, bathrooms: float | None = None
) -> dict:
    """Get AirDNA rentalizer data for a specific property address.

    This tool navigates to AirDNA's rentalizer tool with the property details.
    If authentication is required, it provides a live browser session URL for manual login.

    Args:
        address: Full property address (e.g., "107 Overlook Rd, Woodbourne, NY 12788, USA")
        bedrooms: Number of bedrooms (optional)
        bathrooms: Number of bathrooms (optional, can be decimal like 2.5)

    Returns:
        dict: Connection status, authentication instructions, or error details
    """
    print(f"🚀 Starting AirDNA connection for address: {address}")
    try:
        result = await browse_airdna(address, bedrooms, bathrooms)
        print(f"✅ AirDNA browser session result: {result}")
        return result
    except Exception as e:
        error_msg = f"Failed to connect to AirDNA: {str(e)}"
        print(f"❌ Error: {error_msg}")
        return {"error": error_msg}


AVAILABLE_TOOLS = [
    calculate_str_viability,
    get_airdna_data,
]
