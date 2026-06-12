from decimal import Decimal
from app.schemas.loan import LoanRequest, LoanDecision
from app.services.strategies.loan_decision_strategy import LoanDecisionStrategy


class SelfEmployedLoanStrategy(LoanDecisionStrategy):
    """Loan evaluation strategy for self-employed applicants.

    Uses credit score-based decision making with a 1.5% surcharge applied to interest rates
    for applicants with SELF_EMPLOYED employment status to account for income volatility.
    """

    def supports(self, employment_status: str) -> bool:
        """Check if this strategy supports self-employed status.

        Args:
            employment_status: The employment status to check.

        Returns:
            bool: True only if employment_status is "SELF_EMPLOYED".
        """
        return employment_status == "SELF_EMPLOYED"

    def evaluate(self, request: LoanRequest) -> LoanDecision:
        """Evaluate loan request for self-employed applicant.

        Uses credit score thresholds with a 1.5% surcharge applied:
        - 750+: APPROVED at 9.0% (7.5% + 1.5%)
        - 600-749: APPROVED at 13.5% (12.0% + 1.5%)
        - Below 600: REJECTED

        Args:
            request: The loan application request.

        Returns:
            LoanDecision: The decision with appropriate interest rate or rejection reason.
        """
        surcharge = Decimal("1.5")

        if request.credit_score >= 750:
            return LoanDecision(
                applicant_id=request.applicant_id,
                status="APPROVED",
                interest_rate=Decimal("7.5") + surcharge,
                reason="Excellent credit profile (self-employed)",
            )
        elif request.credit_score >= 600:
            return LoanDecision(
                applicant_id=request.applicant_id,
                status="APPROVED",
                interest_rate=Decimal("12.0") + surcharge,
                reason="Standard credit profile (self-employed)",
            )
        else:
            return LoanDecision(
                applicant_id=request.applicant_id,
                status="REJECTED",
                interest_rate=None,
                reason="Credit score below minimum threshold",
            )

