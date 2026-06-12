from typing import Protocol
from app.schemas.loan import LoanRequest, LoanDecision


class LoanDecisionStrategy(Protocol):
    """Protocol for loan decision strategies.

    Defines the interface for evaluating loan applications using different strategies
    based on applicant employment status and other criteria.
    """

    def evaluate(self, request: LoanRequest) -> LoanDecision:
        """Evaluate a loan request and return a decision.

        Args:
            request: The loan application request containing applicant details.

        Returns:
            LoanDecision: The decision outcome including status, interest rate, and reason.
        """
        ...

    def supports(self, employment_status: str) -> bool:
        """Check if this strategy supports the given employment status.

        Args:
            employment_status: The employment status to check (e.g., "SALARIED", "SELF_EMPLOYED").

        Returns:
            bool: True if this strategy can handle the given employment status, False otherwise.
        """
        ...

