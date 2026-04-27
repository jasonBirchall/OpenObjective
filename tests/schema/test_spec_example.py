"""End-to-end Bundle test against the illustrative TOML in SPEC §6.

The TOML literal below is the SPEC §6 example, verbatim. If SPEC §6
changes, this test must be updated in the same PR.

We parse the literal with stdlib ``tomllib`` and hand the resulting
dict to ``Bundle.model_validate``. Loading TOML is not the schema's
job (that lands with PR-16), but a real parse here is the most
faithful proof that the schema's TOML-singular aliases line up with
what an actual TOML parser produces.
"""

from __future__ import annotations

import tomllib

from schema.bundle import Bundle
from schema.dashboards import (
    ChartWidget,
    LinksWidget,
    NoteWidget,
    SLOCardWidget,
)

# Lifted verbatim from SPEC §6 (the illustrative bundle), minus the
# leading ``# File: ...`` comment.
SPEC_EXAMPLE_TOML = """
[meta]
schema_version = "1"

[[user]]
slug = "alice"
name = "Alice Example"
email = "alice@example.org"
is_platform_admin = false

[[team]]
slug = "checkout"
name = "Checkout"
description = "Owns the checkout funnel and its availability."

[[team.member]]
user = "alice"
role = "member"

[[team.api_token]]
slug = "checkout-ci-pusher"
description = "Used by checkout-api CI to push availability events."

[[service]]
slug = "api"
team = "checkout"
name = "Checkout API"
description = "Public HTTPS checkout endpoints."

[[sli]]
slug = "availability"
service = "checkout.api"
name = "Checkout API availability"
description = "Successful checkout requests / total checkout requests."
expected_cadence = "60s"
staleness_threshold = "5m"

[[slo]]
slug = "availability-28d"
sli = "checkout.api.availability"
name = "Checkout API availability 28d"
target_percent = 99.9
window = "28d"

[[dashboard]]
slug = "checkout-overview"
team = "checkout"
name = "Checkout overview"
description = "Team Checkout's primary reliability dashboard."

  [[dashboard.widget]]
  type    = "slo_card"
  slo     = "checkout.api.availability-28d"
  column  = 1
  row     = 1
  width   = 6
  height  = 2

  [[dashboard.widget]]
  type   = "chart"
  sli    = "checkout.api.availability"
  range  = "7d"
  column = 7
  row    = 1
  width  = 6
  height = 2

  [[dashboard.widget]]
  type   = "note"
  body   = \"\"\"
  Primary owner: @alice.
  Escalation: pager rota 'checkout-oncall'.
  \"\"\"
  column = 1
  row    = 3
  width  = 8
  height = 1

  [[dashboard.widget]]
  type   = "links"
  column = 9
  row    = 3
  width  = 4
  height = 1

    [[dashboard.widget.link]]
    label = "Checkout runbook"
    url   = "https://runbooks.example.org/checkout"

    [[dashboard.widget.link]]
    label = "Incident channel"
    url   = "slack://channel?team=T&id=C"
"""


class DescribeSpecExampleBundle:
    def it_validates_the_spec_section_six_example(self) -> None:
        parsed = tomllib.loads(SPEC_EXAMPLE_TOML)
        bundle = Bundle.model_validate(parsed)

        assert bundle.meta.schema_version == "1"
        assert [u.slug for u in bundle.users] == ["alice"]
        assert [t.slug for t in bundle.teams] == ["checkout"]
        assert bundle.teams[0].members[0].user == "alice"
        assert bundle.teams[0].api_tokens[0].slug == "checkout-ci-pusher"

        assert [s.slug for s in bundle.services] == ["api"]
        assert bundle.services[0].team == "checkout"

        assert [s.slug for s in bundle.slis] == ["availability"]
        assert bundle.slis[0].service == "checkout.api"

        assert [s.slug for s in bundle.slos] == ["availability-28d"]
        assert bundle.slos[0].target_percent == 99.9
        assert bundle.slos[0].window == "28d"

        dashboards = bundle.dashboards
        assert len(dashboards) == 1
        widgets = dashboards[0].widgets
        assert len(widgets) == 4
        assert isinstance(widgets[0], SLOCardWidget)
        assert isinstance(widgets[1], ChartWidget)
        assert isinstance(widgets[2], NoteWidget)
        assert isinstance(widgets[3], LinksWidget)
        assert widgets[3].links[0].label == "Checkout runbook"
