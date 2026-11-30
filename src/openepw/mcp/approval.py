"""Submission needs the person's confirmation, asked through MCP elicitation.

A model-callable approval tool could approve itself, so none exists. The server asks the
client; the openepw host answers only for plans the person approved in a plan review, and
other clients show their own confirmation.
"""

from __future__ import annotations

import re
from typing import Any, Callable

from mcp.server.elicitation import AcceptedElicitation
from mcp.server.fastmcp import Context
from mcp.types import ClientCapabilities, ElicitationCapability, ElicitResult
from pydantic import BaseModel, Field

from ..models import OpenEPWError, WeatherPlan
from ..planning.gaps import gap_rows, output_gaps, row_text

MAX_GAPS = 10                # undecided gap rows named in one confirmation
_PLAN = re.compile(r"\bplan ([0-9a-f]{64})\b")


class SubmitConfirmation(BaseModel):
    approve: bool = Field(description="Run this reviewed plan and start provider retrieval")


def undecided_gaps(plan: WeatherPlan) -> str:
    """What the person accepts by approving: the gaps of the plan's outputs (a retry runs only
    some of them) that no fill choice covers. Empty where every gap is decided."""
    kept = {id(gap) for output in plan.outputs for gap in output_gaps(plan.gaps, output)}
    rows = [row for row in gap_rows([gap for gap in plan.gaps if id(gap) in kept]) if row["unresolved"]]
    if not rows:
        return ""
    # A source's name can come from a client's request, so each row is one bounded line.
    shown = [" ".join(row_text(row).split())[:200] for row in rows[:MAX_GAPS]]
    if len(rows) > MAX_GAPS:
        shown.append(f"and {len(rows) - MAX_GAPS} more")
    return ("Data gaps not decided: " + "; ".join(shown) + ". If approved, these values stay missing "
            "(EPW 9999). To cover them, decline and plan again with a fill choice.")


def confirmation_message(plan_hash: str, *, retry_of: str | None = None,
                         plan: WeatherPlan | None = None) -> str:
    """The confirmation prompt. It always carries ``plan <hash>`` for client callbacks, before
    anything else that could look like one, and names the undecided data gaps of ``plan``."""
    if retry_of is not None:
        message = (f"Approve retrying the failed or missing outputs of job {retry_of} from "
                   f"reviewed weather plan {plan_hash}? This starts provider retrieval.")
    else:
        message = (f"Approve and run reviewed weather plan {plan_hash}? "
                   "This starts provider retrieval.")
    gaps = undecided_gaps(plan) if plan is not None else ""
    return f"{message} {gaps}" if gaps else message


def plan_hash_from_message(message: str) -> str | None:
    match = _PLAN.search(message or "")
    return match.group(1) if match else None


async def confirm_submission(ctx: Context, plan_hash: str, *, retry_of: str | None = None,
                             plan: WeatherPlan | None = None) -> str:
    """Ask the client to confirm; returns how the submission was approved. ``plan`` is what
    would run (for a retry, the failed or missing outputs only)."""
    try:
        session = ctx.session
    except ValueError:                        # called outside a client request (direct call)
        session = None
    capable = session is not None and session.check_client_capability(
        ClientCapabilities(elicitation=ElicitationCapability()))
    if not capable:
        raise OpenEPWError("APPROVAL_REQUIRED",
                           "Submitting needs a client that can confirm the reviewed plan with the person")
    result = await ctx.elicit(confirmation_message(plan_hash, retry_of=retry_of, plan=plan),
                              SubmitConfirmation)
    if not isinstance(result, AcceptedElicitation) or not result.data.approve:
        raise OpenEPWError("APPROVAL_DECLINED", "The plan was not approved; nothing was submitted")
    return "elicitation"


def approval_callback(is_approved: Callable[[str], bool]):
    """Client side: accept a confirmation only for a plan the person already approved."""

    async def callback(context: Any, params: Any) -> ElicitResult:
        plan_hash = plan_hash_from_message(getattr(params, "message", ""))
        if plan_hash and is_approved(plan_hash):
            return ElicitResult(action="accept", content={"approve": True})
        return ElicitResult(action="decline")

    return callback
