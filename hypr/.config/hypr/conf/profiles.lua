-- Workspace profiles: SUPER+1..0 are the same keys in every profile.
-- A profile owns the workspaces offset+1 .. offset+10. The active profile is read
-- from the focused workspace, so jumping to a window elsewhere (ALT+TAB) follows along.
-- Only active on the hosts below; everywhere else the plain workspace binds stay.
local M = {}

local hosts = { ["elyes-laptop"] = true, ["elyes-arch"] = true }

M.list = {
    { id = "privat", name = "Privat", offset = 0 },
    { id = "schule", name = "Schule", offset = 10 },
}

-- slots the bar shows even while empty, per output (docked monitors)
local persistent = {
    ["DP-2"]     = { 1, 2, 3, 4, 5 },
    ["HDMI-A-2"] = { 6, 7, 8, 9, 10 },
}

local function hostname()
    local f = io.open("/etc/hostname")
    if not f then return "" end
    local name = f:read("l") or ""
    f:close()
    return name
end

M.enabled = hosts[hostname()] == true
M.waybar_cmd = M.enabled and "waybar -c ~/.config/waybar/config-profiles" or "waybar"
if not M.enabled then return M end

local run = (os.getenv("XDG_RUNTIME_DIR") or "/tmp") .. "/hypr-profiles"
local last = {} -- last[profile index][monitor name] = workspace id
local shown = 1 -- profile on the focused monitor at the last bar update

local function profile_of(id)
    if not id or id < 1 then return nil end
    local i = math.floor((id - 1) / 10) + 1
    return M.list[i] and i or nil
end

local function slot_of(id) return (id - 1) % 10 + 1 end

local function current()
    local ws = hl.get_active_workspace()
    return (ws and profile_of(ws.id)) or 1
end

local function index_of(id)
    for i, p in ipairs(M.list) do
        if p.id == id then return i end
    end
end

local function write(path, text)
    local f = io.open(path .. ".tmp", "w")
    if not f then return end
    f:write(text)
    f:close()
    os.rename(path .. ".tmp", path)
end

-- survive `hyprctl reload`, which starts a fresh Lua state
local function load_last()
    local f = io.open(run .. ".last")
    if not f then return end
    for line in f:lines() do
        local p, mon, ws = line:match("^(%d+) (%S+) (%d+)$")
        if p then
            p = tonumber(p)
            last[p] = last[p] or {}
            last[p][mon] = tonumber(ws)
        end
    end
    f:close()
end

local function remember()
    for _, m in ipairs(hl.get_monitors()) do
        local ws = m.active_workspace
        local p = ws and profile_of(ws.id)
        if p then
            last[p] = last[p] or {}
            last[p][m.name] = ws.id
        end
    end
    local lines = {}
    for p, mons in pairs(last) do
        for mon, ws in pairs(mons) do
            lines[#lines + 1] = ("%d %s %d"):format(p, mon, ws)
        end
    end
    write(run .. ".last", table.concat(lines, "\n") .. "\n")
end

-- one small JSON file per monitor and bar module, read by waybar/config-profiles
local function render()
    remember()
    local workspaces = hl.get_workspaces()
    local focused = hl.get_active_monitor()
    for _, m in ipairs(hl.get_monitors()) do
        local active = m.active_workspace
        local p = (active and profile_of(active.id)) or current()
        local profile = M.list[p]
        local slots = {}
        for _, slot in ipairs(persistent[m.name] or {}) do slots[slot] = "empty" end
        for _, ws in ipairs(workspaces) do
            if profile_of(ws.id) == p and ws.monitor and ws.monitor.name ~= m.name then
                slots[slot_of(ws.id)] = nil -- a persistent slot that currently lives elsewhere
            elseif profile_of(ws.id) == p and ws.monitor then
                if ws.has_urgent then
                    slots[slot_of(ws.id)] = "urgent"
                elseif not ws.is_empty then
                    slots[slot_of(ws.id)] = "occupied"
                else
                    slots[slot_of(ws.id)] = "empty"
                end
            end
        end
        if active and profile_of(active.id) == p then slots[slot_of(active.id)] = "active" end

        local base = run .. "." .. m.name .. "."
        write(base .. "name", ('{"text":"%s","class":["profile","%s"]}\n'):format(profile.name, profile.id))
        for slot = 1, 10 do
            local state = slots[slot]
            write(base .. slot, state
                and ('{"text":"%d","class":["ws","%s"]}\n'):format(slot % 10, state)
                or '{"text":""}\n')
        end
    end
    local ws = focused and focused.active_workspace
    shown = (ws and profile_of(ws.id)) or 1
    write(run .. ".current", M.list[shown].id .. "\n")
    hl.exec_cmd("pkill --require-handler -RTMIN+9 -x waybar")
end

local pending = false
local function refresh()
    if pending then return end
    pending = true
    -- deferred: during an event the workspace list is not settled yet
    hl.timer(function()
        pending = false
        render()
    end, { timeout = 60, type = "oneshot" })
end

local function focus(id) hl.dispatch(hl.dsp.focus({ workspace = id })) end

function M.workspace(slot) focus(M.list[current()].offset + slot) end

function M.move(slot)
    hl.dispatch(hl.dsp.window.move({ workspace = M.list[current()].offset + slot }))
end

-- workspace a monitor should show after switching to profile p
local function target_on(m, p)
    local function free(id)
        local ws = hl.get_workspace(id)
        return not ws or not ws.monitor or ws.monitor.name == m.name
    end
    local want = last[p] and last[p][m.name]
    if want and free(want) then return want end
    -- first visit: the monitor's first workspace, 1 on the laptop screen
    local offset = M.list[p].offset
    local first = (persistent[m.name] or {})[1] or 1
    for i = 0, 9 do
        local id = offset + (first - 1 + i) % 10 + 1
        if free(id) then return id end
    end
end

function M.switch(id)
    local p = index_of(id)
    if not p then return end
    remember()
    local monitors = hl.get_monitors()
    local focused = hl.get_active_monitor()
    local focused_name = focused and focused.name
    -- focused monitor last, so the cursor ends where it started
    table.sort(monitors, function(a, b)
        return a.name ~= focused_name and b.name == focused_name
    end)
    for _, m in ipairs(monitors) do
        local ws = m.active_workspace
        if ws and profile_of(ws.id) ~= p then
            local want = target_on(m, p)
            if want then
                if #monitors > 1 then hl.dispatch(hl.dsp.focus({ monitor = m.name })) end
                focus(want)
            end
        elseif #monitors > 1 and m.name == focused_name then
            hl.dispatch(hl.dsp.focus({ monitor = m.name }))
        end
    end
    refresh()
end

function M.toggle() M.switch(M.list[current() % #M.list + 1].id) end

-- SUPER+SHIFT+D: take the focused window to the next profile and follow it, onto the
-- workspace used there last
function M.send()
    local window = hl.get_active_window()
    local monitor = hl.get_active_monitor()
    if not window or not monitor then return end
    remember()
    local p = current() % #M.list + 1
    local want = target_on(monitor, p)
    if not want then return end
    hl.dispatch(hl.dsp.window.move({ workspace = want })) -- focus follows the window
    M.switch(M.list[p].id) -- brings any other monitor along
end

-- previous / next existing workspace on this monitor, without leaving the profile
function M.cycle(step, wrap)
    local active = hl.get_active_workspace()
    local mon = hl.get_active_monitor()
    if not active or not mon then return end
    local p = current()
    local ids = {}
    for _, ws in ipairs(hl.get_workspaces()) do
        if profile_of(ws.id) == p and ws.monitor and ws.monitor.name == mon.name then
            ids[#ids + 1] = ws.id
        end
    end
    table.sort(ids)
    for i, id in ipairs(ids) do
        if id == active.id then
            local j = i + step
            if wrap then j = (j - 1) % #ids + 1 end
            if ids[j] and ids[j] ~= id then focus(ids[j]) end
            return
        end
    end
end

-- Three-finger swipe: one workspace per swipe, as soon as the fingers have moved a
-- little, not only when they lift. Fingers to the left = next workspace.
local travel, fired = 0, false
local TRIGGER, FLICK = 10, 3

local function step() M.cycle(travel < 0 and 1 or -1) end

M.swipe = {
    start = function() travel, fired = 0, false end,
    update = function(e)
        travel = travel + e.delta.x
        if not fired and math.abs(travel) >= TRIGGER then
            fired = true
            step()
        end
    end,
    -- a flick that ended before the trigger still counts
    finish = function(e)
        if not fired and not e.cancelled and math.abs(travel) >= FLICK then step() end
    end,
}

load_last()

for _, event in ipairs({
    "workspace.active", "workspace.created", "workspace.removed", "workspace.move_to_monitor",
    "window.open", "window.destroy", "window.move_to_workspace", "window.urgent",
    "monitor.focused", "monitor.added", "monitor.removed", "config.reloaded", "hyprland.start",
}) do
    hl.on(event, refresh)
end

-- Hyprland gives a plugged-in monitor the lowest free workspace, which is in the first
-- profile: move it to the profile in use
hl.on("monitor.added", function()
    local p = shown
    hl.timer(function() M.switch(M.list[p].id) end, { timeout = 200, type = "oneshot" })
end)

-- read by the zunder `ws` plugin
local names = {}
for _, p in ipairs(M.list) do names[#names + 1] = ("%s\t%s\t%d"):format(p.id, p.name, p.offset) end
write(run .. ".list", table.concat(names, "\n") .. "\n")

_G.profiles = M -- for `hyprctl eval 'profiles.switch("schule")'`
refresh()

return M
