# SPDX-FileCopyrightText: 2021 Maja Massarini
# SPDX-License-Identifier: AGPL-3.0-only

from soco_plugin.message import Trigger as Parent


class Trigger(Parent):

    ACTION = "pause"

    Msg = {
        "type": Parent.PROTOCOL,
        "name": ACTION,
        "fields": {},
        "addresses": [],
    }
