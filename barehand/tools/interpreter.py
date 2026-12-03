"""Execute a batch of calls, stopping at the first block."""
from ..core.types import ToolResult


def run_batch(registry, calls, ctx, stop_on_block=True):
    results = []
    for call in calls:
        result = registry.execute(call, ctx)
        results.append(result)
        if stop_on_block and result.blocked:
            break
    return results


def merge_observations(results):
    parts = []
    for index, result in enumerate(results):
        label = "result %d" % (index + 1) if len(results) > 1 else "result"
        parts.append("%s (exit=%d):\n%s" % (label, result.exit_code, result.observation()))
    return "\n\n".join(parts)


def all_ok(results):
    return all(r.ok for r in results)


def summed_elapsed(results):
    return round(sum(r.elapsed for r in results), 4)


def blocked_reason(results):
    for result in results:
        if result.blocked:
            return result.blocked
    return ""
