"""Test cases for Tasklist."""
import unittest
import markdown


class TestTasklist(unittest.TestCase):
    """Test Tasklist."""

    def test_parent_task_with_continuation(self):
        """Keep the parent checkbox before a sublist when a paragraph follows it."""

        expected = '''<ul class="task-list">
<li class="task-list-item">
<p><input type="checkbox" disabled checked/> Pack</p>
<ul class="task-list">
<li class="task-list-item"><input type="checkbox" disabled/> Shoes</li>
</ul>
<p>Check the weight.</p>
</li>
</ul>'''
        for extension, marker in (('pymdownx.details', '???'), ('pymdownx.tabbed', '===')):
            with self.subTest(extension=extension):
                source = f'''{marker} "Trip"
    - [x] Pack
        - [ ] Shoes

        Check the weight.'''
                self.assertIn(expected, markdown.markdown(source, extensions=[extension, 'pymdownx.tasklist']))
