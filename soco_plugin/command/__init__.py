# SPDX-FileCopyrightText: 2021 Maja Massarini
# SPDX-License-Identifier: AGPL-3.0-only

import home
from typing import TypeVar

Mixin = TypeVar(
    "Mixin",
    home.appliance.sound.player.state.off.State,
    home.appliance.sound.player.state.fade_in.State,
    home.appliance.sound.player.state.fade_out.State,
    home.appliance.sound.player.state.forced.on.State,
    home.appliance.sound.player.state.forced.circadian_rhythm.State,
    home.appliance.sound.player.state.forced.off.State,
    home.appliance.sound.player.state.forced.sleepy_on.State,
    home.appliance.sound.player.state.greeting.State,
)


from soco_plugin.command import (
    volume,
    playlist,
    play,
    pause,
    stop,
    mode,
    play_mode,
    group,
)
