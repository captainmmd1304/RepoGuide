from payments.settings import RETRY_LIMIT


class TransientGatewayError(Exception):
    """The gateway may succeed if the worker tries again."""


def charge_payment(payment_id, charge):
    for attempt in range(RETRY_LIMIT + 1):
        try:
            return charge(payment_id)
        except TransientGatewayError:
            if attempt == RETRY_LIMIT:
                raise
