"""The only real tool: bash, with a model-chosen timeout."""
import os
import subprocess
import time

from ..core.types import ToolResult
from ..core.text import truncate_middle, strip_ansi
from .base import Tool
from . import guard, timeouts


class ShellTool(Tool):
    name = "bash"
    description = ("Run a shell command. Set `timeout` per command: short for probes, "
                   "long for builds. Output is returned head+tail truncated.")
    schema = {
        "command": "string (required) - the shell command to run",
        "timeout": "int (optional) - seconds; the runtime clamps to max_timeout",
        "note": "string (optional) - why this command, for the transcript",
    }

    def __init__(self, shell=None):
        self.shell = shell or "bash"

    def run(self, call, ctx):
        command = (call.command or "").strip()
        started = time.time()
        try:
            guard.check_static(command, ctx.policy)
            if ctx.policy is not None:
                ctx.policy.check_command(command)
        except Exception as exc:
            reason = getattr(exc, "message", str(exc))
            self._audit(ctx, command, "blocked", reason)
            return ToolResult(ok=False, blocked=reason, stderr=reason,
                              exit_code=126, elapsed=time.time() - started)

        timeout, chosen = timeouts.resolve_timeout(call, ctx)
        if ctx.dry_run:
            self._audit(ctx, command, "dry-run", "timeout=%ds" % timeout)
            return ToolResult(ok=True, stdout="[dry-run] " + command, timeout_used=timeout)

        self._audit(ctx, command, "allow", "timeout=%ds" % timeout)
        if ctx.executor is not None:
            ok, out, err, code, elapsed = ctx.executor(command, ctx.workspace, ctx.env, timeout)
        else:
            ok, out, err, code, elapsed, timed_out = self._spawn(command, ctx, timeout)
            if timed_out:
                return self._finish(ctx, ToolResult(
                    ok=False, stdout=self._clip(out, ctx), stderr=self._clip(err, ctx),
                    exit_code=code, elapsed=elapsed, timed_out=True,
                    timeout_used=timeout))
        return self._finish(ctx, ToolResult(ok=ok, stdout=self._clip(out, ctx),
                                           stderr=self._clip(err, ctx), exit_code=code,
                                           elapsed=elapsed, timeout_used=timeout))

    def _spawn(self, command, ctx, timeout):
        """Run one command; on timeout kill the *group*, not just the shell.

        Killing `bash -lc "sleep 300"` leaves the `sleep` orphaned and the wall
        clock keeps burning.  On POSIX we start a new session and kill the
        group; on Windows the child tree is not addressable this way, which is
        documented as a known limitation rather than papered over.
        """
        started = time.perf_counter()
        env = dict(ctx.env or os.environ)
        detached = os.name == "posix"
        proc = subprocess.Popen([self.shell, "-lc", command], cwd=ctx.workspace, env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                start_new_session=detached)
        try:
            out_b, err_b = proc.communicate(timeout=timeout)
            return (proc.returncode == 0, _decode(out_b), _decode(err_b), proc.returncode,
                    time.perf_counter() - started, False)
        except subprocess.TimeoutExpired:
            _terminate(proc, detached)
            out_b, err_b = proc.communicate()
            return (False, _decode(out_b), _decode(err_b), 124,
                    time.perf_counter() - started, True)
        except FileNotFoundError:
            return False, "", "shell not found: %s" % self.shell, 127, time.perf_counter() - started, False

    def _clip(self, text, ctx):
        return truncate_middle(strip_ansi(text or ""), int(ctx.max_output or 12000))

    def _finish(self, ctx, result):
        if result.truncated is False:
            raw_len = len(result.stdout) + len(result.stderr)
            result.truncated = raw_len >= int(ctx.max_output or 12000)
        return result

    def _audit(self, ctx, command, decision, reason):
        if ctx.audit is not None:
            ctx.audit.record(kind="tool", command=command, decision=decision,
                             reason=reason, run_id=ctx.run_id)


def _terminate(proc, detached):
    try:
        if detached:
            import signal
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        else:
            proc.kill()
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass


def _decode(data):
    if isinstance(data, bytes):
        return data.decode("utf-8", "replace")
    return data or ""
