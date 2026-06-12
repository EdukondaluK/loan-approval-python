from decimal import Decimal
from app.schemas.loan import LoanRequest, LoanDecision
from app.services.strategies.loan_decision_strategy import LoanDecisionStrategy


class SalariedLoanStrategy(LoanDecisionStrategy):
    """Loan evaluation strategy for salaried employees.

    Uses credit score-based decision making for applicants with SALARIED employment status.
    """

    def supports(self, employment_status: str) -> bool:
        """Check if this strategy supports salaried employment status.

        Args:
            employment_status: The employment status to check.

        Returns:
            bool: True only if employment_status is "SALARIED".
        """
        return employment_status == "SALARIED"

    def evaluate(self, request: LoanRequest) -> LoanDecision:
        """Evaluate loan request for salaried employee.

        Uses credit score thresholds to determine approval and interest rate:
        - 750+: APPROVED at 7.5%
        - 600-749: APPROVED at 12.0%
        - Below 600: REJECTED

        Args:
            request: The loan application request.

        Returns:
            LoanDecision: The decision with appropriate interest rate or rejection reason.
        """
        if request.credit_score >= 750:
            return LoanDecision(
                applicant_id=request.applicant_id,
                status="APPROVED",
                interest_rate=Decimal("7.5"),
                reason="Excellent credit profile",
            )
        elif request.credit_score >= 600:
            return LoanDecision(
                applicant_id=request.applicant_id,
                status="APPROVED",
                interest_rate=Decimal("12.0"),
                reason="Standard credit profile",
            )
        else:
            return LoanDecision(
                applicant_id=request.applicant_id,
                status="REJECTED",
                interest_rate=None,
                reason="Credit score below minimum threshold",
            )

