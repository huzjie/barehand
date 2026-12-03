"""Registry: single-tool mode by default, menu mode only for comparison."""
from .shell import ShellTool
from . import menu


class ToolRegistry(object):
    def __init__(self, mode="single", shell=None, menu_names=None):
        self.mode = mode
        self.shell = ShellTool(shell=shell)
        self.menu_names = list(menu_names or ["bash"])

    def tools(self):
        if self.mode == "single":
            return [self.shell]
        names = [n for n in self.menu_names if n != "bash"]
        return [self.shell] + [menu.MENU[n] for n in names if n in menu.MENU]

    def names(self):
        if self.mode == "single":
            return ["bash"]
        return list(self.menu_names)

    def describe(self):
        """What the prompt has to say about tools - one line, or twenty."""
        if self.mode == "single":
            return "bash only"
        return menu.render_menu()

    def spec_tokens(self):
        return 0 if self.mode == "single" else menu.menu_tokens()

    def execute(self, call, ctx):
        name = getattr(call, "tool", None) or "bash"
        if name == "bash" or name not in menu.MENU:
            return self.shell.run(call, ctx)
        args = _args(call)
        adapted = menu.adapt(name, args)
        if call.timeout is not None and adapted.timeout is None:
            adapted.timeout = call.timeout
        return self.shell.run(adapted, ctx)


def _args(call):
    import json
    try:
        data = json.loads(call.command)
        if isinstance(data, dict):
            return data
    except Exception:
        pass
    return {"path": call.command, "cmd": call.command}
