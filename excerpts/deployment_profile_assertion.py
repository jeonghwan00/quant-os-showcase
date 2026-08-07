# Excerpt: app/config.py (private Quant OS repo)
#
# The deployed profile fails closed at startup: if any trading capability is
# flagged on, the process refuses to boot. There is no code path where the
# server "accidentally" trades — enabling orders requires a deliberate,
# reviewed change to the deployment profile itself.


def _validate_deployment_profile(self) -> None:
    if self.deployment_profile != "private_prod":
        return
    required_false = {
        "LIVE_TRADING_ENABLED": self.live_trading_enabled,
        "ORDER_SUBMISSION_ENABLED": self.order_submission_enabled,
        "AUTONOMOUS_TRADING_ENABLED": self.autonomous_trading_enabled,
        "PAPER_TEST_ORDER_ENABLED": self.paper_test_order_enabled,
        "PAPER_SOAK_ENABLED": self.paper_soak_enabled,
    }
    violations = [name for name, value in required_false.items() if value]
    if violations:
        raise ValueError(
            "DEPLOYMENT_PROFILE=private_prod requires all trading flags false; "
            f"violations: {violations}"
        )
    if self.trading_mode != TradingMode.PAPER:
        raise ValueError("DEPLOYMENT_PROFILE=private_prod requires TRADING_MODE=paper")
