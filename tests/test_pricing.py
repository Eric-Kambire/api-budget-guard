import unittest
from decimal import Decimal

from api_budget_guard import Rates, Usage, money, read_usage, usd


class PricingTests(unittest.TestCase):
    def test_exact_usd(self):
        self.assertEqual(usd(12), 12_000_000)
        self.assertEqual(usd("0.000001"), 1)
        self.assertEqual(usd(Decimal("0.010")), 10_000)
        self.assertEqual(usd("0"), 0)
        self.assertEqual(money(1_000_000_001), "$1,000.000001")
        self.assertEqual(money(-1_050_000), "-$1.05")
        self.assertEqual(money(0), "$0.00")

    def test_usd_money_round_trip(self):
        cases = (
            ("0", 0, "$0.00"),
            ("0.000001", 1, "$0.000001"),
            ("0.010000", 10_000, "$0.01"),
            ("1.50", 1_500_000, "$1.50"),
            ("999999.999999", 999_999_999_999, "$999,999.999999"),
            # Adjacent microdollars beyond the exact integer range of a float.
            ("9007199254.740992", 2**53, "$9,007,199,254.740992"),
            ("9007199254.740993", 2**53 + 1, "$9,007,199,254.740993"),
        )
        for dollars, expected, display in cases:
            with self.subTest(dollars=dollars):
                micros = usd(dollars)
                self.assertIs(type(micros), int)
                self.assertEqual(micros, expected)
                formatted = money(micros)
                self.assertEqual(formatted, display)
                self.assertEqual(usd(formatted.removeprefix("$").replace(",", "")), expected)

    def test_reject_ambiguous_amounts(self):
        for value in (True, 0.1, "1.0000001", "1e-80", None, "-2", "NaN", "inf", "x", "1e40"):
            with self.subTest(value=value), self.assertRaises((TypeError, ValueError)):
                usd(value)

    def test_round_once_and_require_cache_rates(self):
        self.assertEqual(Rates("0.20", "0.20").cost(Usage(1, 1)), 1)
        self.assertEqual(Rates("1.50", 5).cost(Usage(10, 4)), 35)
        for usage in (Usage(1, 2, 3), Usage(0, 3, 0, 5)):
            with self.assertRaises(ValueError):
                Rates(1, 2).cost(usage)

    def test_anthropic(self):
        data = {"input_tokens": 100,
                "output_tokens": 50,
                "cache_read_input_tokens": 15,
                "cache_creation_input_tokens": 20}
        usage = read_usage("anthropic", data)
        self.assertEqual(usage, Usage(100, 50, 15, 20))
        self.assertEqual(Rates(1, 2, "0.1", "1.25").cost(usage), 227)

    def test_gemini(self):
        data = {"promptTokenCount": 105,
                "cachedContentTokenCount": 5,
                "candidatesTokenCount": 80,
                "thoughtsTokenCount": 20}
        self.assertEqual(read_usage("gemini", data), Usage(100, 100, 5))

    def test_openai_chat_and_responses(self):
        chat = {"prompt_tokens": 100,
                "completion_tokens": 20,
                "prompt_tokens_details": {"cached_tokens": 60}}
        response = {"input_tokens": 100,
                    "output_tokens": 20,
                    "input_tokens_details": {"cached_tokens": 60, "cache_write_tokens": 10}}
        self.assertEqual(read_usage("OpenAI", chat), Usage(40, 20, 60))
        self.assertEqual(read_usage("openai", response), Usage(30, 20, 60, 10))

    def test_xai_handles_reasoning_once(self):
        data = {"prompt_tokens": 100,
                "completion_tokens": 40,
                "completion_tokens_details": {"reasoning_tokens": 30}}
        self.assertEqual(read_usage("xai", dict(data, total_tokens=170)), Usage(100, 70))
        self.assertEqual(read_usage("xai", dict(data, total_tokens=140)), Usage(100, 40))
        with self.assertRaises(ValueError):
            read_usage("xai", data)
        with self.assertRaises(ValueError):
            read_usage("xai", dict(data, total_tokens=200))

    def test_invalid_responses(self):
        for name, data in [("other", {}), ("openai", None), ("anthropic", {}),
                           ("openai", {"input_tokens_details": "broken", "input_tokens": 5}),
                           ("gemini", {"promptTokenCount": 1,
                                       "cachedContentTokenCount": 2,
                                       "candidatesTokenCount": 1})]:
            with self.assertRaises((KeyError, TypeError, ValueError)):
                read_usage(name, data)
