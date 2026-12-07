-- https://wiki.hypr.land/Configuring/Basics/Window-Rules/
-- hl.window_rule({
--     name  = "example",
--     match = { class = "^myapp$" },
--     float = true,
-- })

hl.window_rule({
    name   = "zunder-settings",
    match  = { title = "^zunder settings$" },
    float  = true,
    size   = "980 660",
    center = true,
})

-- zunder fades in and out quickly instead of sliding (speed: fadeLayersIn/Out in animations.lua)
hl.layer_rule({
    name      = "zunder-fade",
    match     = { namespace = "^zunder$" },
    animation = "fade",
})

-- today desktop app opens floating; Super+Space tiles it (today-toggle remembers)
hl.window_rule({
    name   = "today",
    match  = { class = "^today$" },
    float  = true,
    size   = "1500 940",
    center = true,
})

-- hyprwidgets: frosted glass behind the cards; the widgets fade themselves in and out
hl.layer_rule({
    name         = "hyprwidgets",
    match        = { namespace = "^hyprwidgets$" },
    blur         = true,
    ignore_alpha = 0.2,
    no_anim      = true,
})
