# SPDX-FileCopyrightText: 2027 Maja Massarini
# SPDX-License-Identifier: AGPL-3.0-only

import home
from soco_plugin.message import Command as Parent
from soco_plugin.command import Mixin
from soco_plugin.command import mode


class Command(Parent):
    """
    Sends the player's shuffle and repeat as the Sonos play mode, when the
    player is on and they change, or when it turns on. Unlike
    ``soco_plugin.command.mode``, which always sends the mode in its
    fields, the mode comes from the appliance's state.

    >>> import home
    >>> import soco_plugin
    >>> player = home.appliance.sound.player
    >>> cmd = soco_plugin.command.play_mode.Command.make(["Bath"])
    >>> off = player.state.off.State()
    >>> for default in off.DEFAULTS:
    ...     off = off.next(default)

    Turned on, it sends the mode of the new state:

    >>> forced_on = off.next(player.event.forced.Event.On)
    >>> cmd.make_msgs_from(off, forced_on)[0]["fields"]
    {'mode': 'REPEAT_ALL'}
    >>> circadian = forced_on.next(player.event.forced.Event.CircadianRhythm)
    >>> cmd.make_msgs_from(off, circadian)[0]["fields"]
    {'mode': 'SHUFFLE'}

    Between two states that play the same way, or while off, nothing:

    >>> forced_on.VALUE, forced_on.next(home.event.sleepiness.Event.Awake).VALUE
    ('Sleepy Forced On', 'Forced On')
    >>> cmd.make_msgs_from(forced_on, forced_on.next(home.event.sleepiness.Event.Awake))
    []
    >>> cmd.make_msgs_from(off, off.next(player.event.repeat.Event.One))
    []

    A change of shuffle or repeat while on:

    >>> cmd.make_msgs_from(forced_on, circadian)[0]["fields"]
    {'mode': 'SHUFFLE'}
    >>> cmd.make_msgs_from(forced_on, forced_on.next(player.event.repeat.Event.One))[0]["fields"]
    {'mode': 'REPEAT_ONE'}
    """

    ACTION = mode.Command.ACTION

    Msg = {
        "type": "soco",
        "name": ACTION,
        "fields": {"mode": "REPEAT_ALL"},
        "addresses": [],
    }

    def make_msgs_from(self, old_state: Mixin, new_state: Mixin):
        result = []
        if new_state.is_on and (
            (not old_state.is_on) or (to_mode(old_state) != to_mode(new_state))
        ):
            self.msg["fields"]["mode"] = to_mode(new_state).value
            result = self.execute()
        return result


def to_mode(state: home.appliance.State) -> mode.Command.Mode:
    """
    The Sonos play mode of a state's shuffle and repeat.

    >>> import home
    >>> import soco_plugin
    >>> player = home.appliance.sound.player
    >>> state = player.state.forced.on.State()
    >>> for shuffle in (player.event.shuffle.Event.Off, player.event.shuffle.Event.On):
    ...     for repeat in player.event.repeat.Event:
    ...         state = state.next(shuffle).next(repeat)
    ...         print(shuffle.value, repeat.value, soco_plugin.command.play_mode.to_mode(state).value)
    Off Off NORMAL
    Off All REPEAT_ALL
    Off One REPEAT_ONE
    On Off SHUFFLE_NOREPEAT
    On All SHUFFLE
    On One SHUFFLE_REPEAT_ONE
    """
    return _MODES[(state.shuffle, state.repeat)]


_MODES = {
    (False, "Off"): mode.Command.Mode.NORMAL,
    (False, "All"): mode.Command.Mode.REPEAT_ALL,
    (False, "One"): mode.Command.Mode.REPEAT_ONE,
    (True, "Off"): mode.Command.Mode.SHUFFLE_NOREPEAT,
    (True, "All"): mode.Command.Mode.SHUFFLE,
    (True, "One"): mode.Command.Mode.SHUFFLE_REPEAT_ONE,
}
