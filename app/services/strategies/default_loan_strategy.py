from app.schemas.loan import LoanRequest, LoanDecision
from app.services.strategies.loan_decision_strategy import LoanDecisionStrategy


class DefaultLoanStrategy(LoanDecisionStrategy):
    """Default fallback loan evaluation strategy.

    Handles any employment status not covered by other strategies.
    Rejects all applications as they do not qualify for standard loan products.
    """

    def supports(self, employment_status: str) -> bool:
        """Check if this strategy supports the given employment status.

        Args:
            employment_status: The employment status to check.

        Returns:
            bool: Always returns True as a fallback strategy.
        """
        return True

    def evaluate(self, request: LoanRequest) -> LoanDecision:
        """Reject loan request as employment status not eligible.

        Args:
            request: The loan application request.

        Returns:
            LoanDecision: A rejection decision with explanatory reason.
        """
        return LoanDecision(
            applicant_id=request.applicant_id,
            status="REJECTED",
            interest_rate=None,
            reason="Employment status not eligible for standard products",
        )

