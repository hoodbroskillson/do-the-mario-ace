"""Checks that need no private inputs or external Python packages."""
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


class Distribution(unittest.TestCase):
    def test_source_only(self):
        names = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
        for name in filter(None, names):
            path = ROOT / name
            self.assertTrue(path.suffix in {".py", ".rs", ".txt", ".md"} or
                            name in {".gitignore", ".gitattributes"}, name)
            self.assertNotIn("build", path.parts[len(ROOT.parts):])
            self.assertNotIn("\0", path.read_text(encoding="utf8"), name)
        for name in ("inputs/test.nes", "clip.mp4", "build/track.txt", "build/Do-the-Mario.rnm",
                     "raw.pads", "local.r08", "music.wav", "build/dac.bin"):
            subprocess.run(["git", "check-ignore", "-q", name], cwd=ROOT, check=True)

    def test_no_show_events(self):
        def read(name):
            return (DATA / name).read_text().splitlines()
        setup, ending = read("setup.txt"), read("ending.txt")
        self.assertEqual((len(setup),len(ending)), (3258,4140))
        self.assertLess(max(int(x.split()[1]) for x in setup),104795232)
        self.assertGreater(min(int(x.split()[1]) for x in ending),194287654)
        route = read("route.txt")
        self.assertEqual(route.index("@frames"),3507)
        self.assertEqual(len(route),7879-3028+1)
        self.assertEqual(len(bytes.fromhex((DATA/"intro.txt").read_text())),6970)
        self.assertEqual(len(bytes.fromhex((DATA/"outro.txt").read_text())),2640)
        self.assertEqual(len(read("credits.txt")),32)
        self.assertEqual(len(read("cadence.txt")[0]),336)
        for a,b in ((325,580),(583,584),(587,2667)):
            self.assertTrue(all(line[14:22]=="........" for line in setup[a:b]))


if __name__ == "__main__":
    unittest.main()
