# SPDX-FileCopyrightText: 2021 Maja Massarini
# SPDX-License-Identifier: AGPL-3.0-only

import asyncio
import unittest
import unittest.mock
import requests

import soco_plugin


class TestGateway(unittest.TestCase):
    def test_stopped(tc):
        events = []

        class Test(unittest.IsolatedAsyncioTestCase):

            STATE_CHANGED = "stopped"
            MAX_LOOP = 10

            async def a_task(self, msgs):
                events.append(self.STATE_CHANGED)

            async def postpone_gw_running(self):
                await asyncio.sleep(0.1)
                await self._gw.run([self.a_task])

            async def asyncSetUp(self):
                self._gw = soco_plugin.Gateway()
                # Make _players dict support iteration for logging
                self._gw._players = {}
                self._loop = asyncio.get_running_loop()
                self._loop.create_task(
                    self._gw.associate_triggers(
                        [
                            soco_plugin.Description(
                                {
                                    "type": "soco",
                                    "name": "volume",
                                    "fields": {"delta": 100},
                                    "addresses": ["Bagno"],
                                }
                            )
                        ]
                    )
                )
                self._loop.create_task(self.postpone_gw_running())

            async def test_stopped(self):
                i = 0
                while self.STATE_CHANGED not in events and i < self.MAX_LOOP:
                    await asyncio.sleep(1)
                    i += 1

        test = Test("test_stopped")
        mock = unittest.mock.Mock()
        mock.player_name = "Bagno"
        event_mock = unittest.mock.Mock()
        event_mock.variables = {"transport_state": "STOPPED"}
        av_mock = unittest.mock.Mock()
        av_mock.events.get.return_value = event_mock
        mock.avTransport.subscribe.return_value = av_mock
        with unittest.mock.patch(
            "soco.discovery.scan_network_get_by_name"
        ) as new_mock:
            new_mock.return_value = mock
            test.run()
        tc.assertIn(Test.STATE_CHANGED, events)

    def test_stopped_answer_after_play_command(tc):
        events = []

        class Test(unittest.IsolatedAsyncioTestCase):
            STATE_CHANGED = "stopped"
            MAX_LOOP = 10

            async def a_task(self, msgs):
                events.append(self.STATE_CHANGED)

            async def postpone_writer_running(self, msgs):
                await asyncio.sleep(0.1)
                await self._gw.writer(msgs)

            async def postpone_gw_running(self):
                await asyncio.sleep(0.2)
                await self._gw.run([self.a_task])

            async def asyncSetUp(self):
                self._gw = soco_plugin.Gateway()
                self._loop = asyncio.get_running_loop()
                self._loop.create_task(
                    self._gw.associate_triggers(
                        [
                            soco_plugin.Description(
                                {
                                    "type": "soco",
                                    "name": "volume",
                                    "fields": {"delta": 100},
                                    "addresses": ["Bagno"],
                                }
                            )
                        ]
                    )
                )
                self._loop.create_task(
                    self.postpone_writer_running(
                        soco_plugin.command.play.Command.make(
                            [
                                "Bagno",
                            ]
                        ).execute()
                    )
                )
                self._loop.create_task(self.postpone_gw_running())

            async def test_stopped(self):
                i = 0
                while self.STATE_CHANGED not in events and i < self.MAX_LOOP:
                    await asyncio.sleep(1)
                    i += 1

        test = Test("test_stopped")
        mock = unittest.mock.Mock()
        mock.player_name = "Bagno"
        event_mock = unittest.mock.Mock()
        event_mock.variables = {"transport_state": "STOPPED"}
        av_mock = unittest.mock.Mock()
        av_mock.events.get.return_value = event_mock
        mock.avTransport.subscribe.return_value = av_mock
        with unittest.mock.patch(
            "soco.discovery.scan_network_get_by_name"
        ) as new_mock:
            new_mock.return_value = mock
            test.run()
        tc.assertIn(Test.STATE_CHANGED, events)


class TestGatewayAssociate(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self._gw = soco_plugin.Gateway()
        self._descriptions = [
            soco_plugin.Description(
                {
                    "type": "soco",
                    "name": "volume",
                    "fields": {"delta": 100},
                    "addresses": ["LivingRoom"],
                }
            )
        ]
        self._mock_player = unittest.mock.Mock()
        self._mock_player.player_name = "LivingRoom"

    async def test_associate_connection_error_retry_success(self):
        with (
            unittest.mock.patch(
                "soco.discovery.scan_network_get_by_name",
                side_effect=[
                    requests.exceptions.ConnectionError("No route to host"),
                    self._mock_player,
                ],
            ) as mock_scan,
            unittest.mock.patch("asyncio.sleep") as mock_sleep,
        ):
            await self._gw.associate_commands(self._descriptions)
            self.assertIn("LivingRoom", self._gw._players)
            self.assertEqual(mock_scan.call_count, 2)
            mock_sleep.assert_called_once_with(2)

    async def test_associate_connection_error_retry_failure(self):
        with (
            unittest.mock.patch(
                "soco.discovery.scan_network_get_by_name",
                side_effect=[
                    requests.exceptions.ConnectionError("No route to host"),
                    requests.exceptions.ConnectionError("No route to host"),
                ],
            ) as mock_scan,
            unittest.mock.patch("asyncio.sleep") as mock_sleep,
        ):
            await self._gw.associate_commands(self._descriptions)
            self.assertNotIn("LivingRoom", self._gw._players)
            self.assertEqual(mock_scan.call_count, 2)
            mock_sleep.assert_called_once_with(2)

    async def test_associate_read_timeout_retry_success(self):
        with (
            unittest.mock.patch(
                "soco.discovery.scan_network_get_by_name",
                side_effect=[
                    requests.exceptions.ReadTimeout("timed out"),
                    self._mock_player,
                ],
            ) as mock_scan,
            unittest.mock.patch("asyncio.sleep") as mock_sleep,
        ):
            await self._gw.associate_triggers(self._descriptions)
            self.assertIn("LivingRoom", self._gw._players)
            self.assertEqual(mock_scan.call_count, 2)
            mock_sleep.assert_called_once_with(2)

    async def test_associate_builtin_connection_error_retry_success(self):
        with (
            unittest.mock.patch(
                "soco.discovery.scan_network_get_by_name",
                side_effect=[
                    ConnectionError("Connection reset"),
                    self._mock_player,
                ],
            ) as mock_scan,
            unittest.mock.patch("asyncio.sleep") as mock_sleep,
        ):
            await self._gw.associate_commands(self._descriptions)
            self.assertIn("LivingRoom", self._gw._players)
            self.assertEqual(mock_scan.call_count, 2)
            mock_sleep.assert_called_once_with(2)

    async def test_associate_success_no_retry(self):
        with (
            unittest.mock.patch(
                "soco.discovery.scan_network_get_by_name",
                return_value=self._mock_player,
            ) as mock_scan,
            unittest.mock.patch("asyncio.sleep") as mock_sleep,
        ):
            await self._gw.associate_commands(self._descriptions)
            self.assertIn("LivingRoom", self._gw._players)
            self.assertEqual(mock_scan.call_count, 1)
            mock_sleep.assert_not_called()


class TestWriterTimeout(unittest.TestCase):
    def test_writer_timeout_covers_a_slow_playlist(self):
        # Queueing a TuneIn station took 4.8 s on a ZP120, so the default
        # 5 s timeout cancelled the volume and play commands after it.
        self.assertGreaterEqual(soco_plugin.Gateway.WRITER_TIMEOUT, 15.0)


class TestWriterOtherProtocols(unittest.IsolatedAsyncioTestCase):
    async def test_another_protocols_message_is_skipped_without_a_warning(
        self,
    ):
        gateway = soco_plugin.Gateway()
        knx_message = object()
        with self.assertNoLogs("soco_plugin.gateway", level="WARNING"):
            await gateway.writer([knx_message])

    async def test_its_own_message_to_an_unknown_player_is_a_warning(self):
        gateway = soco_plugin.Gateway()
        message = soco_plugin.message.Msg(
            {
                "type": "soco",
                "name": "play",
                "fields": {},
                "addresses": ["Cantina"],
            }
        )
        with self.assertLogs("soco_plugin.gateway", level="WARNING") as logs:
            await gateway.writer([message])
        self.assertIn("Address Cantina not found", logs.output[0])

    async def test_its_own_message_goes_to_its_player(self):
        gateway = soco_plugin.Gateway()
        player = unittest.mock.Mock()
        gateway._players = {"Cucina": (player, None, None)}
        gateway.send_msg = unittest.mock.AsyncMock()
        message = soco_plugin.message.Msg(
            {
                "type": "soco",
                "name": "play",
                "fields": {},
                "addresses": ["Cucina"],
            }
        )
        await gateway.writer([message])
        gateway.send_msg.assert_awaited_once_with(message, player)
