import unittest
from urllib.parse import urlencode, parse_qs

class TestGraphicsPresets(unittest.TestCase):
    def setUp(self):
        self.presets = {
            'low': {'res': '1280x720', 'scale': '0.75', 'fps': '30', 'shadows': '0', 'low': '1'},
            'medium': {'res': '1920x1080', 'scale': '0.85', 'fps': '60', 'shadows': '1', 'low': '0'},
            'high': {'res': '1920x1080', 'scale': '1.0', 'fps': '60', 'shadows': '1', 'low': '0'},
            'ultra': {'res': '2560x1440', 'scale': '1.0', 'fps': '60', 'shadows': '1', 'low': '0'},
        }

    def test_preset_dimensions(self):
        for name, cfg in self.presets.items():
            w, h = map(int, cfg['res'].split('x'))
            self.assertEqual(w % 2, 0, f"{name} width must be even")
            self.assertEqual(h % 2, 0, f"{name} height must be even")
            self.assertGreaterEqual(w, 1280)
            self.assertLessEqual(w, 3840)

    def test_fps_limits(self):
        for name, cfg in self.presets.items():
            self.assertIn(cfg['fps'], ['30', '60', '0'])

    def test_url_generation(self):
        query = urlencode(self.presets['high'])
        parsed = parse_qs(query)
        self.assertEqual(parsed['res'][0], '1920x1080')
        self.assertEqual(parsed['fps'][0], '60')
        self.assertEqual(parsed['shadows'][0], '1')

if __name__ == '__main__':
    unittest.main()
