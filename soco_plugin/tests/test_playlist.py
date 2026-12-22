import unittest
from unittest.mock import Mock

from soco.data_structures import DidlFavorite, DidlResource

from soco_plugin.command.playlist import action


class TestPlaylistActions(unittest.TestCase):
    def test_action_falls_back_to_music_library_favorite(self):
        player = Mock(player_name="Bath")
        player.get_sonos_playlist_by_attr.side_effect = ValueError()
        uri = "x-rincon-mp3radio://example.com/radio"
        player.music_library.get_sonos_favorites.return_value = [
            DidlFavorite("Other", "FV:2", "FV:2/1"),
            DidlFavorite(
                "Radio",
                "FV:2",
                "FV:2/2",
                resources=[DidlResource(uri, "http-get:*:audio/mpeg:*")],
            ),
        ]

        action(player, "Radio")

        player.music_library.get_sonos_favorites.assert_called_once_with()
        player.get_sonos_favorites.assert_not_called()
        player.add_uri_to_queue.assert_called_once_with(uri=uri)
