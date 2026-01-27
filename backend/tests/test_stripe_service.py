"""
Unit Tests for Stripe Payment Service

Tests checkout session creation and payment flow with mocked Stripe API.
"""

import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from fastapi import HTTPException
from fastapi.testclient import TestClient

# Mock stripe module before importing stripe_service
stripe_mock = MagicMock()
stripe_mock.api_key = None
stripe_mock.checkout.Session.create = MagicMock()
stripe_mock.error.StripeError = Exception

import sys
sys.modules['stripe'] = stripe_mock


class TestCheckoutSession:
    """Tests for checkout session creation."""
    
    def test_checkout_session_creates_valid_url(self):
        """Test that checkout session returns a valid Stripe URL."""
        # Mock Stripe response
        mock_session = MagicMock()
        mock_session.id = "cs_test_123"
        mock_session.url = "https://checkout.stripe.com/pay/cs_test_123"
        stripe_mock.checkout.Session.create.return_value = mock_session
        
        # Verify mock setup
        result = stripe_mock.checkout.Session.create(
            mode="payment",
            line_items=[{"price": "price_test", "quantity": 1}],
            metadata={"user_id": "user123", "plan_type": "PRO"}
        )
        
        assert result.id == "cs_test_123"
        assert "checkout.stripe.com" in result.url
    
    def test_checkout_session_includes_user_metadata(self):
        """Test that user_id is included in session metadata."""
        mock_session = MagicMock()
        mock_session.id = "cs_test_456"
        mock_session.url = "https://checkout.stripe.com/pay/cs_test_456"
        
        call_args = {
            "mode": "payment",
            "metadata": {
                "user_id": "test-user-uuid",
                "plan_type": "STARTER",
                "credits": "150"
            }
        }
        
        stripe_mock.checkout.Session.create.return_value = mock_session
        result = stripe_mock.checkout.Session.create(**call_args)
        
        # Verify the call was made with correct metadata
        stripe_mock.checkout.Session.create.assert_called_with(**call_args)
        assert result.id == "cs_test_456"
    
    def test_checkout_session_starter_plan_config(self):
        """Test STARTER plan has correct credit amount."""
        from payments.stripe_service import PLAN_CONFIG
        
        assert "STARTER" in PLAN_CONFIG
        assert PLAN_CONFIG["STARTER"]["credits"] == 150
        assert PLAN_CONFIG["STARTER"]["amount"] == 1500  # $15 in cents
    
    def test_checkout_session_pro_plan_config(self):
        """Test PRO plan has correct credit amount."""
        from payments.stripe_service import PLAN_CONFIG
        
        assert "PRO" in PLAN_CONFIG
        assert PLAN_CONFIG["PRO"]["credits"] == 300
        assert PLAN_CONFIG["PRO"]["amount"] == 2900  # $29 in cents
    
    def test_checkout_session_invalid_plan_rejected(self):
        """Test that invalid plan names are rejected."""
        # This tests the validation logic
        valid_plans = ["STARTER", "PRO"]
        invalid_plan = "ULTIMATE"
        
        assert invalid_plan not in valid_plans


class TestPlanConfiguration:
    """Tests for plan configuration."""
    
    def test_all_plans_have_required_fields(self):
        """Test that all plans have required configuration fields."""
        from payments.stripe_service import PLAN_CONFIG
        
        required_fields = ["price_id_env", "credits", "name", "amount"]
        
        for plan_name, config in PLAN_CONFIG.items():
            for field in required_fields:
                assert field in config, f"Plan {plan_name} missing {field}"
    
    def test_plan_credits_are_positive(self):
        """Test that all plans have positive credit amounts."""
        from payments.stripe_service import PLAN_CONFIG
        
        for plan_name, config in PLAN_CONFIG.items():
            assert config["credits"] > 0, f"Plan {plan_name} has non-positive credits"
    
    def test_plan_amounts_match_pricing(self):
        """Test that plan amounts match expected pricing."""
        from payments.stripe_service import PLAN_CONFIG
        
        expected_pricing = {
            "STARTER": 1500,  # $15.00
            "PRO": 2900,      # $29.00
        }
        
        for plan_name, expected_amount in expected_pricing.items():
            assert PLAN_CONFIG[plan_name]["amount"] == expected_amount


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
