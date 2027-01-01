# automate-sonos-plugin
[![Build](https://github.com/majamassarini/automate-sonos-plugin/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/majamassarini/automate-sonos-plugin/actions/workflows/build.yml)
[![codecov](https://codecov.io/gh/majamassarini/automate-sonos-plugin/branch/main/graph/badge.svg?token=pOvjwMbn6E)](https://codecov.io/gh/majamassarini/automate-sonos-plugin)
[![Documentation Status](https://readthedocs.org/projects/automate-sonos-plugin/badge/?version=latest)](https://automate-sonos-plugin.readthedocs.io/en/latest/?badge=latest)

The **Sonos** plugin for [automate-home](https://github.com/majamassarini/automate-home):
it plays, pauses, sets the volume and the playlist of Sonos players, and
groups them, with [SoCo](https://github.com/SoCo/SoCo).

## Installation

```shell
pip install automate-sonos-plugin
```

automate-home's brain loads it when its `configuration.ini` has a
`[sonos]` section.

## Example

A [sound player](https://automate-home.readthedocs.io/en/latest/appliances.html#soundplayer): an input performer turns
what happens on the player (play, stop, pause, a new volume) into
events; the main performer sends it what changed.

```yaml
- kind: appliance
  name: "bathroom player"
  type: sound.player
  collection: Sound players
  events: []

- kind: performer
  name: "bathroom player triggers"
  role: input
  for appliance: "bathroom player"
  commands: []
  triggers:
    - !soco_plugin.trigger.play.Trigger
      addresses: ["Bagno"]
      events:
        - !home.appliance.sound.player.event.forced.Event.On
    - !soco_plugin.trigger.stop.Trigger
      addresses: ["Bagno"]
      events:
        - !home.appliance.sound.player.event.forced.Event.Off
    - !soco_plugin.trigger.pause.Trigger
      addresses: ["Bagno"]
      events:
        - !home.appliance.sound.player.event.forced.Event.Off
    - !soco_plugin.trigger.volume.Trigger
      addresses: ["Bagno"]

- kind: performer
  name: "bathroom player commands"
  role: main
  for appliance: "bathroom player"
  commands:
    - !soco_plugin.command.pause.Command { addresses: ["Bagno"] }
    - !soco_plugin.command.play_mode.Command { addresses: ["Bagno"] }
    - !soco_plugin.command.playlist.Command { addresses: ["Bagno"] }
    - !soco_plugin.command.volume.absolute.Command { addresses: ["Bagno"] }
    - !soco_plugin.command.play.Command { addresses: ["Bagno"] }
  triggers: []
```

`addresses` are the players' room names in the Sonos app.

`play_mode` sends the Sonos play mode made of the state's `shuffle` and
the player's `repeat` (shuffle on, repeat all: `SHUFFLE`), when they
change or the player turns on. `mode` always sends the mode written in
its `fields`, for an action performer that should set one whenever it runs.

`volume.absolute` sets the volume when the player turns on, enters another
state, or its volume changes outside a fade. `volume.ramp` ramps to the
new volume when it changes while the player stays in the same fading
state: the fade's steps. Entering the fade, the starting volume is set at once.

### Commands and roles

The main performer runs on every change of the appliance, so it takes the
commands that send only what changed: `play`, `stop`, `pause`,
`play_mode`, `playlist`, `volume.absolute` and `volume.ramp`. `mode`,
`group.join`, `group.leave` and `volume.relative` (while playing) send
every time they run: use them in an action performer, run by its own
trigger or schedule ([Designing performers](https://automate-home.readthedocs.io/en/latest/concepts/designing_performers.html)).

### Echoes

A Sonos player can't tell the plugin's commands from a person's: when it is
told to play, it often answers with a *stop* or a *pause*, which comes back
as `forced.Event.Off` and would switch the player straight off again. An
echo filter, two schedules that disable `forced.Event.Off` when the player
starts playing and enable it a few seconds later, ignores it: see
[state.entering.disable_events](https://automate-home.readthedocs.io/en/latest/reference/schedules.html#stateenteringdisable_events).

## Documentation

- [Performers](https://automate-home.readthedocs.io/en/latest/concepts/wiring.html#performers): how protocol
  triggers and commands connect devices to appliances
- [Appliance reference](https://automate-home.readthedocs.io/en/latest/appliances.html): every appliance type, its
  events and its states
- [automate-sonos-plugin](https://automate-sonos-plugin.readthedocs.io/en/latest/):
  every Sonos trigger and command

## Contributing

Pull requests are welcome! Read [CONTRIBUTING.md](CONTRIBUTING.md) first: contributors accept the [Contributor License Agreement](https://github.com/majamassarini/automate-home/blob/main/CLA.md) once, by ticking a box in their first pull request.

## License

automate-sonos-plugin is free software, licensed under the GNU Affero General Public License v3 (`AGPL-3.0-only`, see [LICENSE](LICENSE)). If you run a modified version for other people, for example as a service, you must offer them its source code. Versions published before this change keep their earlier license (MIT).

It is also available under a **commercial license**, for those who can't meet the AGPL's terms: contact the maintainer, Maja Massarini, through a GitHub issue.

The project follows the [REUSE](https://reuse.software) specification: every Python file starts with an SPDX header with the year it was created, and `REUSE.toml` covers the files that can't carry one.
