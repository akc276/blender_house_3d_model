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
  - **Removed `[F-R1]` (`F-V1`) & `[F-R4 + F-R5]`:** Rear-left & rear-center stay Open Rear Terrace (`FUT-R1/R2/R4/R5`), giving `[F-R7]` Kitchen direct North daylight (`F-W2 4'-0"`).
  - **`[F-R8]` (ex-`F-H1`) Master Bedroom (`16'-10" × 14'-9"`, `~248 sq. ft.`, over `G0 R8`):** Extends East to `OW2` (`X = 385..399"`), with `F-D7 6'-0"` Slider (`X=258..330"`) to `F-T1` Open Terrace, `F-W4 4'-0"` East Garden window, and `6'-6"` Flush Almirah.
  - **`[F-R6D]` (ex-`F-DR`) Walk-in Wardrobe (`12'-0" × 5'-6"`, `66 sq. ft.`):** Sits directly between `[F-R8]` Master Bedroom (`F-IW2`) and `[F-R6]` Master Washroom (`F-D6` entry aligned on `R6` South wall, West wall `F-IW11` aligned on `R6` West wall `X = 232..241"`).
  - **`[F-R6]` Synced Master Washroom (`~112 sq. ft.`):**
    - Dry Vanity & Shower Zone: `12'-0" × 6'-1"` (`X = 241..385"`, `Y = 539.5..613"`).
    - Synced WC & Wet Core: **`5'-7½" × 7'-0"` (`X = 317.5..385"`, `Y = 622..706"`) stacked 100% directly over `G0 R3 Washroom`** (`100% G0+G1 vertical soil/waste/water stack sync along OW2`, zero sunk slab over `G0 R6 Bedroom`).

---

## 3. Does Moving `F-R8` / `F-R6` / `F-R9` + `[F-R9S]` Increase `G0` Ceiling Beam Cost or Show Drop Beams Without POP? (`Page 7`)
- **Engineering Audit (`No-POP Zero-Drop Solution`):** **Net structural cost stays cost-neutral vs old `TB-1/2/3`, with `0"` hanging drop beam even without a POP false ceiling (`except TB-GAL 12"×10" shallow rib`).**
  - **Savings:** Extending `F-R8` & `F-R6` onto `OW2`, `G-3`, `G-4`, `G-5`, and `G-C` **eliminates ~48 ft of off-grid mid-span transfer beams (`TB-1`, `TB-2`, `TB-3`)** AND omits `[F-R1]` + `[F-R4]` + `[F-R5]` brickwork/roofing.
  - **No-POP Flush Slab Bands (`TB-C4C5`, `TB-L1`, `TB-POCK`, `TB-DR`) + `TB-GAL`:** `[F-R9]`, `[F-R9S]` (`F-C4C5`, `9'-6"`), `F-POCK`, and `[F-R6D]` (`TB-DR`, `12'-0"`) use **lightweight `4.5"` AAC blocks** carried by **`18" W × 6" D` flush concealed RCC slab bands** poured **100% inside the `6"` `G0` slab** (`0"` drop). `[F-R8]`'s `14'-0"` West Gallery wall (`F-IW6`) uses `TB-GAL (12"×10"` shallow rib between `HB2` & `HB3`).

---

## 4. `[F-R9S]` Front-of-Stairs Store Room (`9'-6" × 6'-6"`, `61.8 sq. ft.`) (`Pages 2 & 3`)
- **Q:** *Where should a dedicated `G+1` Store Room go without shrinking `F-R7` Kitchen ventilation or breaking `F-R8`?*
- **Design Resolution:**
  - Placed **directly South (front) of `[F-R9]` stairs** (`X = 14..128"`, `Y = 115..193"`, aligning its front wall `F-C4C5` flush with `G-2` / `R10` Study front wall line), with West wall stacked on `OW4` and East wall stacked on `G0 IW10`.
  - Entered straight from `[F-R9]` stair landing via **`F-D10 (2'-6")`**; keeps `[F-R7]` Kitchen (`F-W2` + `F-W3`), `[F-R8]` Master Suite, and `OHT-1`/`SWH-1`/compact East Solar PV (`0%` spread onto `[F-R9S]`) untouched, leaving **`8'-6"` front terrace strip** ahead of `[F-R9S]` (`22'-5"` deep front `F-T1` intact on East `22'-9"`).
  - **Daylight & Direct Terrace Exit (`F-W1B` + `F-D11`):** Since `[F-R9S]` covers `[F-R9]`'s old South wall, **`F-W1B`** sits on `[F-R9]`'s East wall (`X = 128"`) facing open `F-T1`, AND **`F-D11 (3'-0")` exterior door** sits in `[F-R9]`'s pocket South wall (`X = 140..176", Y = 228..234"`) opening `[F-R9]` Stair Lobby directly onto `F-T1` today & **`FUT-R10`** Study tomorrow (`F-V3` + `LPG-1F` sit along `[F-R9S]` South).

---

## 5. `R9` Driveway Staircase & `[F-R9]` Stacked Stair Hub (`Pages 1 & 2`)
- **Q:** *Why move `R5` stairs to `R9` Driveway, orient them facing `D9` parallel to `W4`, and stack `MS-STAIR` inside `[F-R9]`?*
- **Design Resolution:**
  - Opening `R5` (`5'-5" × 12'-0"`) into `R8` Middle Hall + widening `D5` to `4'-0"` gives step-free indoor circulation on `G0` (and keeps `R6` Almirah on `IW2` clear of `D7`).
  - `R9` Stair starts facing `D9` (living room door), climbs West parallel to `W4` window with `LPG Bay` / cabinet tucked below (`20'-0" × 9'-6"` unobstructed SUV parking behind `G1`).
  - **Inverter & Battery Placement (`INV-BAT-1F` Outdoors on `[F-R8]`'s North-Shaded `F-IW4` Wall):** Located on the **exterior North-facing `9"` masonry wall `F-IW4` of `[F-R8]`** (`X = 186..252"`, `Y = 259..283"`, `5'-6" W × 2'-0" D × 6'-6" H`, West of shifted `F-D7` Slider `X=258..330"`). Why **`F-IW4` > `[F-R9S] East`**:
    1. **Shortest PV DC Run (`~14–16 ft`):** Drops vertically straight from the compact `[F-R8]+[F-R6D]` Solar PV array immediately overhead (less DC drop + zero long horizontal roof trays).
    2. **Constant North Shade:** `F-IW4` faces North (`-Y`) under `[F-R8]`'s shade all day in Bhiwani heat — extending LiFePO4 battery life vs morning/sun-exposed `[F-R9S] East`.
    3. **`9"` Solid Brick Fire/Acoustic Barrier & Safe Distance:** `>16 ft` from `LPG-1F (Out)`, outside `[F-R9]` stair exit, and short `~10 ft` run along `G0 IW4 -> IW10 MDB`.

---

## 6. Electrical, Structured `Cat6A` LAN, Lightning & Earthing Maintainability
- `MDB`, Net Meter, Solar ACDB & EV `16A` point mount on `R9` `IW10`; `8 kW Hybrid Inv + 8(+4) Bat Cab` (`INV-BAT-1F`) mounts outdoors on `[F-R8]`'s shaded `9"` `F-IW4` exterior wall right below the PV array (`~14–16 ft` DC drop + straight `IW4->IW10` drop to `MDB`).
- Dedicated `Cat6A` low-voltage PVC conduit loops connect **`R9`/`R10`** to **`R4`, `R6`, `R8`, `R11`, `F-R7`, and `F-R8`** (separate from AC conduits).
- **Lightning Protection (`LA`) & Earthing (`E1/E2/E3`):** Copper/GI Lightning Arrestor spike on **right-rear (South-East) `OHT-1` crown (`+33'-10"` over `[F-R6]` WC / `OW2` shaft)** drops vertically straight down exterior `OW2` to **`E1`** (`zero roof-crossing copper strip`); `E2` (Solar DC/AC) & `E3` (Home DB) sit spaced in `OW2` Garden Soil.
- **Rooftop Utility & Compact Single-Cluster Solar PV (`Page 3`):** All rooftop equipment (`OHT-1` on SE `[F-R6]` WC / `G0 R3`; `SWH-1` on NW `[F-R7]` Kitchen; `MS-STAIR` low roof hatch in `[F-R9]`) sits `100%` within Page 2's built `+26'-0"` Chhat polygon. Solar PV is **clustered tightly without scatter in ONE contiguous East Chhat block (`[F-R8] + [F-R6D] + [F-R6] West`, `19'-0" × 26'-2"` = `~389 sq. ft.` setup space)** using standard Indian **`7'-6" × 3'-9"` (`89.7" × 44.6"` / `2278 × 1134 mm`, `27.8 sq. ft.`)** panels @ **`8°` True South** (`6"` South rail base -> max ridge **`4'-2.1"`**, strictly hidden behind the **`4'-10"`** front screen parapet; `13` panels = **`7.15 kWp` @`550W` / `7.61 kWp` @`585W TOPCon`**; or strictly **`12` panels = `6.60–7.02 kWp`** for zero morning `OHT-1` shadow on `P13`; `[F-R9S]` `104 sq. ft.` left panel-free, with optional `+2` panels = `+1.17 kWp` only if ever required).
