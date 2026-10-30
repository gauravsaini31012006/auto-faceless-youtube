import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import research
import scriptwriter
from scriptwriter import write_package
from renderer import draw_scene

class ResearchTests(unittest.TestCase):
    def test_rss_parsing(self):
        xml=b"""<?xml version='1.0'?><rss><channel><item><title>New science discovery?</title><link>https://example.org/story</link><description>Research experiment</description><pubDate>Thu, 29 Oct 2026 10:00:00 GMT</pubDate></item></channel></rss>"""
        rows=research.parse_feed(xml,{"name":"Test","pillar":"science","source_type":"primary"})
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["url"],"https://example.org/story")
        score,_=research.score_item(rows[0])
        self.assertGreater(score,0)

class RendererTests(unittest.TestCase):
    def test_scene_art_is_portrait_image(self):
        image=draw_scene({"visual_direction":"A research aircraft on a runway","on_screen_text":"Test scene","narration_excerpt":"A short test."},1,1,"Test")
        self.assertEqual(image.size,(720,1280))

class PackageTests(unittest.TestCase):
    def test_package_outputs_and_never_approves_publishing(self):
        data={"title":"Test","narration":"One two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty.","claims":[{"claim":"Test","source_urls":[],"needs_verification":True}],"scenes":[{"duration_seconds":6,"narration_excerpt":"One two three","visual_direction":"Stickman test","on_screen_text":"Test"} for _ in range(6)]}
        with tempfile.TemporaryDirectory() as tmp:
            original=scriptwriter.ROOT
            try:
                scriptwriter.ROOT=Path(tmp)
                qc=write_package(data)
                self.assertFalse(qc["publish_allowed"])
                self.assertTrue((Path(tmp)/"artifacts"/"storyboard.json").exists())
                self.assertTrue((Path(tmp)/"artifacts"/"quality-report.json").exists())
            finally:
                scriptwriter.ROOT=original

if __name__=="__main__": unittest.main()
