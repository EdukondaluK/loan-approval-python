import pytest
from decimal import Decimal
from app.schemas.loan import LoanRequest
from app.services.strategies.salaried_loan_strategy import SalariedLoanStrategy
from app.services.strategies.self_employed_loan_strategy import SelfEmployedLoanStrategy
from app.services.strategies.default_loan_strategy import DefaultLoanStrategy
from app.services.loan_decision_engine import LoanDecisionEngine


def make_request(
    credit_score: int, employment_status: str = "SALARIED"
) -> LoanRequest:
    """Helper to create loan requests for testing."""
    return LoanRequest(
        applicant_id="TEST-001",
        requested_amount=Decimal("100000"),
        credit_score=credit_score,
        annual_income=Decimal("800000"),
        employment_status=employment_status,
    )


class TestSalariedLoanStrategy:
    """Tests for SalariedLoanStrategy."""

    def test_supports_salaried_status(self):
        """Test that strategy supports SALARIED employment status."""
        strategy = SalariedLoanStrategy()
        assert strategy.supports("SALARIED") is True

    def test_does_not_support_other_status(self):
        """Test that strategy does not support other employment statuses."""
        strategy = SalariedLoanStrategy()
        assert strategy.supports("SELF_EMPLOYED") is False
        assert strategy.supports("UNEMPLOYED") is False

    def test_evaluate_approved_at_excellent_credit(self):
        """Test that excellent credit (780) returns APPROVED at 7.5%."""
        strategy = SalariedLoanStrategy()
        request = make_request(780)
        result = strategy.evaluate(request)

        assert result.status == "APPROVED"
        assert result.interest_rate == Decimal("7.5")
        assert result.applicant_id == "TEST-001"

    def test_evaluate_approved_at_standard_credit(self):
        """Test that standard credit (650) returns APPROVED at 12.0%."""
        strategy = SalariedLoanStrategy()
        request = make_request(650)
        result = strategy.evaluate(request)

        assert result.status == "APPROVED"
        assert result.interest_rate == Decimal("12.0")

    def test_evaluate_rejected_at_low_credit(self):
        """Test that low credit (500) returns REJECTED."""
        strategy = SalariedLoanStrategy()
        request = make_request(500)
        result = strategy.evaluate(request)

        assert result.status == "REJECTED"
        assert result.interest_rate is None


class TestSelfEmployedLoanStrategy:
    """Tests for SelfEmployedLoanStrategy."""

    def test_supports_self_employed_status(self):
        """Test that strategy supports SELF_EMPLOYED employment status."""
        strategy = SelfEmployedLoanStrategy()
        assert strategy.supports("SELF_EMPLOYED") is True

    def test_does_not_support_other_status(self):
        """Test that strategy does not support other employment statuses."""
        strategy = SelfEmployedLoanStrategy()
        assert strategy.supports("SALARIED") is False

    def test_evaluate_approved_with_surcharge_at_excellent_credit(self):
        """Test that excellent credit (780) returns APPROVED at 9.0% (7.5% + 1.5% surcharge)."""
        strategy = SelfEmployedLoanStrategy()
        request = make_request(780, employment_status="SELF_EMPLOYED")
        result = strategy.evaluate(request)

        assert result.status == "APPROVED"
        assert result.interest_rate == Decimal("9.0")

    def test_evaluate_approved_with_surcharge_at_standard_credit(self):
        """Test that standard credit (650) returns APPROVED at 13.5% (12.0% + 1.5% surcharge)."""
        strategy = SelfEmployedLoanStrategy()
        request = make_request(650, employment_status="SELF_EMPLOYED")
        result = strategy.evaluate(request)

        assert result.status == "APPROVED"
        assert result.interest_rate == Decimal("13.5")

    def test_evaluate_rejected_at_low_credit(self):
        """Test that low credit (500) returns REJECTED."""
        strategy = SelfEmployedLoanStrategy()
        request = make_request(500, employment_status="SELF_EMPLOYED")
        result = strategy.evaluate(request)

        assert result.status == "REJECTED"
        assert result.interest_rate is None


class TestDefaultLoanStrategy:
    """Tests for DefaultLoanStrategy."""

    def test_supports_any_status(self):
        """Test that strategy supports any employment status."""
        strategy = DefaultLoanStrategy()
        assert strategy.supports("SALARIED") is True
        assert strategy.supports("SELF_EMPLOYED") is True
        assert strategy.supports("UNEMPLOYED") is True
        assert strategy.supports("RETIRED") is True
        assert strategy.supports("UNKNOWN") is True

    def test_evaluate_rejected_for_unemployed(self):
        """Test that UNEMPLOYED applicants are rejected."""
        strategy = DefaultLoanStrategy()
        request = make_request(750, employment_status="UNEMPLOYED")
        result = strategy.evaluate(request)

        assert result.status == "REJECTED"
        assert result.interest_rate is None
        assert "not eligible" in result.reason

    def test_evaluate_rejected_for_retired(self):
        """Test that RETIRED applicants are rejected."""
        strategy = DefaultLoanStrategy()
        request = make_request(750, employment_status="RETIRED")
        result = strategy.evaluate(request)

        assert result.status == "REJECTED"


class TestLoanDecisionEngine:
    """Tests for LoanDecisionEngine."""

    def test_routes_salaried_to_salaried_strategy(self):
        """Test that SALARIED requests are routed to SalariedLoanStrategy."""
        engine = LoanDecisionEngine(
            strategies=[
                SalariedLoanStrategy(),
                SelfEmployedLoanStrategy(),
                DefaultLoanStrategy(),
            ]
        )
        request = make_request(780, employment_status="SALARIED")
        result = engine.evaluate(request)

        # SalariedLoanStrategy gives 7.5% for 780 credit
        assert result.status == "APPROVED"
        assert result.interest_rate == Decimal("7.5")

    def test_routes_self_employed_to_self_employed_strategy(self):
        """Test that SELF_EMPLOYED requests are routed to SelfEmployedLoanStrategy."""
        engine = LoanDecisionEngine(
            strategies=[
                SalariedLoanStrategy(),
                SelfEmployedLoanStrategy(),
                DefaultLoanStrategy(),
            ]
        )
        request = make_request(780, employment_status="SELF_EMPLOYED")
        result = engine.evaluate(request)

        # SelfEmployedLoanStrategy gives 9.0% (7.5% + 1.5%) for 780 credit
        assert result.status == "APPROVED"
        assert result.interest_rate == Decimal("9.0")

    def test_routes_unemployed_to_default_strategy(self):
        """Test that UNEMPLOYED requests are routed to DefaultLoanStrategy."""
        engine = LoanDecisionEngine(
            strategies=[
                SalariedLoanStrategy(),
                SelfEmployedLoanStrategy(),
                DefaultLoanStrategy(),
            ]
        )
        request = make_request(750, employment_status="UNEMPLOYED")
        result = engine.evaluate(request)

        # DefaultLoanStrategy rejects all
        assert result.status == "REJECTED"
        assert result.interest_rate is None

    def test_raises_error_when_no_strategy_matches(self):
        """Test that ValueError is raised when no strategy matches."""
        engine = LoanDecisionEngine(strategies=[SalariedLoanStrategy()])
        request = make_request(750, employment_status="UNEMPLOYED")

        with pytest.raises(ValueError, match="No strategy found"):
            engine.evaluate(request)

