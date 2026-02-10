"""
Realtek AmebaD: PlatformIO platform implementation.

Registers the custom AmebaD platform with PlatformIO and resolves packages
(toolchain, framework, upload tools).
"""

from platformio.public import PlatformBase


class AmebadPlatform(PlatformBase):

    def configure_default_packages(self, variables, targets):
        framework = variables.get("pioframework", [])
        if "arduino" in framework:
            self.packages["framework-arduinoamebad"]["optional"] = False
        # Upload tools are bundled inside the framework package,
        # so no separate tool-amebad package is needed.
        return super().configure_default_packages(variables, targets)

    def get_boards(self, id_=None):
        result = super().get_boards(id_)
        if not result:
            return result
        if id_:
            return self._add_default_debug_tools(result)
        else:
            for key in result:
                result[key] = self._add_default_debug_tools(result[key])
        return result

    def _add_default_debug_tools(self, board):
        debug = board.manifest.get("debug", {})
        if "tools" not in debug:
            debug["tools"] = {}

        jlink = {
            "server": {
                "package": "tool-jlink",
                "arguments": [
                    "-singlerun",
                    "-if", "SWD",
                    "-select", "USB",
                    "-device", debug.get("jlink_device", "Cortex-M33"),
                    "-port", "2331"
                ],
                "executable": ("JLinkGDBServerCL.exe"
                               if "windows" in self.get_os_type()
                               else "JLinkGDBServer")
            }
        }
        debug["tools"].setdefault("jlink", jlink)
        board.manifest["debug"] = debug
        return board

    @staticmethod
    def get_os_type():
        import platform
        system = platform.system().lower()
        if "windows" in system:
            return "windows"
        if "darwin" in system:
            return "macos"
        return "linux"
