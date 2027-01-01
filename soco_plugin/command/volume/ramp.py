# SPDX-FileCopyrightText: 2021 Maja Massarini
# SPDX-License-Identifier: AGPL-3.0-only

import logging
import enum

import soco
from soco_plugin.message import Command as Parent
from soco_plugin.command import Mixin


class Command(Parent):
    """
    Ramps the player to its new volume when the volume changes within the
    same fading state: a fade's steps. Entering the fade, the starting
    volume is :class:`soco_plugin.command.volume.absolute.Command`'s.

    >>> import home
    >>> import soco_plugin
    >>> player = home.appliance.sound.player
    >>> cmd = soco_plugin.command.volume.ramp.Command.make(["Bath"])
    >>> asleep = player.state.off.State()
    >>> asleep = asleep.next(home.event.presence.Event.On)
    >>> asleep = asleep.next(home.event.sleepiness.Event.Asleep)
    >>> fade_in = asleep.next(home.event.sleepiness.Event.Awake)

    Entering the fade, nothing; a step, the ramp:

    >>> fade_in.VALUE, cmd.make_msgs_from(asleep, fade_in)
    ('Fade In', [])
    >>> step = fade_in.next(player.event.fade_in.volume_scale.Event(50))
    >>> msg = cmd.make_msgs_from(fade_in, step)
    >>> msg[0]["fields"]["volume"], msg[0]["fields"]["ramp_type"]
    (15, 'SLEEP_TIMER_RAMP_TYPE')

    An event that doesn't change the volume sends nothing:

    >>> cmd.make_msgs_from(step, step.next(player.event.playlist.Event("Jazz")))
    []
    """

    class RampType(enum.Enum):
        SLEEP_TIMER_RAMP_TYPE = "SLEEP_TIMER_RAMP_TYPE"
        ALARM_RAMP_TYPE = "ALARM_RAMP_TYPE"
        AUTOPLAY_RAMP_TYPE = "AUTOPLAY_RAMP_TYPE"

    ACTION = "ramp_to_volume"

    Msg = {
        "type": "soco",
        "name": ACTION,
        "fields": {"volume": 10, "ramp_type": "SLEEP_TIMER_RAMP_TYPE"},
        "addresses": [],
    }

    def make_msgs_from(self, old_state: Mixin, new_state: Mixin):
        result = []
        if (
            new_state.is_fading
            and old_state.VALUE == new_state.VALUE
            and old_state.volume != new_state.volume
        ):
            self.msg["fields"]["volume"] = new_state.volume
            result = self.execute()
        return result


def action(player: soco.SoCo, volume: int, ramp_type: str):
    try:
        logging.getLogger(__name__).debug("Ramp %s" % player.player_name)
        player.ramp_to_volume(int(volume), ramp_type)
    except Exception as e:
        logging.getLogger(__name__).error(e)
