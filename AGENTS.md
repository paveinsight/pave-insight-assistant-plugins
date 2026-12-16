# Agent instructions

Apply PAVE Insight's value before cost policy. Start discretionary work when
its expected benefit clearly exceeds the remaining cost in time, tokens,
complexity and maintenance. Skip borderline work.

Verify the parts of the workflow affected by the change and fix problems in
the layer that owns them. Reuse existing behavior and checks that cover the
requested outcome. Run additional checks when they can change a decision or
are required.

Keep one owner and one conversation through implementation, review, CI and
verified issue closure. Resume that conversation after a wait. Hand off only
an essential action the owner cannot perform.

## Task cleanup

Stop task-owned processes and remove disposable checkouts, branches, temporary
files and diagnostics when their use ends, including after failure or
cancellation. Verify that the work is safely preserved and no active
dependency remains before removal. Verify cleanup and record why any
task-owned resources need to stay.

## LLM-friendly code

Use searchable domain names for files and symbols, keep behavior with its owning
module, and make dependencies and side effects explicit. Size files so an
ordinary change needs only relevant context. Keep related code together and
split independent responsibilities at useful boundaries. Make tests easy to
find. Before approval, trace an affected operation from its entry point to its
tests and require fixes for concrete navigation or scoping problems the change
introduces or worsens.
