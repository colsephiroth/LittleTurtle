-- LittleTurtle: bridge to OneForAll, which is a required dependency (see the .toc).
-- LittleTurtle builds on top of OneForAll and must not repeat what it already does.
local _, ns = ...

-- True when OneForAll's quality-of-life setting `key` is switched on,
-- e.g. ns:OneForAllHandles("sellJunk"). Modules use this to stand down.
-- Read at call time, so changes made in OneForAll's options apply immediately.
function ns:OneForAllHandles(key)
    local db = OneForAllDB
    local qol = type(db) == "table" and db.qol
    return type(qol) == "table" and qol[key] == true
end
