"""Cross-module integration: use the chart adapter contract, with transport mocked."""
from datetime import date
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from Financial_Data.Equities.Korea.KIS.collection import ChartClient
from Trading_Systems.Data_Collection.daily import collect_date, read_bars


class ChartAdapterTest(TestCase):
    def test_daily_uses_exact_financial_data_chart_contract(self):
        day = date(2024, 1, 8)
        symbol = "000001"
        response = {"rt_cd": "0", "output2": [{
            "stck_bsop_date": "20240108", "stck_oprc": "100", "stck_hgpr": "101",
            "stck_lwpr": "99", "stck_clpr": "100", "acml_vol": "20",
        }]}
        with TemporaryDirectory() as tmp, patch("socket.socket", side_effect=AssertionError("No network")):
            client = ChartClient("demo")
            database = Path(tmp) / "daily.sqlite"
            with patch.object(client, "fetch", return_value=response) as mocked_fetch:
                result = collect_date(client, database, day, [symbol],
                                      session_is_closed=lambda _: True, adjusted=True)
            mocked_fetch.assert_called_once_with(symbol, day, day, "adjusted")
            self.assertEqual(result["inserted"], 1)
            self.assertEqual(read_bars(database, symbol, price_type="adjusted")[0].close, 100)
