from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from Trading_Systems.common import KST
from Trading_Systems.Data_Collection.daily import DailyBar, collect_date, parse_daily_response, read_bars
from Trading_Systems.Market_Analytics.features import price_features
from Trading_Systems.Order_Execution.orders import Journal, SimulatedBroker, Ticket, classify_kis_order
from Trading_Systems.Portfolio_Monitoring.account import AccountSnapshot, Position, Quote, marked_value
from Trading_Systems.Portfolio_Rebalancing.planner import build_plan
from Trading_Systems.System_Monitoring.health import assess
from Trading_Systems.demo import SyntheticQuotes, main

DAY = date(2024, 1, 8)
NOW = datetime(2024, 1, 9, 8, 30, tzinfo=KST)
SYMBOL = "000001"


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.database = Path(self.tmp.name) / "offline.sqlite"
        self.network = patch("socket.socket", side_effect=AssertionError("Network prohibited"))
        self.network.start()

    def tearDown(self):
        self.network.stop()
        self.tmp.cleanup()

    def collect(self, client=None, **kwargs):
        return collect_date(client or SyntheticQuotes(), self.database, DAY, [SYMBOL],
                            session_is_closed=lambda d: d == DAY, **kwargs)

    def ticket(self, ident="sim-1"):
        return Ticket(ident, SYMBOL, "BUY", 2, Decimal("100"))

    def account(self, cash="1000", power="1000", held=2, sellable=2):
        return AccountSnapshot(NOW, Decimal(cash), Decimal(power), (Position(SYMBOL, held, sellable),))

    def test_daily_duplicate_no_extra_rows(self):
        self.assertEqual(self.collect()["inserted"], 1)
        self.assertEqual(self.collect()["unchanged"], 1)
        self.assertEqual(len(read_bars(self.database, SYMBOL)), 1)
        self.assertEqual(self.collect(adjusted=True)["inserted"], 1)
        self.assertEqual(len(read_bars(self.database, SYMBOL, price_type="adjusted")), 1)

    def test_daily_closed_session_required(self):
        with self.assertRaises(ValueError):
            collect_date(SyntheticQuotes(), self.database, DAY, [SYMBOL], session_is_closed=lambda _: False)
        self.assertFalse(self.database.exists())

    def test_daily_source_and_security_mismatch_rejected(self):
        self.collect()
        external = SyntheticQuotes()
        external.environment = "demo"
        with self.assertRaises(ValueError):
            self.collect(external)
        row = dict(stck_bsop_date="20240108", stck_oprc="100", stck_hgpr="101",
                   stck_lwpr="99", stck_clpr="100", acml_vol="10")
        with self.assertRaises(ValueError):
            parse_daily_response({"rt_cd": "0", "output1": {"stck_shrn_iscd": "000002"},
                                  "output2": [row]}, SYMBOL, DAY, "original")
        self.assertEqual(len(read_bars(self.database, SYMBOL)), 1)

    def test_daily_conflicting_revisions_rejected(self):
        self.collect()

        class Revision(SyntheticQuotes):
            def get(self, **kwargs):
                data = super().get(**kwargs)
                data["output2"][0]["stck_clpr"] = "109"
                return data
        with self.assertRaises(ValueError):
            self.collect(Revision())
        self.assertEqual(read_bars(self.database, SYMBOL)[0].close, 108)

    def test_daily_missing_row_leaves_database_untouched(self):
        class Partial(SyntheticQuotes):
            def get(self, **kwargs):
                if kwargs["params"]["FID_INPUT_ISCD"] == "000002":
                    return {"rt_cd": "0", "output2": []}
                return super().get(**kwargs)
        with self.assertRaises(ValueError):
            collect_date(Partial(), self.database, DAY, [SYMBOL, "000002"],
                         session_is_closed=lambda _: True)
        self.assertFalse(self.database.exists())

    def test_daily_wrong_date_nonfinite_ohlc_duplicates(self):
        row = dict(stck_bsop_date="20240108", stck_oprc="100", stck_hgpr="101",
                   stck_lwpr="99", stck_clpr="100", acml_vol="10")
        for patch_values in ({"stck_bsop_date": "20240109"}, {"stck_clpr": "NaN"},
                             {"stck_clpr": "105"}, {"acml_vol": "-1"}, {"acml_vol": "1.5"}):
            with self.subTest(patch_values=patch_values), self.assertRaises(ValueError):
                parse_daily_response({"rt_cd": "0", "output2": [{**row, **patch_values}]},
                                     SYMBOL, DAY, "original")
        with self.assertRaises(ValueError):
            parse_daily_response({"rt_cd": "0", "output2": [row, {**row, "stck_clpr": "101"}]},
                                 SYMBOL, DAY, "original")

    def test_features_use_exact_sessions_and_price_type(self):
        sessions = [DAY + timedelta(days=i) for i in range(253)]
        bars = [DailyBar(SYMBOL, d, "original", 100+i, 101+i, 99+i, 100+i, 10)
                for i, d in enumerate(sessions)]
        features = price_features(bars, expected_sessions=sessions, as_of=sessions[-1])
        self.assertAlmostEqual(features["return_12m"], 2.52)
        self.assertEqual(features["positive_lookback_fraction_12m"], 1)
        with self.assertRaises(ValueError):
            price_features(bars[:20] + bars[21:], expected_sessions=sessions, as_of=sessions[-1])
        with self.assertRaises(ValueError):
            price_features(bars, expected_sessions=sessions, as_of=sessions[-2])

    def test_read_only_plan_blocks_funding_and_omitted_holdings(self):
        account = self.account(cash="30", power="30")
        quotes = {SYMBOL: Quote("100", NOW), "000002": Quote("50", NOW)}
        with self.assertRaises(ValueError):
            build_plan(account, quotes, {"000002": Decimal("1")}, now=NOW)
        plan = build_plan(account, quotes, {SYMBOL: Decimal("0"), "000002": Decimal("1")},
                          now=NOW, buy_limits={"000002": 10})
        self.assertIn("insufficient_cash_or_buying_power", plan["issues"])
        self.assertFalse(plan["submission_allowed"])
        self.assertEqual(plan["status"], "BLOCKED")

    def test_read_only_plan_valid_and_fresh(self):
        account = self.account()
        quotes = {SYMBOL: Quote("100", NOW)}
        plan = build_plan(account, quotes, {SYMBOL: Decimal("0.5")}, now=NOW,
                          buy_limits={SYMBOL: 5})
        self.assertEqual(plan["intents"][0]["quantity"], 4)
        self.assertEqual(plan["status"], "READY_FOR_REVIEW")
        self.assertFalse(plan["submission_allowed"])
        self.assertEqual(marked_value(account, quotes, now=NOW, maximum_age_seconds=300)["marked_value"], 1200)
        with self.assertRaises(ValueError):
            build_plan(account, quotes, {SYMBOL: Decimal("0.5")}, now=NOW+timedelta(seconds=301))

    def test_order_rejection_and_zero_remaining_requires_evidence(self):
        row = {"ord_qty": "2", "tot_ccld_qty": "1", "rmn_qty": "0"}
        self.assertEqual(classify_kis_order(row)["state"], "NEEDS_BROKER_CONFIRMATION")
        self.assertEqual(classify_kis_order({**row, "rjct_qty": "1"})["state"], "PARTIALLY_REJECTED")
        with self.assertRaises(ValueError):
            classify_kis_order({**row, "rjct_qty": "2"})

    def test_uncertain_receipt_blocks_after_restart_then_reconcile(self):
        broker, journal = SimulatedBroker(), Journal(self.database)
        with self.assertRaises(ValueError):
            journal.submit_once(self.ticket(), broker)
        self.assertEqual(journal.submit_once(self.ticket(), broker, approved=True,
                                             simulate_lost_receipt=True), "UNKNOWN")
        reopened = Journal(self.database)
        for ident in ("sim-1", "sim-2"):
            with self.assertRaises(ValueError):
                reopened.submit_once(self.ticket(ident), broker, approved=True)
        self.assertEqual(reopened.reconcile("sim-1", SimulatedBroker()), "UNKNOWN")
        self.assertEqual(broker.submissions, 1)
        self.assertEqual(reopened.reconcile("sim-1", broker), "OPEN")
        broker.fill("sim-1", 2)
        self.assertEqual(reopened.reconcile("sim-1", broker), "FILLED")
        with self.assertRaises(ValueError):
            reopened.submit_once(self.ticket(), broker, approved=True)
        self.assertEqual(reopened.submit_once(self.ticket("sim-2"), broker, approved=True), "OPEN")

    def test_partial_fill_cancel(self):
        broker, journal = SimulatedBroker(), Journal(self.database)
        journal.submit_once(self.ticket(), broker, approved=True)
        broker.fill("sim-1", 1)
        self.assertEqual(journal.cancel("sim-1", broker, approved=True), "CANCELLED_OR_PARTIALLY_CANCELLED")

    def test_non_simulator_and_broker_spec_mismatch_block(self):
        broker, journal = SimulatedBroker(), Journal(self.database)
        with self.assertRaises(ValueError):
            journal.submit_once(self.ticket(), object(), approved=True)
        journal.submit_once(self.ticket(), broker, approved=True, simulate_lost_receipt=True)
        other = SimulatedBroker()
        other.submit(Ticket("sim-1", "000002", "SELL", 2, Decimal("100")))
        with self.assertRaises(ValueError):
            journal.reconcile("sim-1", other)
        self.assertEqual(journal.state("sim-1"), "UNKNOWN")

    def test_monitor_bounded_data_retry_and_no_order_retry(self):
        stages = dict.fromkeys(("collection", "analytics", "account_snapshot", "rebalance_review"), "COMPLETE")
        for attempts, expected in ((0, "REQUEST_DATA_RETRY"), (2, "ESCALATE_DATA_FAILURE")):
            report = assess(expected_dates=[DAY], completed_dates=[], stages=stages,
                            ticket_states={"sim-1": "UNKNOWN"}, retry_count=attempts)
            self.assertEqual(report["status"], "BLOCKED")
            self.assertEqual(report["recovery_requests"][0]["action"], expected)
            self.assertEqual(report["recovery_requests"][1]["action"], "RECONCILE_OR_REVIEW_ORDERS")
            self.assertFalse(report["order_submission_allowed"])

    def test_demo_complete(self):
        main()


if __name__ == "__main__":
    unittest.main()
