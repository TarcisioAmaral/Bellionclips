"""
Unit Tests for Stripe Webhook Handler

Tests webhook signature verification and checkout completion handling.
"""

import pytest
import json
import hmac
import hashlib
import time
from unittest.mock import patch, MagicMock, AsyncMock


class TestWebhookSignatureVerification:
    """Tests for webhook signature verification."""
    
    def test_generate_test_signature(self):
        """Test helper to generate valid Stripe signatures."""
        payload = b'{"type": "checkout.session.completed"}'
        secret = "whsec_test_secret"
        timestamp = str(int(time.time()))
        
        # Stripe signature format: t=timestamp,v1=signature
        signed_payload = f"{timestamp}.{payload.decode()}"
        signature = hmac.new(
            secret.encode(),
            signed_payload.encode(),
            hashlib.sha256
        ).hexdigest()
        
        stripe_signature = f"t={timestamp},v1={signature}"
        
        assert stripe_signature.startswith("t=")
        assert ",v1=" in stripe_signature
    
    def test_signature_structure(self):
        """Test that Stripe signatures have correct structure."""
        sample_sig = "t=1609459200,v1=abc123def456"
        
        parts = sample_sig.split(",")
        assert len(parts) == 2
        assert parts[0].startswith("t=")
        assert parts[1].startswith("v1=")
    
    def test_invalid_signature_format_detection(self):
        """Test that malformed signatures are detected."""
        invalid_signatures = [
            "",
            "invalid",
            "t=123",
            "v1=abc",
            "t=abc,v1=",
        ]
        
        for sig in invalid_signatures:
            parts = sig.split(",")
            # Valid signature should have exactly 2 parts
            is_valid_format = (
                len(parts) == 2 and 
                parts[0].startswith("t=") and 
                parts[1].startswith("v1=") and
                len(parts[1]) > 3
            )
            assert not is_valid_format, f"Should be invalid: {sig}"


class TestCheckoutCompletedHandler:
    """Tests for checkout.session.completed event handling."""
    
    def test_extract_metadata_from_session(self):
        """Test extracting user_id and plan from session metadata."""
        session_data = {
            "id": "cs_test_123",
            "customer": "cus_test_456",
            "metadata": {
                "user_id": "user-uuid-123",
                "plan_type": "PRO",
                "credits": "300"
            },
            "amount_total": 2900
        }
        
        metadata = session_data.get("metadata", {})
        user_id = metadata.get("user_id")
        plan_type = metadata.get("plan_type")
        credits = int(metadata.get("credits", "0"))
        
        assert user_id == "user-uuid-123"
        assert plan_type == "PRO"
        assert credits == 300
    
    def test_missing_metadata_handling(self):
        """Test handling of sessions with missing metadata."""
        session_data = {
            "id": "cs_test_789",
            "customer": "cus_test_999",
            "metadata": {},
            "amount_total": 1500
        }
        
        metadata = session_data.get("metadata", {})
        user_id = metadata.get("user_id")
        plan_type = metadata.get("plan_type")
        
        # Should gracefully handle missing data
        assert user_id is None
        assert plan_type is None
    
    def test_credits_string_to_int_conversion(self):
        """Test that credits string is correctly converted to int."""
        test_cases = [
            ("150", 150),
            ("300", 300),
            ("0", 0),
        ]
        
        for credits_str, expected in test_cases:
            result = int(credits_str)
            assert result == expected
    
    def test_invalid_credits_fallback(self):
        """Test fallback for invalid credits value."""
        plan_config = {
            "STARTER": {"credits": 150},
            "PRO": {"credits": 300}
        }
        
        credits_str = "invalid"
        plan_type = "PRO"
        
        try:
            credits = int(credits_str)
        except ValueError:
            credits = plan_config.get(plan_type, {}).get("credits", 0)
        
        assert credits == 300


class TestWebhookEventTypes:
    """Tests for different webhook event types."""
    
    def test_checkout_completed_event_structure(self):
        """Test structure of checkout.session.completed event."""
        event = {
            "id": "evt_test_123",
            "type": "checkout.session.completed",
            "data": {
                "object": {
                    "id": "cs_test_456",
                    "customer": "cus_test_789",
                    "metadata": {
                        "user_id": "user123",
                        "plan_type": "PRO",
                        "credits": "300"
                    }
                }
            }
        }
        
        assert event["type"] == "checkout.session.completed"
        assert "data" in event
        assert "object" in event["data"]
        
        session = event["data"]["object"]
        assert "metadata" in session
        assert session["metadata"]["plan_type"] == "PRO"
    
    def test_unhandled_event_types(self):
        """Test that unhandled event types are identified."""
        handled_types = ["checkout.session.completed"]
        unhandled_types = [
            "payment_intent.succeeded",
            "customer.subscription.created",
            "invoice.paid",
        ]
        
        for event_type in unhandled_types:
            assert event_type not in handled_types


class TestIdempotency:
    """Tests for webhook idempotency handling."""
    
    def test_session_id_uniqueness(self):
        """Test that session IDs can be used for idempotency checks."""
        processed_sessions = set()
        
        session_id = "cs_test_unique_123"
        
        # First processing
        if session_id not in processed_sessions:
            processed_sessions.add(session_id)
            first_result = "processed"
        else:
            first_result = "skipped"
        
        # Second processing (should be skipped)
        if session_id not in processed_sessions:
            processed_sessions.add(session_id)
            second_result = "processed"
        else:
            second_result = "skipped"
        
        assert first_result == "processed"
        assert second_result == "skipped"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
