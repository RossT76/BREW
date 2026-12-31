# BREW - Japantown Cafe

**Version 1.6.0** | **Cyberpunk 2077 patch 2.51 with Phantom Liberty**

Turns a boarded-up building in Japantown, Westbrook into **BREW**, a new coffee shop that's about to open — with outdoor seating, neon signs, working doors, a staffed food counter, indoor tables, a self-service corner, and its own fast travel point.

## Features

- Glass shop front with a neon **BREW** sign and glowing coffee cup
- Outdoor tables, chairs, and BREW umbrellas in brand colours, with 12 usable seats
- Staffed food counter inside: wooden worktop, food display, sink, coffee machines, menu board and pick-up area
- Two members of staff in BREW aprons who sell all six BREW items at the till, and six customers, plus fifteen lantern-lit indoor tables with 56 free usable seats and four booths with eight more
- Working front doors
- Four self-service vending machines inside selling six custom BREW drinks and foods (**BREW Coffee**, **BREW Tea**, **BREW Water**, **BREW Sandwich**, **BREW Pastry**, **BREW Noodle Pot**) with custom icons and button artwork
- Two BREW robots that walk around inside, and four retractable ceiling turrets that lower and face you as a warning (they never fire) if you hit one
- BREW posters, branded bins, and planters
- Persistent bar map marker and a **BREW** fast travel point that unlocks on your first visit
- Removes the original boarded-up front, tarps, pipe pieces, ceiling light, and surrounding street rubbish

## Requirements

- Cyberpunk 2077 patch 2.51
- Phantom Liberty
- [RED4ext](https://www.nexusmods.com/cyberpunk2077/mods/2380)
- [ArchiveXL](https://www.nexusmods.com/cyberpunk2077/mods/4198)
- [TweakXL](https://www.nexusmods.com/cyberpunk2077/mods/4197)
- [Codeware](https://www.nexusmods.com/cyberpunk2077/mods/7780)
- [redscript](https://www.nexusmods.com/cyberpunk2077/mods/1511)
- [Cyber Engine Tweaks](https://www.nexusmods.com/cyberpunk2077/mods/107)
- [Native Interactions Framework](https://www.nexusmods.com/cyberpunk2077/mods/16300) (usable seats)

## Installation

Copy the `archive`, `bin`, and `r6` folders into your Cyberpunk 2077 installation directory (or install the packaged release zip via Vortex).

## Repository Layout

```text
archive/pc/mod/
  BREW_JapantownCafe.archive           # Main cafe meshes, materials, streaming blocks
  BREW_JapantownCafe.archive.xl        # Streaming block mount & sector node removals
  BREW_JapantownCafe_Items.archive     # Custom item localization & icon/button atlases
  BREW_JapantownCafe_Items.archive.xl  # Localization manifest
  BREW_JapantownCafe_Robots.archive    # BREW robots and ceiling turrets
  BREW_JapantownCafe_Staff.archive     # Counter staff, uniforms & animation spots
bin/x64/plugins/cyber_engine_tweaks/mods/
  BrewBarMarker/init.lua               # Persistent map marker & fast travel registration
  BrewRobots/init.lua                  # Robot patrols & turret warning
  nativeInteractions/projects/
    BREW_JapantownCafe.json            # 12 outdoor and 64 indoor usable seats
r6/scripts/BREW_JapantownCafe/
  brew_people.reds                     # Counter staff, customers & the shop at the till
  brew_vending.reds                    # Self-service vending machine menu & icon fix
r6/tweaks/
  BREW_JapantownCafe.yaml              # BREW fast travel point TweakDB record
  zz_BREW_Items.yaml                   # 6 BREW consumables & vending vendor stocks
  zz_BREW_Robots.yaml                  # BREW robot record (unarmed, no reactions)
  zz_BREW_Staff.yaml                   # Counter staff & customer records, counter shop
source/counter/                        # Food counter, tables, signs & staff build scripts
source/robots/                         # Robot logo artwork & build script
source/items/                          # WolvenKit localization JSON source & build script
docs/                                  # Changelog, README, and Nexus page text
custom_assets/, recolour/              # Artwork, model scripts & extraction scripts
worldbuilder/                          # Latest World Builder layout
release/                               # Nexus page pictures
```

## Disclaimer

This is an unofficial fan work and is not approved or endorsed by CD PROJEKT RED. Cyberpunk 2077 and its assets belong to CD PROJEKT RED.
