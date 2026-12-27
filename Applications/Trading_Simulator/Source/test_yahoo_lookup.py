"""Offline tests for discovery, exact confirmation, and provider-search contract."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from types import SimpleNamespace

from test_yahoo import FIRST, LAST, TODAY, DAYS, dataset
from yahoo_lookup import search_tickers, preview_tickers, append_tickers, display_name, provider_search
from yahoo_builder import confirmed_identity, build_dataset


def quote(ticker, exchange, kind="EQUITY", name="Test Company"):
    return {"symbol": ticker, "exchange": exchange, "quoteType": kind,
            "shortname": name, "longname": name, "exchDisp": exchange}


def history(ticker, market):
    frame, meta=dataset(ticker,market)
    code={"US":"NMS","KR":"KOE" if ticker.endswith(".KQ") else "KSC","JP":"JPX"}[market]
    meta.update(longName=f"Company {ticker}",shortName=ticker,exchangeName=code,fullExchangeName=code)
    return frame,meta


class LookupTest(unittest.TestCase):
    def test_authorization_and_query(self):
        fetch=Mock(return_value=[])
        for query,authorized in (("Apple",False),("",True),("a"*121,True),("A\nB",True)):
            with self.assertRaises(ValueError):
                search_tickers(query,authorized=authorized,fetch=fetch)
        fetch.assert_not_called()
        self.assertEqual(search_tickers(" 삼성전자 ",authorized=True,fetch=fetch),[])
        fetch.assert_called_once_with("삼성전자")

    def test_search_api_contract(self):
        search=Mock(return_value=SimpleNamespace(quotes=[]))
        with patch.dict("sys.modules",{"yfinance":SimpleNamespace(Search=search)}):
            self.assertEqual(provider_search("Apple"),[])
        args=search.call_args
        self.assertEqual(args.args,("Apple",))
        self.assertEqual(args.kwargs["news_count"],0)
        self.assertFalse(args.kwargs["enable_fuzzy_query"])
        self.assertEqual(args.kwargs["timeout"],20)

    def test_filter_dedup_and_order(self):
        rows=[quote("AAPL","NMS"),quote("AAPL","NMS"),quote("005930.KS","KSC"),quote("247540.KQ","KOE"),
              quote("7203.T","JPX"),quote("SPY","PCX","ETF"),quote("BRK-B","NYQ"),
              quote("005930.KS","KOE"),quote("ABC","FRA"),quote("BABA","NYQ","FUTURE"),
              quote("BTC-USD","CCC","CRYPTOCURRENCY"),quote("VOD.L","LSE"),quote("MSFT","",name=""),
              quote("AAPL MSFT","NMS"),None]
        results=search_tickers("test",authorized=True,fetch=lambda q:rows)
        self.assertEqual([x["ticker"] for x in results],["AAPL","005930.KS","247540.KQ","7203.T","SPY","BRK-B","ABC","VOD.L"])
        self.assertEqual(results[4]["instrument_type"],"ETF")

    def test_add_selection_and_share_class_display(self):
        self.assertEqual(append_tickers("aapl,005930.ks",["AAPL","005935.KS","005935.KS"]),"AAPL, 005930.KS, 005935.KS")
        self.assertEqual(append_tickers("",["7203.T"]),"7203.T")
        self.assertEqual(display_name({"name":"Samsung Electronics","short_name":"SamsungElec(1P)"}),
                         "Samsung Electronics (SamsungElec(1P))")
        self.assertEqual(display_name({"name":"Apple","short_name":"apple"}),"Apple")
        with self.assertRaises(ValueError):
            append_tickers("^GSPC",["AAPL"])
        with self.assertRaises(ValueError):
            append_tickers(",".join("T"+str(i) for i in range(50)),["AAPL"])

    def test_preview_strict_identity(self):
        called=[]
        def fetch(t):
            called.append(t);return history(t,{"AAPL":"US","005930.KS":"KR","7203.T":"JP"}[t])[1]
        with self.assertRaises(ValueError):
            preview_tickers("AAPL",fetch=fetch)
        self.assertEqual(called,[])
        result=preview_tickers("AAPL,005930.KS,7203.T",authorized=True,fetch=fetch)
        self.assertEqual(list(result),["AAPL","005930.KS","7203.T"])
        self.assertEqual(result["005930.KS"]["exchange"],"KSC")
        for changes in ({"symbol":"MSFT"},{"currency":"KRW"},{"exchangeTimezoneName":"Asia/Seoul"},
                        {"instrumentType":"INDEX"},{"exchangeName":""},{"longName":"","shortName":""}):
            with self.assertRaisesRegex(ValueError,"Could not confirm AAPL"):
                preview_tickers("AAPL",authorized=True,fetch=lambda t:{**history(t,"US")[1],**changes})
        with self.assertRaisesRegex(ValueError,"Could not confirm 005930.KS"):
            preview_tickers("005930.KS",authorized=True,fetch=lambda t:{**history(t,"KR")[1],"exchangeName":"KOE"})

    def test_preview_error_no_partial_selection(self):
        def fetch(t):
            if t=="MSFT": raise RuntimeError("secret cookie")
            return history(t,"US")[1]
        with self.assertRaisesRegex(ValueError,"Could not confirm MSFT") as exc:
            preview_tickers("AAPL,MSFT",authorized=True,fetch=fetch)
        self.assertNotIn("secret",str(exc.exception))

    def test_confirmed_build_and_identity_drift(self):
        identities=preview_tickers("AAPL",authorized=True,fetch=lambda t:history(t,"US")[1])
        import json
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            base=dict(authorized=True,confirmed=identities,calendar=lambda *_:DAYS,today=TODAY,progress=lambda _:None)
            fetch=Mock(side_effect=AssertionError("must not fetch"))
            with self.assertRaisesRegex(ValueError,"ticker list changed"):
                build_dataset("MSFT",str(FIRST),str(LAST),root,fetch=fetch,**base)
            fetch.assert_not_called()
            f,m=history("AAPL","US")
            with self.assertRaisesRegex(ValueError,"No dataset created"):
                build_dataset("AAPL",str(FIRST),str(LAST),root,fetch=lambda *_:(f,{**m,"longName":"Changed company"}),**base)
            self.assertFalse(list(root.rglob("*.dune")))
            failed=json.loads(next(root.rglob("coverage.report.json")).read_text())
            self.assertIn("identity changed",failed["assets"]["AAPL"]["reason"])
            p=build_dataset("AAPL",str(FIRST),str(LAST),root,fetch=lambda *_:(f,m),**base)
            r=json.loads((p.parent/"coverage.report.json").read_text())
            self.assertEqual(r["assets"]["AAPL"]["confirmed_identity"],identities["AAPL"])


if __name__=="__main__":
    unittest.main()
