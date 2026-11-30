hl.config({
    gestures = {
        workspace_swipe_distance                = 150,
        workspace_swipe_min_speed_to_force      = 10,
        workspace_swipe_cancel_ratio            = 0.2,
        workspace_swipe_forever                 = true,
        workspace_swipe_create_new              = false,
        workspace_swipe_direction_lock          = false,
        workspace_swipe_direction_lock_threshold = 0,
    }
})

local profiles = require("conf.profiles")
if profiles.enabled then
    -- own swipe: the built-in one would run from one profile into the next
    hl.gesture({ fingers = 3, direction = "horizontal", action = profiles.swipe })
    hl.animation({ leaf = "workspaces", enabled = true, speed = 2.5, bezier = "easeOutExpo", style = "slide" })
    -- this touchpad reads a quick three-finger swipe as a three-finger tap (middle click)
    -- and no gesture arrives; libinput cannot switch off only that tap
    hl.config({ input = { touchpad = { tap_to_click = false } } })
else
    hl.gesture({ fingers = 3, direction = "horizontal", action = "workspace" })
end
hl.gesture({
    fingers   = 3,
    direction = "up",
    action    = function() hl.exec_cmd("zunder overview") end,
})

hl.gesture({
    fingers   = 3,
    direction = "down",
    action    = function() hl.exec_cmd("zunder hide") end,
})
