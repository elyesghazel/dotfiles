-- https://wiki.hypr.land/Configuring/Basics/Autostart/
hl.on("hyprland.start", function()
    -- core services
    hl.exec_cmd(require("conf.profiles").waybar_cmd)
    hl.exec_cmd("dunst")
    hl.exec_cmd("/usr/lib/polkit-kde-authentication-agent-1")
    hl.exec_cmd("zunder server")
    hl.exec_cmd("nm-applet")
    -- wallpaper & display
    hl.exec_cmd("awww-daemon")
    hl.exec_cmd("hyprctl dispatch focusmonitor DP-2")
    hl.exec_cmd("awww img ~/wallpapers/dt125-alpstein.png || awww img ~/wallpapers/DT2.jpg")

    -- external settings
    hl.exec_cmd("~/.config/ml4w-hyprland-settings/hyprctl.sh")

    -- clipboard history
    hl.exec_cmd("wl-paste --type text --watch cliphist store")
    hl.exec_cmd("wl-paste --type image --watch cliphist store")

    -- autologin (sddm) → lock immediately; remote unlock: pkill -USR1 hyprlock
    hl.exec_cmd("hyprlock")
    -- Sunshine's unit wants graphical-session.target, which plain Hyprland never reaches
    hl.exec_cmd("dbus-update-activation-environment --systemd WAYLAND_DISPLAY XDG_CURRENT_DESKTOP HYPRLAND_INSTANCE_SIGNATURE && systemctl --user start sunshine")
    hl.exec_cmd("hypridle")
    hl.exec_cmd("~/.local/bin/today --hidden")
    hl.exec_cmd("poweralertd")
    -- black lock screen below 7% on battery, unlocks on plug-in (no-op without a battery)
    hl.exec_cmd("battery-lock >> ~/.local/state/battery-lock.log 2>&1")
    hl.exec_cmd("quickshell -p /home/elyes/apps/qs-hyprview")
    hl.exec_cmd("sudo rc-service claude-cowork start")
end)
