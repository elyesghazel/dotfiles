-- Hyprland Configuration
-- Documentation: https://wiki.hyprland.org

require("conf.monitor")
require("conf.autostart")
require("conf.cursor")
require("conf.environments")
require("conf.input")
require("conf.general")
require("conf.decoration")
require("conf.animations")
require("conf.layouts")
require("conf.gestures")
require("conf.misc")
require("conf.windowrules")
require("conf.binds")
pcall(require, "zunder") -- global keybinds set in zunder with Ctrl+B
require("conf.host")
pcall(require, "zunder-setup")
pcall(require, "hyprwidgets-setup")
pcall(require, "halo-setup")

hl.bind("CTRL + SHIFT + 2", hl.dsp.global("com.t3tools.T3Code:capture-window"))
