import unittest
from src.viral_cuts.srt_utils import generate_srt_content, format_timestamp

class TestSRTGeneration(unittest.TestCase):
    def test_format_timestamp(self):
        self.assertEqual(format_timestamp(0), "00:00:00,000")
        self.assertEqual(format_timestamp(1.5), "00:00:01,500")
        self.assertEqual(format_timestamp(61.001), "00:01:01,001")
        self.assertEqual(format_timestamp(3661.999), "01:01:01,999")

    def test_generate_srt_content(self):
        segments = [
            {'start': 0.0, 'end': 5.0, 'text': 'Intro'},
            {'start': 5.0, 'end': 10.0, 'text': 'Part 1'},
            {'start': 10.0, 'end': 15.0, 'text': 'Part 2'},
            {'start': 15.0, 'end': 20.0, 'text': 'Outro'}
        ]
        
        # Clip from 5.0 to 15.0 (should include Part 1 and Part 2)
        srt = generate_srt_content(segments, 5.0, 15.0)
        
        expected = (
            "1\n"
            "00:00:00,000 --> 00:00:05,000\n"
            "Part 1\n\n"
            "2\n"
            "00:00:05,000 --> 00:00:10,000\n"
            "Part 2\n\n"
        )
        
        self.assertEqual(srt, expected)
        
    def test_partial_overlap(self):
        segments = [
            {'start': 0.0, 'end': 10.0, 'text': 'Long segment'}
        ]
        
        # Clip from 2.0 to 8.0 (should crop the segment)
        srt = generate_srt_content(segments, 2.0, 8.0)
        
        expected = (
            "1\n"
            "00:00:00,000 --> 00:00:06,000\n"
            "Long segment\n\n"
        )
        
        self.assertEqual(srt, expected)

if __name__ == '__main__':
    unittest.main()
