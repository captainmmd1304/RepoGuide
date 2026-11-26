import unittest
from unittest.mock import Mock

from payments.worker import TransientGatewayError, charge_payment


class ChargePaymentTest(unittest.TestCase):
    def test_stops_at_retry_limit(self):
        charge = Mock(side_effect=TransientGatewayError("gateway unavailable"))
        with self.assertRaises(TransientGatewayError):
            charge_payment("payment-1", charge)
        self.assertEqual(charge.call_count, 3)

    def test_returns_receipt_after_a_transient_error(self):
        charge = Mock(side_effect=[TransientGatewayError("gateway unavailable"), "receipt-1"])
        self.assertEqual(charge_payment("payment-1", charge), "receipt-1")
        self.assertEqual(charge.call_count, 2)

    def test_does_not_retry_a_permanent_error(self):
        charge = Mock(side_effect=ValueError("payment rejected"))
        with self.assertRaises(ValueError):
            charge_payment("payment-1", charge)
        charge.assert_called_once_with("payment-1")
