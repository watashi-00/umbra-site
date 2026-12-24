---
title: "Umbra differences"
description: "What Umbra changes relative to Lua today, stated plainly."
order: 0
---

Umbra is a standalone language derived from Lua, developed in the open at
[watashi-00/umbra](https://github.com/watashi-00/umbra). It is not the
official Lua distribution.

## Current state

There are no language changes yet. Umbra builds currently pin the exact
upstream Lua 5.5.1 commit, with stock syntax, semantics, standard
libraries, and C API. The reference chapters in this documentation are
therefore the Lua 5.5 reference manual, carried over with attribution.

The direction is optimization and general-purpose native additions that
serve any embedder, with stock Lua compatibility first and every change
gated on a measured gain. When a change lands, this page is where the
difference gets documented, next to the chapter it affects.

## Attribution

Lua is designed, implemented, and maintained by a team at PUC-Rio in
Brazil. The reference manual text is copyright © 2020–2026 Lua.org,
PUC-Rio, available under the MIT license, the same license as Lua
itself. The official manual lives at
[lua.org/manual/5.5](https://www.lua.org/manual/5.5/).
