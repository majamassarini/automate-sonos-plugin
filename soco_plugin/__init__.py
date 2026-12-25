# SPDX-FileCopyrightText: 2021 Maja Massarini
# SPDX-License-Identifier: AGPL-3.0-only

from typing import NewType

Address = NewType("Address", str)


from soco_plugin.message import Command, Trigger, Description, Msg
from soco_plugin import command, trigger
from soco_plugin.gateway import Gateway
