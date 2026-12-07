-- Written by halo (Setup > Start with the desktop). Starts it in the background.
hl.on("hyprland.start", function()
    hl.exec_cmd("halo --background")
end)
