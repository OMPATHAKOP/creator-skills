import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import caption_converter as converter


SRT = (
    "7\n00:00:01,005 --> 00:00:02,009\n  Hello, world!\n第二行 &amp; <i>text</i>\n\n"
    "8\n00:00:02,008 --> 01:02:03,004\nLong cue\n"
)


class ConverterTest(unittest.TestCase):
    def test_srt_vtt_round_trip(self):
        vtt, warnings = converter.convert(SRT, "srt", "vtt")
        self.assertEqual(warnings, [])
        self.assertTrue(vtt.startswith("WEBVTT\n\n"))
        self.assertIn("00:00:01.005 --> 00:00:02.009", vtt)
        back, warnings = converter.convert(vtt, "vtt", "srt")
        self.assertEqual(warnings, [])
        self.assertEqual(converter.parse(SRT, "srt")[0], converter.parse(back, "srt")[0])
        self.assertTrue(back.startswith("1\n"))
        self.assertIn("  Hello, world!\n第二行 &amp; <i>text</i>", back)

    def test_vtt_metadata_and_short_timestamps(self):
        vtt = ("WEBVTT sample\n\nNOTE comment\nnot a cue\n\nSTYLE\n::cue { color: red; }\n\n"
               "REGION\nid:bottom\n\nintro\n00:01.001 --> 01:02.003 line:90%\nText\n")
        srt, warnings = converter.convert(vtt, "vtt", "srt")
        self.assertEqual(srt, "1\n00:00:01,001 --> 00:01:02,003\nText\n")
        self.assertEqual(len(warnings), 6)
        for marker in ("header", "NOTE", "STYLE", "REGION", "identifier", "settings"):
            self.assertTrue(any(marker in warning for warning in warnings))

    def test_vtt_round_trip(self):
        vtt = "WEBVTT\n\n00:02.000 --> 00:05.007\nOne\nTwo\n"
        srt, _ = converter.convert(vtt, "vtt", "srt")
        back, _ = converter.convert(srt, "srt", "vtt")
        self.assertEqual(converter.parse(vtt, "vtt")[0], converter.parse(back, "vtt")[0])

    def test_bom_crlf_and_large_hours(self):
        text = "\ufeff1\r\n123:59:59,999 --> 124:00:00,001\r\nCue\r\n"
        output, _ = converter.convert(text, "srt", "vtt")
        self.assertIn("123:59:59.999 --> 124:00:00.001", output)

    def test_bad_cue_after_valid_cue_is_not_silently_dropped(self):
        for bad in ("9\ninvalid timing\ntext", "9\n00:00:60,000 --> 00:01:02,000\ntext",
                    "9\n00:00:02,000 --> 00:00:01,000\ntext",
                    "9\n00:00:02,000 --> 00:00:03,000"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                converter.convert(SRT + "\n" + bad, "srt", "vtt")

    def test_missing_separator(self):
        text = "1\n00:00:00,000 --> 00:00:01,000\nA\n2\n00:00:01,000 --> 00:00:02,000\nB"
        with self.assertRaisesRegex(ValueError, "separator"):
            converter.convert(text, "srt", "vtt")

    def test_invalid_vtt(self):
        for text in ("", "WEBVTT\n", "not vtt", "WEBVTT\n00:01.000 --> 00:02.000\nText",
                     "WEBVTT\n\n00:90.000 --> 01:32.000\nText"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                converter.convert(text, "vtt", "srt")

    def test_timestamp_map(self):
        text = ("WEBVTT\nX-TIMESTAMP-MAP=LOCAL:00:00:00.000,MPEGTS:90000\n\n"
                "00:01.000 --> 00:02.000\nText")
        with self.assertRaisesRegex(ValueError, "timestamp maps"):
            converter.convert(text, "vtt", "srt")

    def test_out_of_order(self):
        text = SRT + "\n9\n00:00:00,001 --> 00:00:00,050\nText"
        with self.assertRaisesRegex(ValueError, "nondecreasing"):
            converter.convert(text, "srt", "vtt")

    def test_cli_preserves_source_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "in.SRT"
            target = Path(directory) / "out.VTT"
            source.write_bytes(SRT.encode("utf-8"))
            output, errors = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
                self.assertEqual(converter.main([str(source), str(target)]), 0)
                original = target.read_bytes()
                self.assertEqual(converter.main([str(source), str(target)]), 2)
                self.assertEqual(target.read_bytes(), original)
                self.assertEqual(source.read_bytes(), SRT.encode("utf-8"))
            self.assertIn("Converted to", output.getvalue())
            self.assertIn("error:", errors.getvalue())

    def test_cli_invalid_input_does_not_create_destination(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "bad.srt"
            target = Path(directory) / "out.vtt"
            source.write_text("bad caption", encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(converter.main([str(source), str(target)]), 2)
            self.assertFalse(target.exists())

    def test_cli_reports_metadata_warning(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "in.vtt"
            target = Path(directory) / "out.srt"
            source.write_text("WEBVTT\n\n00:00.000 --> 00:01.000 line:0\nHello", encoding="utf-8")
            errors = io.StringIO()
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(errors):
                self.assertEqual(converter.main([str(source), str(target)]), 0)
            self.assertIn("dropped WebVTT cue settings", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
