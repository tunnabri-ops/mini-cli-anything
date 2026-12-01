"""Tests for mini CLI-Anything — stdlib unittest only, no network."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from cli_anything.generator import generate_cli, generate_skill
from cli_anything.runner import run_command
from cli_anything.spec import load_all_specs


class SpecTests(unittest.TestCase):
    def test_five_apps_load_and_validate(self):
        specs = load_all_specs()
        self.assertEqual(
            [s.name for s in specs],
            ["audacity", "gimp", "libreoffice", "obs", "vlc"],
        )
        for spec in specs:
            self.assertEqual(spec.validate(), [], f"{spec.name}: {spec.validate()}")

    def test_every_command_has_real_binary_and_args(self):
        for spec in load_all_specs():
            for cmd in spec.commands:
                self.assertTrue(cmd.argv or cmd.pipe_lines, cmd.name)


class DryRunTests(unittest.TestCase):
    def test_libreoffice_convert_argv_is_exact(self):
        spec = next(s for s in load_all_specs() if s.name == "libreoffice")
        result = run_command(
            spec, "convert",
            {"input": "report.docx", "format": "pdf", "outdir": "out"},
            dry_run=True,
        )
        self.assertTrue(result.ok)
        self.assertEqual(
            result.argv,
            ["soffice", "--headless", "--convert-to", "pdf",
             "--outdir", "out", "report.docx"],
        )

    def test_vlc_transcode_argv(self):
        spec = next(s for s in load_all_specs() if s.name == "vlc")
        result = run_command(
            spec, "to-mp4", {"input": "clip.mkv", "output": "clip.mp4"},
            dry_run=True,
        )
        self.assertIn("cvlc", result.argv)
        self.assertIn("clip.mkv", result.argv)
        self.assertIn("clip.mp4", result.argv[-2])

    def test_gimp_resize_argv_contains_script_fu(self):
        spec = next(s for s in load_all_specs() if s.name == "gimp")
        result = run_command(
            spec, "resize",
            {"input": "a.png", "output": "b.png", "width": "800"},
            dry_run=True,
        )
        self.assertIn("gimp-image-scale", " ".join(result.argv))

    def test_obs_start_recording_argv(self):
        spec = next(s for s in load_all_specs() if s.name == "obs")
        result = run_command(spec, "start-recording", {}, dry_run=True)
        self.assertEqual(result.argv, ["obs-cli", "recording", "start"])

    def test_audacity_pipe_text_is_exact(self):
        spec = next(s for s in load_all_specs() if s.name == "audacity")
        result = run_command(
            spec, "normalize", {"output": "/tmp/out.mp3"}, dry_run=True)
        self.assertEqual(
            result.pipe_text,
            "SelectAll:\nNormalize: PeakLevel=-1\n"
            "Export2: Filename=/tmp/out.mp3 NumChannels=2\n",
        )


class HonestyTests(unittest.TestCase):
    def test_missing_binary_fails_clearly_not_fake_success(self):
        spec = next(s for s in load_all_specs() if s.name == "vlc")
        if shutil.which("cvlc"):
            self.skipTest("cvlc is installed here")
        result = run_command(spec, "play", {"input": "x.mp4"})
        self.assertFalse(result.ok)
        self.assertEqual(result.returncode, 127)
        self.assertIn("not installed", result.stderr)


class GeneratorTests(unittest.TestCase):
    def test_generated_cli_runs_dry_run(self):
        specs = {s.name: s for s in load_all_specs()}
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "generated"
            out.mkdir()
            cli = out / "libreoffice.py"
            cli.write_text(generate_cli(specs["libreoffice"]), encoding="utf-8")
            # mirror the real layout: cli_anything/ must sit beside generated/
            (Path(tmp) / "cli_anything").symlink_to(
                ROOT / "cli_anything", target_is_directory=True)
            proc = subprocess.run(
                [sys.executable, str(cli), "--dry-run", "convert", "a.docx"],
                capture_output=True, text=True, cwd=ROOT,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("soffice --headless --convert-to pdf", proc.stdout)

    def test_skill_md_names_every_command(self):
        for spec in load_all_specs():
            skill = generate_skill(spec)
            for cmd in spec.commands:
                self.assertIn(cmd.name, skill)
            self.assertIn("never claim the command ran", skill)

    def test_hub_list_shows_five_apps(self):
        proc = subprocess.run(
            [sys.executable, "-m", "cli_anything.cli", "list"],
            capture_output=True, text=True, cwd=ROOT,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        for name in ("libreoffice", "gimp", "obs", "audacity", "vlc"):
            self.assertIn(name, proc.stdout)


class LiveLibreOfficeTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("soffice"), "soffice not installed")
    def test_convert_txt_to_pdf_for_real(self):
        spec = next(s for s in load_all_specs() if s.name == "libreoffice")
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "sample.txt"
            src.write_text("Hello from mini CLI-Anything.\n", encoding="utf-8")
            result = run_command(
                spec, "convert",
                {"input": str(src), "format": "pdf", "outdir": tmp},
            )
            pdf = Path(tmp) / "sample.pdf"
            self.assertTrue(result.ok, result.stderr)
            self.assertTrue(pdf.exists())
            self.assertTrue(pdf.read_bytes().startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
