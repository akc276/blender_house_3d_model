# Project Engineering & Architectural FAQ (`G0` + `G+1`)

Structured record of key engineering questions, pushbacks, and design decisions finalized during project planning.

---

## 1. Kitchen Greywater Exit Plan & Roach-Proofing (`G0` + `G1`)
- **Q:** *Can we link Kitchen greywater directly to the sewage line, or route it inside through `R13 Washroom` to keep cockroaches out of the house?*
- **Engineering Answer & Pushback:**
  - **Do NOT link Kitchen directly to indoor WC blackwater pipes:** Sewer gas & cockroaches travel back up floor traps into kitchens.
  - **Do NOT run a `35 ft` horizontal `2"` kitchen pipe across `R9`/`R10`/`R12` slabs to `R13`:** Long shallow indoor runs accumulate congealed cooking oil/ghee and cause hard-to-fix slab blockages.
  - **Adopted Design (Documented on PDF Page 1, Page 5 & 3D Street):**
    1. Keep a **water-sealed SS floor trap (`Nahani Trap + roach mesh`)** inside `R7`/`F-R7` Kitchen.
    2. Exit into flush **External Grease Interceptor (`GT-1`, `1'-6" × 1'-6"`) + Water-Sealed Gully Trap** along `R9`/`OW4` inside edge — 100% outdoors so cockroaches and grease stay outside indoor rooms.
    3. Run the straight `3"` exterior sullage pipe along `OW4`/`R9` driveway border to **`MH-1` Street Sewage Manhole** (`joining Garden OW2/R13/IC1..IC4 blackwater stack only outdoors at MH-1`).
- **Street Utilities (`15'-0"` Dead-End Street, Closed at `X = 60'-0"`, `Page 1` & `Page 5`):**
  - **Water Supply Nozzle (`WN-1`, `1"` Municipal Main):** Enters from Left open street (`-X`) -> **Street Nozzle & Isolation Valve (`WN-1`)** + NRV -> **`UGWT-1 (7,000 L)`** under `R12 Front Porch`.
  - **Sewage Manhole (`MH-1`, `6"` Municipal Sewer):** Collects `OW2/R13/IC1..IC4` blackwater + exterior Kitchen `GT-1` sullage at cast-iron **`MH-1` (`Ø 2'-0"`, `IL -2'-6"`)**, draining **East -> West (`-X`)** toward the main collector.

---

## 2. G+1 Master Bedroom, Walk-in Wardrobe & Synced Master Washroom (`Page 2`)
- **Q:** *Can we avoid an extra bedroom, place the single G+1 Bedroom in `F-H1` with a big attached washroom aligned to `OW2` & `R6`, and put a wardrobe buffer between room and washroom so `G0+G1` washroom plumbing syncs?*
- **Design Resolution:**
  - **Removed `[F-R1]` (`F-V1`) & `[F-R4 + F-R5]`:** Rear-South terrace stays Open Rear Terrace (`FUT-R1/R2/R4/R5`), giving `[F-R7]` Kitchen direct South daylight (`F-W2 4'-0"`).
  - **`[F-R8]` (ex-`F-H1`) Master Bedroom (`12'-0" × 14'-0"`, `168.0 sq. ft.`, over `G0 R8` -> West `OW2`):** `F-IW6` sits straight on Grid **`G-C` (`X = 232..241"`, `0` drop beams!)** aligned flush with `[F-R6D]` & `[F-R6]`, leaving **`[F-L1]` (`7'-11" × 14'-0"`, `110.8 sq. ft.`)** indoor Gallery leading straight through **`F-D8 (3'-0"`, `X = 196..232"` aligned flush with `[F-R8]`'s `F-IW6` wall)** into `[FUT-R5]`. Features `F-D7 6'-0"` Slider (`X=262..334"`) to North `F-T1`, `F-W4 4'-0"` West Garden window, and `6'-6"` Flush Almirah.
  - **`[F-R6D]` (ex-`F-DR`) Walk-in Wardrobe (`12'-0" × 5'-6"`, `66 sq. ft.`):** Sits directly between `[F-R8]` Master Bedroom (`F-IW2`) and `[F-R6]` Master Washroom (`F-D6` entry aligned on `R6` North wall, East wall `F-IW11` aligned straight on `G-C` / `F-IW6` `X = 232..241"`).
  - **`[F-R6]` Synced Master Washroom (`~112 sq. ft.`):**
    - Dry Vanity & Shower Zone: `12'-0" × 6'-1"` (`X = 241..385"`, `Y = 539.5..613"`).
    - Synced WC & Wet Core: **`5'-7½" × 7'-0"` (`X = 317.5..385"`, `Y = 622..706"`) stacked 100% directly over `G0 R3 Washroom`** (`100% G0+G1 vertical soil/waste/water stack sync along West OW2`, zero sunk slab over `G0 R6 Bedroom`).

---

## 3. Does Moving `F-R8` / `F-R6` / `F-R9` + `[F-R9S]` Increase `G0` Ceiling Beam Cost or Show Drop Beams Without POP? (`Page 7`)
- **Engineering Audit (`No-POP Zero-Drop Solution`):** **Net structural cost drops even further — `0"` hanging drop beams ANYWHERE on `G0` (`zero TB-GAL needed!`), even without a POP false ceiling.**
  - **Savings:** Aligning `[F-R8]` (`12'-0" × 14'-0"`) + `[F-R6D]` + `[F-R6]` onto **`OW2`, `G-3`, `G-4`, `G-5`, and `G-C`** **eliminates ~48 ft of off-grid mid-span transfer beams (`TB-1..3`) AND eliminates the `14'-0"` `TB-GAL` rib**!
  - **100% Flush Slab Bands (`TB-C4C5`, `TB-L1`, `TB-POCK_EW`, `TB-DR`):** `[F-R9]`, `[F-R9S]` (`F-C4C5`, `9'-6"`), `F-POCK`, and `[F-R6D]` (`TB-DR`, `12'-0"`) use lightweight `4.5"` AAC blocks carried by **`18" W × 6" D` flush concealed RCC slab bands** poured **100% inside the `6"` `G0` slab** (`0"` drop). `[F-R8]`'s `14'-0"` `F-IW6` wall (`X=232..241"`) stacks **100% directly on Grid `G-C` (`C10 <-> C14`)**!

---

## 4. `[F-R9S]` Front-of-Stairs Store Room (`9'-6" × 6'-6"`, `61.8 sq. ft.`) (`Pages 2 & 3`)
- **Q:** *Where should a dedicated `G+1` Store Room go without shrinking `F-R7` Kitchen ventilation or breaking `F-R8`?*
- **Design Resolution:**
  - Placed **directly North (front) of `[F-R9]` stairs** (`X = 14..128"`, `Y = 115..193"`, aligning its front wall `F-C4C5` flush with `G-2` / `R10` Study front wall line), with East wall stacked on `OW4` and West wall stacked on `G0 IW10`.
  - Entered straight from `[F-R9]` stair landing via **`F-D10 (2'-6")`**; keeps `[F-R7]` Kitchen (`F-W2` + `F-W3`), `[F-R8]` (`12'-0" × 14'-0"`), and `OHT-1`/`SWH-1`/compact West Solar PV (`0%` spread onto `[F-R9S]`) untouched, leaving **`8'-6"` front North-East terrace strip** ahead of `[F-R9S]` (`22'-5"` deep front North `F-T1` intact on West `22'-9"`).
  - **Daylight & Direct Terrace Exit (`F-W1B` + `F-D11`):** Since `[F-R9S]` covers `[F-R9]`'s old South wall, **`F-W1B`** sits on `[F-R9]`'s East wall (`X = 128"`) facing open `F-T1`, AND **`F-D11 (3'-0")` exterior door** sits in `[F-R9]`'s pocket South wall (`X = 140..176", Y = 228..234"`) opening `[F-R9]` Stair Lobby directly onto `F-T1` today & **`FUT-R10`** Study tomorrow (`F-V3` + `LPG-1F` sit along `[F-R9S]` South).

---

## 5. `R9` Driveway Staircase & `[F-R9]` Stacked Stair Hub (`Pages 1 & 2`)
- **Q:** *Why move `R5` stairs to `R9` Driveway, orient them facing `D9` parallel to `W4`, and stack `MS-STAIR` inside `[F-R9]`?*
- **Design Resolution:**
  - Opening `R5` (`5'-5" × 12'-0"`) into `R8` Middle Hall + widening `D5` to `4'-0"` gives step-free indoor circulation on `G0` (and keeps `R6` Almirah on `IW2` clear of `D7`).
  - `R9` Stair starts facing `D9` (living room door), climbs West parallel to `W4` window with `LPG Bay` / cabinet tucked below (`20'-0" × 9'-6"` unobstructed SUV parking behind `G1`).
  - **`[F-R9S]` Store (`LPG-1F`), `G0->1F` Sunroof, `MS-STAIR` (`1F -> Chhat`), `INV-BAT-1F` & `OTS-R2`:**
    1. **What is the cabinet outside `[F-R9S]` Store?** **`LPG-1F` (`LPG_FR7`, `3'-0" W × 2'-0" D × 2'-8" H`)** built into `[F-R9S]`'s South (`F-C4C5`, `F-T1`-facing) outer wall (`X=18..54"`, `Y=106..115"`). Sealed `4.5"` brick on `[F-R9S]`'s inside with louvered metal doors opening **only outdoors**, holding `2` LPG cylinders piped to **`[F-R7]` 1F Kitchen**.
    2. **Restored `G0->1F` Stairwell Sunroof (`[F-R9]`, `X=14..98"`, `Y=256..324"`):** Keeps the `+26'-0"` Chhat cut open above `G0->1F` 3-turn `R9` stairs, topped with a `10"` waterproof raised curb + `12mm` MS `sariya` security mesh + toughened glass sunroof lid (`FR9_Sunroof`) for natural daylight without leaks.
    3. **Open `3`-Turn (`4`-Flight) `MS-STAIR` (`1F -> +26'-0"` Chhat):** Wrapped cleanly inside `X=208..308.5"`, `Y=622..706"` (`20 × 7.5"` risers, `30"` flights) with bottom Step 1 opening freely into the **`[FUT-R5]/[FUT-R2]` terrace plaza (`X=208"`, `Y=626..676"`, zero blocking rail/wall)**, climbing `South -> East -> North ->` **`Top Flight 4` (`West`, `X=276.5 -> 232"`, `Y=622..650"`) running parallel to `F-IW1`** onto **`MS_Stair_TopRoofDeck` (`X=208..238"`, `Y=590..650"`)** -> straight out onto the `5'-6" × 12'-0"` open `+26'-0"` roof plaza (`0` wall or solar panel blocking exit!). **`INV-BAT-1F` (`4'-8" W × 2'-4" D`, `X=280.5..308.5"`, `Y=650..706"`)** tucks below `SE Landing 2` & `Flight 3` (`10.8"..40.8"` top clearance) along `F-IW13`.
    4. **`OTS-R2` Open Roof Over `R2` Back Lobby (`6'-0" × 3'-8"`, `X = 98..170"`, `Y = 634..678"`):** Sits inside `C17–C18–C22–C21` (`0` new beams, leaving `38"` clear West of `MS-STAIR`), topped with `12mm` MS `sariya` mesh + `13'-0"` E-W tracks + horizontal sliding cover pull-operated from `G0 R2` below (parks West over `X=24..98"`), complete with E/W rubber end-stops, East storm latch, soffit pulley cable, and **`R2_OTS_WallCleat` beside `[D2]`**. **`WM-R2` (`Washing Machine`)** sits in `R2`'s dry SE corner (`X=240..264", Y=680..704"`) shielded by solid `MS-STAIR` slab + lower **`2'-6"` `R2_WM_Chajja`**.
    5. **Unified `4'-10"` Front Roof Screen & Bed/TV Layouts:** All stepped North front parapets (`[F-R9S]`, `[F-R9]`, `[F-L1]`, `[F-R8]`) share the identical **`4'-10"` (`58.5"` w/ twin slate reveals)** front screen height so **100%** of the `8°` rooftop Solar PV cluster (`max 3'-8"` H) stays hidden from street View 1 & View 5. All bedrooms (`R4` West-headboard `OW4`, `R6` & `[F-R8]` East-headboard `OW2`) orient beds laterally out of direct door sightlines (`D6`, `D7`, `F-D5`) with dedicated `TV` consoles/screens opposite every bed & sofa (`R4, R6, R8, R10, R11, F-R8, F-L1`) synced in 2D plans and 3D!

---

## 6. Electrical, Structured `Cat6A` LAN, Lightning & Earthing Maintainability
- `MDB`, Net Meter, Solar ACDB & EV `16A` point mount on `R9` `IW10`; `8 kW Hybrid Inv + 8(+4) Bat Cab` (`INV-BAT-1F`) mounts outdoors under the **`2`-turn rear `MS-STAIR` mid-landing** beside `[F-R6]` WC (`~9 ft` shielded Solar DC drop down `F-IW13` to `INV-BAT-1F` + AC conduit down `IW1/OW4` to `MDB`).
- Dedicated `Cat6A` low-voltage PVC conduit loops connect **`R9`/`R10`** to **`R4`, `R6`, `R8`, `R11`, `F-R7`, and `F-R8`** (separate from AC conduits).
- **Lightning Protection (`LA`) & Earthing (`E1/E2/E3`):** Copper/GI Lightning Arrestor spike on **South-West (`SW`) `OHT-1` crown (`+33'-10"` over `[F-R6]` WC / West `OW2` shaft)** drops vertically straight down exterior `OW2` to **`E1`** (`zero roof-crossing copper strip`); `E2` (Solar DC/AC) & `E3` (Home DB) sit spaced in `OW2` West Garden Soil.
- **Rooftop Utility & Compact Single-Cluster `5+5+3` Solar PV (`Page 3`):** All rooftop equipment (`OHT-1` on SE `[F-R6]` WC / `G0 R3`; `SWH-1` on West `[F-R7]` Kitchen; restored `G0->1F` Sunroof over `[F-R9]`; open `1`-turn L-shape `MS-STAIR` exiting onto `5'-6"×12'-0"` open roof plaza) sits `100%` within Page 2's built `+26'-0"` Chhat polygon. Solar PV is **clustered tightly without scatter in ONE contiguous `3`-row (`5+5+3`) block (`[F-R8] + [F-R6D] + [F-L1]`, `19'-0" × 22'-4½"` = `~352 sq. ft.` setup space)** using standard Indian **`7'-6" × 3'-9"` (`89.7" × 44.6"` / `2278 × 1134 mm`, `27.8 sq. ft.`)** panels @ **`8°` True South (`+Y`)** (`6"` North-to-South rail base -> max ridge **`3'-8"`**, hidden well below the **`4'-10"`** North screen parapet while leaving `6'-8"` clear North of `OHT-1` and `5'-6"` open landing plaza at `MS-STAIR` top exit; `13` panels = **`7.15 kWp` @`550W` / `7.61 kWp` @`585W TOPCon`**).
