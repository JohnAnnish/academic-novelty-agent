import unittest
from report_text import normalize_report


class ReportTextTests(unittest.TestCase):
    def test_provider_blocks_are_filtered(self):
        self.assertEqual(normalize_report([{"type": "reasoning", "text": "internal"},
                                           {"type": "text", "text": "Report"}, "Conclusion"]),
                         "Report\n\nConclusion")

    def test_no_text_is_rejected(self):
        with self.assertRaises(ValueError):
            normalize_report([{"type": "tool_call", "text": "private"}])

    def test_excessive_block_count_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "too many"):
            normalize_report(["x"] * 101)

    def test_excessive_report_text_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "maximum supported length"):
            normalize_report("x" * 100001)

    def test_aggregate_list_size_is_checked_before_joining(self):
        with self.assertRaisesRegex(ValueError, "maximum supported length"):
            normalize_report(["x" * 60000, "y" * 40001])

    def test_list_separator_counts_toward_report_limit(self):
        with self.assertRaisesRegex(ValueError, "maximum supported length"):
            normalize_report(["x" * 50000, "y" * 49999])


    def test_oversized_single_block_is_rejected_before_trimming(self):
        with self.assertRaisesRegex(ValueError, "maximum supported length"):
            normalize_report([" " * 100001])
