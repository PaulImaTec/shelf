from shelf.models import Book
from shelf.store import Store
from tests.support import ShelfTestCase


class AddCommandTest(ShelfTestCase):
    def test_add_prints_the_new_book(self):
        result = self.shelf("add", "Dune", "Frank Herbert")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Added #1 [to-read] Dune by Frank Herbert\n")

    def test_add_writes_to_shelf_path_and_not_to_home(self):
        self.shelf("add", "Dune", "Frank Herbert")

        self.assertTrue(self.shelf_path.exists())
        self.assertFalse((self.home / ".shelf.json").exists())


class ListCommandTest(ShelfTestCase):
    def test_an_empty_shelf_explains_how_to_add_a_book(self):
        result = self.shelf("list")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Your shelf is empty", result.stdout)

    def test_list_shows_every_book_in_id_order(self):
        self.shelf("add", "Dune", "Frank Herbert")
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading")

        result = self.shelf("list")

        self.assertEqual(result.stdout.splitlines(), [
            "#1 [to-read] Dune by Frank Herbert",
            "#2 [reading] Kindred by Octavia E. Butler",
        ])

    def test_list_filters_each_status_and_preserves_format_and_order(self):
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading")
        self.shelf("add", "Dune", "Frank Herbert")
        self.shelf("add", "The Hobbit", "J. R. R. Tolkien", "--status", "done")
        self.shelf("add", "Beloved", "Toni Morrison", "--status", "reading")

        expected = {
            "to-read": "#2 [to-read] Dune by Frank Herbert\n",
            "reading": (
                "#1 [reading] Kindred by Octavia E. Butler\n"
                "#4 [reading] Beloved by Toni Morrison\n"
            ),
            "done": "#3 [done] The Hobbit by J. R. R. Tolkien\n",
        }
        for status, output in expected.items():
            with self.subTest(status=status):
                result = self.shelf("list", "--status", status)

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, output)

    def test_list_reports_when_no_books_match(self):
        self.shelf("add", "Dune", "Frank Herbert")

        result = self.shelf("list", "--status", "reading")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "No books with status reading.\n")

    def test_filtered_empty_shelf_reports_requested_status(self):
        result = self.shelf("list", "--status", "done")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "No books with status done.\n")

    def test_list_rejects_an_invalid_status_and_lists_valid_values(self):
        result = self.shelf("list", "--status", "unread")

        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("unread", result.stderr)
        for status in ("to-read", "reading", "done"):
            self.assertIn(status, result.stderr)


class NextCommandTest(ShelfTestCase):
    def test_next_continues_the_first_book_in_progress_without_writing(self):
        self.shelf("add", "I, Robot", "Isaac Asimov")
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading")
        self.shelf("add", "Dune", "Frank Herbert", "--status", "reading")
        original_shelf = self.shelf_path.read_bytes()

        result = self.shelf("next")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Continue reading Kindred.\n")
        self.assertEqual(self.shelf_path.read_bytes(), original_shelf)

    def test_next_picks_the_last_in_shelf_order_among_the_earliest_entries(self):
        earliest = "2026-05-11T19:40:26+00:00"
        Store(self.shelf_path).save([
            Book(2, "I, Robot", "Isaac Asimov", added_at=earliest),
            Book(1, "The Fifth Season", "N. K. Jemisin", added_at=earliest),
            Book(3, "Babel", "R. F. Kuang", added_at="2026-11-28T08:47:55+00:00"),
        ])

        result = self.shelf("next")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Next up is The Fifth Season.\n")

    def test_next_reports_when_the_shelf_is_empty(self):
        result = self.shelf("next")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "No books are waiting to be read.\n")
        self.assertFalse(self.shelf_path.exists())


class StartAndFinishCommandTest(ShelfTestCase):
    def test_start_then_finish_a_book(self):
        self.shelf("add", "Dune", "Frank Herbert")

        started = self.shelf("start", "1")
        finished = self.shelf("finish", "1")

        self.assertEqual(started.stdout, "Started #1 [reading] Dune by Frank Herbert\n")
        self.assertEqual(finished.stdout, (
            "Finished #1 [done] Dune by Frank Herbert\n"
            "No books are waiting to be read.\n"
        ))

    def test_finish_can_recommend_a_waiting_reread(self):
        self.shelf("add", "Piranesi", "Susanna Clarke", "--status", "done")
        self.shelf("add", "Piranesi", "Susanna Clarke")
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading")

        result = self.shelf("finish", "3")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (
            "Finished #3 [done] Kindred by Octavia E. Butler\n"
            "Next up is Piranesi.\n"
        ))

    def test_an_unknown_id_is_an_error(self):
        result = self.shelf("finish", "42")

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "shelf: error: no book with id 42\n")


class UsageTest(ShelfTestCase):
    def test_a_missing_command_is_a_usage_error(self):
        result = self.shelf()

        self.assertEqual(result.returncode, 2)
        self.assertIn("usage: shelf", result.stderr)
