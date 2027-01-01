# SPDX-FileCopyrightText: 2021 Maja Massarini
# SPDX-License-Identifier: AGPL-3.0-only

import logging

import soco
from soco_plugin.message import Command as Parent
from soco_plugin.command import Mixin


class Command(Parent):
    """
    Sets the player's volume, while it is on, when it turns on, enters
    another state, or its volume changes outside a fade. Within a fading
    state the volume steps are :class:`soco_plugin.command.volume.ramp.Command`'s.

    >>> import home
    >>> import soco_plugin
    >>> player = home.appliance.sound.player
    >>> cmd = soco_plugin.command.volume.absolute.Command.make(["Bath"])
    >>> off = player.state.off.State()
    >>> off = off.next(home.event.presence.Event.On)
    >>> off = off.next(player.event.volume.Event(66))
    >>> off = off.next(player.event.sleepy_volume.Event(33))

    Turned on, it sends the volume of the state it enters:

    >>> forced_on = off.next(player.event.forced.Event.On).next(home.event.sleepiness.Event.Awake)
    >>> forced_on.VALUE, cmd.make_msgs_from(off, forced_on)[0]["fields"]["value"]
    ('Forced On', 66)

    Another state, another volume:

    >>> sleepy = forced_on.next(home.event.sleepiness.Event.Sleepy)
    >>> sleepy.VALUE, cmd.make_msgs_from(forced_on, sleepy)[0]["fields"]["value"]
    ('Sleepy Forced On', 33)

    A new volume in the same state is sent; an event that changes neither
    the state nor the volume, or an off player, sends nothing:

    >>> cmd.make_msgs_from(forced_on, forced_on.next(player.event.volume.Event(40)))[0]["fields"]["value"]
    40
    >>> cmd.make_msgs_from(forced_on, forced_on.next(player.event.playlist.Event("Jazz")))
    []
    >>> cmd.make_msgs_from(off, off.next(player.event.volume.Event(50)))
    []

    Entering a fade jumps to its starting volume; the steps that follow
    are the ramp's:

    >>> asleep = off.next(home.event.sleepiness.Event.Asleep)
    >>> fade_in = asleep.next(home.event.sleepiness.Event.Awake)
    >>> fade_in.VALUE, cmd.make_msgs_from(asleep, fade_in)[0]["fields"]["value"]
    ('Fade In', 30)
    >>> cmd.make_msgs_from(fade_in, fade_in.next(player.event.fade_in.volume.Event(40)))
    []
    """

    ACTION = "absolute_volume"

    Msg = {
        "type": "soco",
        "name": ACTION,
        "fields": {"value": 10},
        "addresses": [],
    }

    def make_msgs_from(self, old_state: Mixin, new_state: Mixin):
        result = []
        if new_state.is_on and (
            not old_state.is_on
            or old_state.VALUE != new_state.VALUE
            or (
                old_state.volume != new_state.volume
                and not new_state.is_fading
            )
        ):
            self.msg["fields"]["value"] = new_state.volume
            result = self.execute()
        return result


def action(player: soco.SoCo, value: int):
    try:
        logging.getLogger(__name__).debug(
            "Setting absolute volume %s" % player.player_name
        )
        player.volume = int(value)
    except Exception as e:
        logging.getLogger(__name__).error(e)
