from app.schemas.loan import LoanRequest, LoanDecision
from app.services.strategies.loan_decision_strategy import LoanDecisionStrategy


class LoanDecisionEngine:
    """Engine for routing loan decisions through appropriate strategies.

    Routes loan evaluation requests to the first strategy that supports
    the applicant's employment status.
    """

    def __init__(self, strategies: list[LoanDecisionStrategy]) -> None:
        """Initialize the engine with a list of strategies.

        Args:
            strategies: Ordered list of LoanDecisionStrategy instances to use for evaluation.
        """
        self.strategies = strategies

    def evaluate(self, request: LoanRequest) -> LoanDecision:
        """Evaluate a loan request by routing to appropriate strategy.

        Finds the first strategy where strategy.supports(request.employment_status)
        returns True and delegates evaluation to that strategy.

        Args:
            request: The loan application request to evaluate.

        Returns:
            LoanDecision: The decision from the matched strategy.

        Raises:
            ValueError: If no strategy supports the given employment status.
                This should not occur if DefaultLoanStrategy is included as fallback.
        """
        for strategy in self.strategies:
            if strategy.supports(request.employment_status):
                return strategy.evaluate(request)

        raise ValueError(
            f"No strategy found to handle employment status: {request.employment_status}"
        )

