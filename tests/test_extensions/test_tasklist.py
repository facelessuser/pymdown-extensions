"""Test cases for Tasklist."""
from .. import util


class TestTasklistDetails(util.MdCase):
    """Test Tasklist in Details."""

    extension = ['pymdownx.details', 'pymdownx.tasklist']
    extension_configs = {}

    def test_parent_task_with_continuation(self):
        """Keep the parent checkbox before a nested list when a paragraph follows it."""

        self.check_markdown(
            R'''
            ??? "Trip"
                - [x] Pack
                    - [ ] Shoes

                    Check the weight.
            ''',
            R'''
            <details>
            <summary>Trip</summary>
            <ul class="task-list">
            <li class="task-list-item">
            <p><input type="checkbox" disabled checked/> Pack</p>
            <ul class="task-list">
            <li class="task-list-item"><input type="checkbox" disabled/> Shoes</li>
            </ul>
            <p>Check the weight.</p>
            </li>
            </ul>
            </details>
            ''',
            True
        )


class TestTasklistTabbed(util.MdCase):
    """Test Tasklist in Tabbed."""

    extension = ['pymdownx.tabbed', 'pymdownx.tasklist']
    extension_configs = {}

    def test_parent_task_with_continuation(self):
        """Keep the parent checkbox before a nested list when a paragraph follows it."""

        self.check_markdown(
            R'''
            === "Trip"
                - [x] Pack
                    - [ ] Shoes

                    Check the weight.
            ''',
            R'''
            <div class="tabbed-set" data-tabs="1:1"><input checked="checked" id="__tabbed_1_1" name="__tabbed_1" type="radio" /><label for="__tabbed_1_1">Trip</label><div class="tabbed-content">
            <ul class="task-list">
            <li class="task-list-item">
            <p><input type="checkbox" disabled checked/> Pack</p>
            <ul class="task-list">
            <li class="task-list-item"><input type="checkbox" disabled/> Shoes</li>
            </ul>
            <p>Check the weight.</p>
            </li>
            </ul>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )
