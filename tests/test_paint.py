import importlib.util
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

SOURCE = Path(__file__).resolve().parents[1] / "Applications" / "Paint" / "paint.py"
spec = importlib.util.spec_from_file_location("paint_app", SOURCE)
paint_app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(paint_app)


class PaintTests(unittest.TestCase):
    def setUp(self):
        self.paint = paint_app.Paint.__new__(paint_app.Paint)
        self.paint.color = "#123456"
        self.paint.eraser_on = True
        self.paint.choose_size_button = Mock()
        self.paint.choose_size_button.get.return_value = 5
        self.paint.c = Mock()

    def test_cancel_color_keeps_color_and_eraser_mode(self):
        with patch.object(paint_app, "askcolor", return_value=(None, None)):
            self.paint.choose_color()
        self.assertEqual(self.paint.color, "#123456")
        self.assertTrue(self.paint.eraser_on)

    def test_selected_color_leaves_eraser_mode(self):
        with patch.object(paint_app, "askcolor", return_value=((255, 0, 0), "#ff0000")):
            self.paint.choose_color()
        self.assertEqual(self.paint.color, "#ff0000")
        self.assertFalse(self.paint.eraser_on)

    def test_stroke_starts_at_canvas_edges(self):
        for x, y in [(0, 0), (0, 20), (20, 0), (10, 20)]:
            with self.subTest(x=x, y=y):
                self.paint.c.reset_mock()
                self.paint.old_x, self.paint.old_y = x, y
                self.paint.paint(SimpleNamespace(x=30, y=40))
                self.paint.c.create_line.assert_called_once()
                self.assertEqual(
                    self.paint.c.create_line.call_args.args, (x, y, 30, 40)
                )

    def test_first_event_does_not_draw_a_line(self):
        self.paint.old_x = self.paint.old_y = None
        self.paint.paint(SimpleNamespace(x=0, y=0))
        self.paint.c.create_line.assert_not_called()
        self.assertEqual((self.paint.old_x, self.paint.old_y), (0, 0))

    def test_reset_starts_a_new_stroke(self):
        self.paint.old_x, self.paint.old_y = 10, 20
        self.paint.reset(None)
        self.paint.paint(SimpleNamespace(x=30, y=40))
        self.paint.c.create_line.assert_not_called()


if __name__ == "__main__":
    unittest.main()
