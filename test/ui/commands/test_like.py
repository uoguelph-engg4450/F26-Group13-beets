"""Tests for the `like` and `unlike` commands (#5983).

Test names refer to the business rules R1-R7 of the domain model.
"""

import os

import pytest

from beets.exceptions import UserError
from beets.library import Album, Item
from beets.test.helper import BeetsTestCase, IOMixin


class LikeCommandTest(IOMixin, BeetsTestCase):
    def setUp(self):
        super().setUp()
        self.blue = self.add_item(title="Blue", album="Skies", track=1)
        self.green = self.add_item(title="Green", album="Skies", track=2)
        self.red = self.add_item(title="Red", album="Other", track=1)

    def liked_titles(self):
        return sorted(i.title for i in self.lib.items("liked:true"))

    def test_r1_new_track_is_not_liked(self):
        assert not self.blue.liked
        assert len(self.lib.items("liked:false")) == 3

    def test_like_marks_and_persists(self):
        out = self.run_with_output("like", "title:Blue")

        self.blue.load()
        assert self.blue.liked
        assert self.liked_titles() == ["Blue"]
        assert "Liked 1 track." in out

    def test_unlike_clears_the_mark(self):
        self.run_command("like", "title:Blue")
        out = self.run_with_output("unlike", "title:Blue")

        assert self.liked_titles() == []
        assert "Unliked 1 track." in out

    def test_like_twice_reports_already_liked(self):
        self.run_command("like", "title:Blue")
        out = self.run_with_output("like", "title:Blue")

        assert "Liked 0 tracks. 1 already liked." in out
        assert self.liked_titles() == ["Blue"]

    def test_r3_album_query_likes_each_track(self):
        out = self.run_with_output("like", "album:Skies")

        assert self.liked_titles() == ["Blue", "Green"]
        assert "Liked 2 tracks." in out
        assert "liked" not in Album._fields

    def test_unlike_all_liked_tracks(self):
        self.run_command("like", "album:Skies")
        self.run_command("unlike", "liked:true")

        assert self.liked_titles() == []

    def test_empty_query_is_refused(self):
        with pytest.raises(UserError, match="Give a query"):
            self.run_command("like")
        with pytest.raises(UserError, match="Unlike which tracks"):
            self.run_command("unlike")
        assert self.liked_titles() == []

    def test_no_match_is_reported(self):
        with pytest.raises(UserError, match="No matching tracks"):
            self.run_command("like", "title:Missing")

    def test_r5_liked_is_sortable(self):
        self.run_command("like", "title:Red")

        assert self.lib.items("liked-").get().title == "Red"

    def test_r5_modify_can_set_liked(self):
        self.io.addinput("y")
        self.run_command("modify", "title:Green", "liked=yes")

        assert self.liked_titles() == ["Green"]


class LikeDoesNotTouchFilesTest(IOMixin, BeetsTestCase):
    def test_r4_likes_stay_in_the_database(self):
        item = self.add_item_fixture()
        before = os.stat(item.path).st_mtime_ns

        self.run_command("like", f"id:{item.id}")
        assert os.stat(item.path).st_mtime_ns == before

        item.load()
        assert item.liked
        item.write()
        assert not Item.from_path(item.path).liked
        assert "liked" not in Item._media_fields
