# 3D Design Skills: servo, servo horn and FPV kit dimensions

[README на русском](README.ru.md)

Dimensions and STEP / STL models of bought parts that 3D-printed mounts are built around: the MG90D, MG90S, SG90 and
EMAX ES08MA II micro servos with their horns, and the Walksnail (Caddx) Ascent Lite+ kit with its FPV camera, VTX and antenna.
Every number comes with its limits and its source, so you can see what to trust and what to measure before printing.

The repository is also a [Claude Code plugin](#claude-code-plugin): Claude takes the sizes from here when it designs a servo
mount or a camera bracket.

| Part | How it was checked | Notes |
|---|---|---|
| **MG90D** | ✅ **verified by a human** on a real part: three horns, the tabs, the shaft position, the wire exit and the screws from the bag. Pockets for the two-arm and the cross horn are tested by printing. Body size and shaft height come from the manufacturer's table | [research](skills/servos/mg90d/research.md) |
| **MG90S** | from sources only. In photos its horns are almost the same as the MG90D ones | [research](skills/servos/mg90s/research.md) |
| **SG90** | the servo is from sources only. ✅ **The white horns are verified by a human:** the two-arm and the cross horn are measured with a caliper, checked against a photo and tried in printed test pockets | [research](skills/servos/sg90/research.md) |
| **EMAX ES08MA** | from sources only. It has horns of its own, scaled off a photo | [research](skills/servos/es08ma/research.md) |
| **Walksnail Ascent Lite+** | assembled on printed parts. Mounting with the stock screws is tested by printing, the screw head is measured. Overall sizes and hole spacing come from the datasheet, the rest is scaled off Caddx photos | [research](skills/fpv/ascent_lite_plus/research.md) |

The tables below are in English. The captions on the drawings, the notes and the comments in the files are in Russian.

## Servo dimensions: MG90D, MG90S, SG90, ES08MA

Heights are from the bottom of the body, lengths are along the tabs. Under each value are the limits to expect on a real
servo and [the source](#where-the-numbers-come-from). **Bold** means measured with a caliper.

<!-- sizes: servos -->

| Size, mm | MG90D | MG90S | SG90 | ES08MA |
| --- | --- | --- | --- | --- |
| Body, length × width × height | 22.8&nbsp;×&nbsp;12.2&nbsp;×&nbsp;28.5 | 22.8&nbsp;×&nbsp;12.2&nbsp;×&nbsp;28.5 | 22.2&nbsp;×&nbsp;11.8&nbsp;×&nbsp;26.2 | 23.5&nbsp;×&nbsp;11.5&nbsp;×&nbsp;24.0 |
| Body length `body_l` | 22.8<br><sub>22.6–23.0,&nbsp;datasheet</sub> | 22.8<br><sub>22.0–23.0,&nbsp;datasheet</sub> | 22.2<br><sub>22.0–23.1,&nbsp;drawing</sub> | 23.5<br><sub>23.0–24.0,&nbsp;photo</sub> |
| Body width `body_w` | 12.2<br><sub>12.0–12.4,&nbsp;datasheet</sub> | 12.2<br><sub>12.0–12.4,&nbsp;datasheet</sub> | 11.8<br><sub>11.5–12.2,&nbsp;drawing</sub> | 11.5<br><sub>11.5–11.9,&nbsp;drawing</sub> |
| Height of the rectangular part `body_top` | 22.7<br><sub>22.3–23.0,&nbsp;similar</sub> | 22.7<br><sub>22.3–23.0,&nbsp;photo</sub> | 22.2<br><sub>21.9–22.5,&nbsp;photo</sub> | 19.65<br><sub>19.4–19.9,&nbsp;drawing</sub> |
| Height to the top of the tower `tower_top` | 28.5<br><sub>28.0–28.7,&nbsp;datasheet</sub> | 28.5<br><sub>28.0–28.7,&nbsp;datasheet</sub> | 26.2<br><sub>25.7–27.0,&nbsp;photo</sub> | 24.0<br><sub>23.7–24.3,&nbsp;drawing</sub> |
| Height to the top of the shaft `spline_top` | 32.5<br><sub>32.0–32.8,&nbsp;datasheet</sub> | 32.5<br><sub>31.7–32.6,&nbsp;datasheet</sub> | 27.9<br><sub>27.5–30.3,&nbsp;photo</sub> | 27.6<br><sub>27.2–28.0,&nbsp;scaled</sub> |
| Height of the wire exit `cable_z` | **5.0**<br><sub>4.8–5.2,&nbsp;caliper</sub> | 5.1<br><sub>4.5–5.5,&nbsp;photo</sub> | 3.7<br><sub>1.4–4.5,&nbsp;scaled</sub> | 2.5<br><sub>1.5–4.0,&nbsp;scaled</sub> |
| Height of the tab underside `tab_bottom` | **18.7**<br><sub>18.6–18.8,&nbsp;caliper</sub> | 18.5<br><sub>18.3–21.0,&nbsp;datasheet</sub> | 16.0<br><sub>15.5–17.0,&nbsp;drawing</sub> | 15.0<br><sub>14.3–15.2,&nbsp;drawing</sub> |
| Tab thickness `tab_t` | **2.6**<br><sub>2.5–2.7,&nbsp;caliper</sub> | 2.5<br><sub>2.2–2.7,&nbsp;photo</sub> | 2.1<br><sub>2.0–2.5,&nbsp;photo</sub> | 1.8<br><sub>1.6–2.0,&nbsp;scaled</sub> |
| Length over the tabs `tab_l` | 31.5<br><sub>31.3–32.7,&nbsp;datasheet</sub> | 32.1<br><sub>32.0–32.7,&nbsp;datasheet</sub> | 32.2<br><sub>31.8–33.0,&nbsp;drawing</sub> | 32.0<br><sub>31.0–32.3,&nbsp;photo</sub> |
| Between the tab holes `hole_pitch` | **27.4**<br><sub>27.1–27.9,&nbsp;caliper</sub> | 28.0<br><sub>27.4–28.7,&nbsp;typical</sub> | 28.0<br><sub>27.5–28.3,&nbsp;photo</sub> | 27.6<br><sub>27.4–28.0,&nbsp;drawing</sub> |
| Tab holes, Ø `hole_d` | 2.2<br><sub>2.0–2.5,&nbsp;photo</sub> | 2.0<br><sub>1.9–2.3,&nbsp;typical</sub> | 2.0<br><sub>1.9–2.3,&nbsp;typical</sub> | 2.0<br><sub>1.9–2.2,&nbsp;scaled</sub> |
| Shaft axis from the end of the body `shaft_off` | **5.4**<br><sub>5.1–5.9,&nbsp;caliper</sub> | 5.8<br><sub>5.5–6.2,&nbsp;scaled</sub> | 6.0<br><sub>5.7–6.3,&nbsp;photo</sub> | 5.6<br><sub>5.4–5.9,&nbsp;scaled</sub> |
| Tower, Ø `tower_d` | 11.8<br><sub>11.5–12.0,&nbsp;similar</sub> | 11.8<br><sub>11.5–12.0,&nbsp;scaled</sub> | 11.6<br><sub>11.3–11.9,&nbsp;photo</sub> | 11.5<br><sub>11.2–11.9,&nbsp;scaled</sub> |
| Shaft over the splines, Ø `spline_d` | 4.8<br><sub>4.6–4.9,&nbsp;typical</sub> | 4.8<br><sub>4.6–4.9,&nbsp;typical</sub> | 4.8<br><sub>4.6–4.9,&nbsp;typical</sub> | 3.9<br><sub>3.8–4.0,&nbsp;datasheet</sub> |
| Spline teeth | 20<br><sub>counted on a photo</sub> | 20 or 21<br><sub>sources disagree</sub> | 21<br><sub>on most, check your horn</sub> | 15<br><sub>datasheet</sub> |
| Servo model | [STEP](skills/servos/mg90d/step/mg90d_servo.step)&nbsp;·&nbsp;[3D&nbsp;view](skills/servos/mg90d/stl/mg90d_servo.stl) | [STEP](skills/servos/mg90s/step/mg90s_servo.step)&nbsp;·&nbsp;[3D&nbsp;view](skills/servos/mg90s/stl/mg90s_servo.stl) | [STEP](skills/servos/sg90/step/sg90_servo.step)&nbsp;·&nbsp;[3D&nbsp;view](skills/servos/sg90/stl/sg90_servo.stl) | [STEP](skills/servos/es08ma/step/es08ma_servo.step)&nbsp;·&nbsp;[3D&nbsp;view](skills/servos/es08ma/stl/es08ma_servo.stl) |
| With the horn on | [STEP](skills/servos/mg90d/step/mg90d_assembly.step)&nbsp;·&nbsp;[3D&nbsp;view](skills/servos/mg90d/stl/mg90d_assembly.stl) | [STEP](skills/servos/mg90s/step/mg90s_assembly.step)&nbsp;·&nbsp;[3D&nbsp;view](skills/servos/mg90s/stl/mg90s_assembly.stl) | [STEP](skills/servos/sg90/step/sg90_assembly.step)&nbsp;·&nbsp;[3D&nbsp;view](skills/servos/sg90/stl/sg90_assembly.stl) | [STEP](skills/servos/es08ma/step/es08ma_assembly.step)&nbsp;·&nbsp;[3D&nbsp;view](skills/servos/es08ma/stl/es08ma_assembly.stl) |

<!-- /sizes -->

<img src="https://raw.githubusercontent.com/J2GIS/3d-design-skills/main/skills/servos/mg90d/servo.png" width="800" alt="MG90D micro servo dimensions in mm: body, mounting tabs, hole spacing, shaft and the screws from the bag">

The names next to the numbers on the drawings are the ones from the table. Black is a caliper, a datasheet or a number written
on a drawing, blue is scaled off a drawing or a photo, orange is taken from a similar part, a typical value or a rough
estimate. The same drawings of the MG90S, SG90 and ES08MA:

<img src="https://raw.githubusercontent.com/J2GIS/3d-design-skills/main/skills/servos/mg90s/servo.png" width="270" alt="MG90S servo dimensions drawing in mm"> <img src="https://raw.githubusercontent.com/J2GIS/3d-design-skills/main/skills/servos/sg90/servo.png" width="270" alt="SG90 9g servo dimensions drawing in mm"> <img src="https://raw.githubusercontent.com/J2GIS/3d-design-skills/main/skills/servos/es08ma/servo.png" width="270" alt="EMAX ES08MA servo dimensions drawing in mm">

What is easy to get wrong:

- **Tab height of the MG90D.** The Tower Pro table says 19.8 mm, a caliper on a real servo says 18.7, almost as on the MG90S.
- **Two bodies are sold as SG90.** The top of the shaft is about 28 mm above the bottom on the older one and about 30 mm on the
  digital one.
- **The ES08MA shaft** is 3.9 mm with 15 teeth. MG90 and SG90 horns do not fit it.
- **Travel.** On 1000–2000 µs the MG90D turns 90° in total and the SG90 about 95°. For the MG90S some sources say 180°, others
  90°.

Screws from the MG90D bag, two for the tabs and one for the shaft:

<!-- sizes: screws -->

| Size, mm | Tab screw | Shaft screw |
| --- | --- | --- |
| Thread, Ø `d` | 2.0<br><sub>1.9–2.1,&nbsp;own&nbsp;photo</sub> | 2.0<br><sub>1.9–2.1,&nbsp;own&nbsp;photo</sub> |
| Length under the head `len` | 8.0<br><sub>7.7–8.2,&nbsp;own&nbsp;photo</sub> | 4.0<br><sub>3.7–4.3,&nbsp;own&nbsp;photo</sub> |
| Head, Ø `head_d` | 5.0<br><sub>4.8–5.2,&nbsp;own&nbsp;photo</sub> | 4.2<br><sub>4.0–4.3,&nbsp;own&nbsp;photo</sub> |
| Head height `head_h` | 1.4<br><sub>1.2–1.7,&nbsp;own&nbsp;photo</sub> | 1.4<br><sub>1.2–1.6,&nbsp;own&nbsp;photo</sub> |
| Model | [STEP](skills/servos/mg90d/step/mg90d_screw_tab.step)&nbsp;·&nbsp;[3D&nbsp;view](skills/servos/mg90d/stl/mg90d_screw_tab.stl) | [STEP](skills/servos/mg90d/step/mg90d_screw_shaft.step)&nbsp;·&nbsp;[3D&nbsp;view](skills/servos/mg90d/stl/mg90d_screw_shaft.stl) |

<!-- /sizes -->

## Servo horn dimensions: MG90D, MG90S, SG90, ES08MA

### MG90D and MG90S horns, black

The sizes are taken from the MG90D horns. In a photo of an MG90S kit the lengths are the same within 0.15 mm, with two small
differences: the arms of the two-arm horn are 5.25 mm wide at the hub, and the sixth hole of the single-arm one is 1.3 mm.

<!-- sizes: mg90_horns -->

| Size, mm | Single-arm | Two-arm | Cross |
| --- | --- | --- | --- |
| Length, end to end `len` | **21.6**<br><sub>21.5–21.7,&nbsp;caliper</sub> | 31.2<br><sub>31.0–31.5,&nbsp;own&nbsp;photo</sub> | **33.6**<br><sub>33.5–33.7,&nbsp;caliper</sub> |
| Axis to the tip, long / opposite arm `long_r` `short_r` | – | – | 18.0&nbsp;/&nbsp;15.6<br><sub>17.8–18.1&nbsp;/&nbsp;15.5–15.8, own&nbsp;photo</sub> |
| Hub, Ø `hub_d` | **6.7**<br><sub>6.6–6.9,&nbsp;caliper</sub> | **6.7**<br><sub>6.6–6.9,&nbsp;caliper</sub> | **6.7**<br><sub>6.6–6.9,&nbsp;caliper</sub> |
| Arm width at the hub `w_hub` | 6.15<br><sub>6.0–6.3,&nbsp;own&nbsp;photo</sub> | 5.0<br><sub>4.9–5.1,&nbsp;own&nbsp;photo</sub> | 6.35&nbsp;/&nbsp;5.45<br><sub>6.2–6.5&nbsp;/&nbsp;5.3–5.6, own&nbsp;photo</sub> |
| Arm width at the tip `w_tip` | **3.9**<br><sub>3.8–4.1,&nbsp;caliper</sub> | **3.9**<br><sub>3.8–4.1,&nbsp;caliper</sub> | **4.0**<br><sub>3.9–4.1,&nbsp;caliper</sub> |
| Arm thickness `t` | 2.0<br><sub>1.9–2.1,&nbsp;similar</sub> | **2.0**<br><sub>1.9–2.1,&nbsp;caliper</sub> | 2.0<br><sub>1.9–2.1,&nbsp;similar</sub> |
| Axis to the first hole `hole1_r` | 4.9<br><sub>4.8–5.0,&nbsp;own&nbsp;photo</sub> | 4.4<br><sub>4.3–4.5,&nbsp;own&nbsp;photo</sub> | 4.9&nbsp;/&nbsp;4.4<br><sub>4.8–5.0&nbsp;/&nbsp;4.3–4.5, own&nbsp;photo</sub> |
| Between the holes `hole_step` | 1.95<br><sub>1.93–1.97,&nbsp;own&nbsp;photo</sub> | 1.95<br><sub>1.93–2.0,&nbsp;photo</sub> | 1.95<br><sub>1.93–1.98,&nbsp;own&nbsp;photo</sub> |
| Holes in an arm `holes` | 7<br><sub>6–7,&nbsp;own&nbsp;photo</sub> | 6<br><sub>6,&nbsp;own&nbsp;photo</sub> | 7&nbsp;/&nbsp;6<br><sub>7&nbsp;/&nbsp;6, own&nbsp;photo</sub> |
| Holes, Ø `hole_d` | 1.1<br><sub>1.0–1.2,&nbsp;own&nbsp;photo</sub> | 1.1<br><sub>1.0–1.2,&nbsp;own&nbsp;photo</sub> | 1.1<br><sub>1.0–1.2,&nbsp;own&nbsp;photo</sub> |
| Short bar, end to end `side_len` | – | – | **16.3**<br><sub>16.2–16.4,&nbsp;caliper</sub> |
| Short bar width `side_w` | – | – | **3.6**<br><sub>3.5–3.7,&nbsp;caliper</sub> |
| Short bar holes: first / spacing / per side `side_hole1_r` `side_hole_step` `side_holes` | – | – | 4.4&nbsp;/&nbsp;1.95&nbsp;/&nbsp;2<br><sub>4.3–4.5&nbsp;/&nbsp;1.9–2.05&nbsp;/&nbsp;2, own&nbsp;photo</sub> |
| Arm top to the hub bottom `hub_h` | 5.4<br><sub>4.9–5.9,&nbsp;similar</sub> | 5.4<br><sub>4.9–5.9,&nbsp;own&nbsp;photo</sub> | 5.4<br><sub>4.9–5.9,&nbsp;similar</sub> |
| Collar on top: Ø / height `ring_d` `ring_h` | 6.7&nbsp;/&nbsp;0.4<br><sub>6.6–7.0&nbsp;/&nbsp;0.2–0.6, similar</sub> | 6.7&nbsp;/&nbsp;**0.4**<br><sub>6.6–7.0&nbsp;/&nbsp;0.2–0.6, photo&nbsp;/&nbsp;caliper</sub> | 6.7&nbsp;/&nbsp;0.4<br><sub>6.6–7.0&nbsp;/&nbsp;0.2–0.6, similar</sub> |
| Arm top above the servo tower `above_tower` | 5.7<br><sub>5.0–6.3,&nbsp;similar</sub> | 5.7<br><sub>5.0–6.3,&nbsp;similar</sub> | 5.7<br><sub>5.0–6.3,&nbsp;similar</sub> |
| Shaft screw hole / head recess, Ø `screw_d` `recess_d` | 2.5&nbsp;/&nbsp;4.6<br><sub>2.3–2.7&nbsp;/&nbsp;4.4–4.8, photo</sub> | 2.5&nbsp;/&nbsp;4.6<br><sub>2.3–2.7&nbsp;/&nbsp;4.4–4.8, photo</sub> | 2.5&nbsp;/&nbsp;4.6<br><sub>2.3–2.7&nbsp;/&nbsp;4.4–4.8, photo</sub> |
| Model | [STEP](skills/servos/mg90d/step/mg90d_horn_single.step)&nbsp;·&nbsp;[3D&nbsp;view](skills/servos/mg90d/stl/mg90d_horn_single.stl) | [STEP](skills/servos/mg90d/step/mg90d_horn_double.step)&nbsp;·&nbsp;[3D&nbsp;view](skills/servos/mg90d/stl/mg90d_horn_double.stl) | [STEP](skills/servos/mg90d/step/mg90d_horn_cross.step)&nbsp;·&nbsp;[3D&nbsp;view](skills/servos/mg90d/stl/mg90d_horn_cross.stl) |

<!-- /sizes -->

<img src="https://raw.githubusercontent.com/J2GIS/3d-design-skills/main/skills/servos/mg90d/horns.png" width="800" alt="MG90D and MG90S servo horn dimensions in mm: single-arm, two-arm and cross horn with hole positions">

To check your own horn, print [horns.pdf](skills/servos/mg90d/horns.pdf) at 100 %: the outlines on its second page are 1:1.

### SG90 and ES08MA horns

The white SG90 horns are measured: the outline with a caliper, the holes and the shape of the ribs on a photo over a millimetre
grid. Count the holes on yours first: a shorter horn, about 32 mm long with six holes 2 mm apart, is sold as SG90 too. The white
horns only look like the black ones and do not go into a pocket made for the MG90D. The ES08MA horn is not measured yet, check
yours with a caliper before a tight fit.

<!-- sizes: other_horns -->

| Size, mm | SG90, two-arm | SG90, cross | ES08MA, two-arm |
| --- | --- | --- | --- |
| Length, end to end `len` | **36.0**<br><sub>35.7–36.1,&nbsp;caliper</sub> | **35.9**<br><sub>35.6–36.0,&nbsp;caliper</sub> | 55.0<br><sub>52.0–58.0,&nbsp;photo</sub> |
| Axis to the tip, long / opposite arm `long_r` `short_r` | – | 17.95&nbsp;/&nbsp;17.95<br><sub>17.8–18.1&nbsp;/&nbsp;17.8–18.1, own&nbsp;photo</sub> | – |
| Hub, Ø `hub_d` | **7.2**<br><sub>7.1–7.3,&nbsp;caliper</sub> | **7.1**<br><sub>7.0–7.2,&nbsp;caliper</sub> | 7.2<br><sub>6.8–7.4,&nbsp;photo</sub> |
| Arm width at the hub `w_hub` | **6.35**<br><sub>6.15–6.4,&nbsp;caliper</sub> | **6.6**&nbsp;/&nbsp;6.6<br><sub>6.4–6.65&nbsp;/&nbsp;6.4–6.65, caliper&nbsp;/&nbsp;own&nbsp;photo</sub> | 5.4<br><sub>5.2–5.6,&nbsp;photo</sub> |
| Arm width at the tip `w_tip` | **3.95**<br><sub>3.8–4.05,&nbsp;caliper</sub> | **4.75**<br><sub>4.55–4.85,&nbsp;caliper</sub> | 3.7<br><sub>3.5–3.9,&nbsp;photo</sub> |
| Arm thickness `t` | **2.0**<br><sub>1.9–2.1,&nbsp;caliper</sub> | **2.0**<br><sub>1.9–2.1,&nbsp;caliper</sub> | 1.75<br><sub>1.5–1.8,&nbsp;scaled</sub> |
| Axis to the first hole `hole1_r` | 6.0<br><sub>5.9–6.1,&nbsp;own&nbsp;photo</sub> | 6.0&nbsp;/&nbsp;6.0<br><sub>5.9–6.1&nbsp;/&nbsp;5.9–6.1, own&nbsp;photo</sub> | – |
| Between the holes `hole_step` | 2.5<br><sub>2.45–2.55,&nbsp;own&nbsp;photo</sub> | 2.5<br><sub>2.45–2.55,&nbsp;own&nbsp;photo</sub> | – |
| Holes in an arm `holes` | 5<br><sub>5,&nbsp;own&nbsp;photo</sub> | 5&nbsp;/&nbsp;5<br><sub>5&nbsp;/&nbsp;5, own&nbsp;photo</sub> | – |
| Holes, Ø `hole_d` | 1.2<br><sub>1.1–1.3,&nbsp;own&nbsp;photo</sub> | 1.2<br><sub>1.1–1.3,&nbsp;own&nbsp;photo</sub> | – |
| Slot instead of holes: width / start / end from the axis `slot_w` `slot_r0` `slot_r1` | – | – | 2.0&nbsp;/&nbsp;3.6&nbsp;/&nbsp;13.5<br><sub>1.4–2.1&nbsp;/&nbsp;3.4–4.3&nbsp;/&nbsp;12.5–14.0, photo</sub> |
| Short bar, end to end `side_len` | – | **18.8**<br><sub>18.6–18.9,&nbsp;caliper</sub> | – |
| Short bar width `side_w` | – | **3.8**<br><sub>3.6–3.85,&nbsp;caliper</sub> | – |
| Short bar holes: first / spacing / per side `side_hole1_r` `side_hole_step` `side_holes` | – | 5.0&nbsp;/&nbsp;2.5&nbsp;/&nbsp;2<br><sub>4.9–5.1&nbsp;/&nbsp;2.4–2.6&nbsp;/&nbsp;2, own&nbsp;photo</sub> | – |
| Arm top to the hub bottom `hub_h` | **4.2**<br><sub>4.1–4.4,&nbsp;caliper</sub> | 4.2<br><sub>4.1–4.4,&nbsp;similar</sub> | 3.7<br><sub>3.5–4.0,&nbsp;scaled</sub> |
| Collar on top: Ø / height `ring_d` `ring_h` | **7.4**&nbsp;/&nbsp;**0.8**<br><sub>7.2–7.5&nbsp;/&nbsp;0.7–0.9, caliper</sub> | **7.4**&nbsp;/&nbsp;0.8<br><sub>7.2–7.5&nbsp;/&nbsp;0.7–0.9, caliper&nbsp;/&nbsp;similar</sub> | 5.7&nbsp;/&nbsp;0.8<br><sub>5.4–7.2&nbsp;/&nbsp;0.6–0.9, scaled</sub> |
| Ribs on top along the arms: length / side width / middle width `rib_l` `rib_side_w` `rib_mid_w` | **9.7**&nbsp;/&nbsp;**0.7**&nbsp;/&nbsp;**0.5**<br><sub>9.5–10.0&nbsp;/&nbsp;0.6–0.8&nbsp;/&nbsp;0.4–0.6, caliper</sub> | **9.7**&nbsp;/&nbsp;**0.7**&nbsp;/&nbsp;**0.5**<br><sub>9.5–10.0&nbsp;/&nbsp;0.6–0.8&nbsp;/&nbsp;0.4–0.6, caliper</sub> | – |
| Arm top above the servo tower `above_tower` | 4.5<br><sub>3.5–5.0,&nbsp;similar</sub> | 4.5<br><sub>3.5–5.0,&nbsp;similar</sub> | 4.7<br><sub>4.5–4.9,&nbsp;scaled</sub> |
| Shaft screw hole / head recess, Ø `screw_d` `recess_d` | 2.3&nbsp;/&nbsp;4.7<br><sub>2.1–2.4&nbsp;/&nbsp;4.6–5.1, own&nbsp;photo</sub> | 2.3&nbsp;/&nbsp;4.9<br><sub>2.2–2.4&nbsp;/&nbsp;4.8–5.0, own&nbsp;photo</sub> | – |
| Model | [STEP](skills/servos/sg90/step/sg90_horn_double.step)&nbsp;·&nbsp;[3D&nbsp;view](skills/servos/sg90/stl/sg90_horn_double.stl) | [STEP](skills/servos/sg90/step/sg90_horn_cross.step)&nbsp;·&nbsp;[3D&nbsp;view](skills/servos/sg90/stl/sg90_horn_cross.stl) | [STEP](skills/servos/es08ma/step/es08ma_horn_double.step)&nbsp;·&nbsp;[3D&nbsp;view](skills/servos/es08ma/stl/es08ma_horn_double.stl) |

<!-- /sizes -->

<img src="https://raw.githubusercontent.com/J2GIS/3d-design-skills/main/skills/measure-part/example/sg90_horns.png" width="800" alt="White SG90 servo horn dimensions in mm: two-arm and cross horn with ribs, collar and hole positions">

The drawing shows the caliper readings. The jaws were pressed against the collar, 2.2 mm from the axis, so `w_hub` on it is
0.2–0.25 mm larger than in the table, where it is the width at the edge of the hub.

## Walksnail Ascent Lite+ dimensions: camera, VTX, antenna

<!-- sizes: ascent_lite_plus -->

The camera is 14.0&nbsp;×&nbsp;12.0&nbsp;×&nbsp;15.8 mm (width × height × depth), the VTX is 23.5&nbsp;×&nbsp;23.5&nbsp;×&nbsp;8.0 mm, its M2 mounting holes are 20.0&nbsp;×&nbsp;20.0 mm apart.

| Size | mm | From–to | Source |
| --- | --- | --- | --- |
| Camera width, over the side holes `camera w` | 14.0 | 13.8–14.2 | datasheet |
| Camera height `camera h` | 12.0 | 11.8–12.2 | datasheet |
| Camera depth, connector to lens `camera d` | 15.8 | 15.6–16.0 | datasheet |
| Camera side holes, from the rear `camera hole_from_rear` | 6.7 | 6.2–7.2 | photo |
| Camera side holes, Ø, looks like an M2 thread `camera hole_d` | 1.6 | 1.4–1.8 | photo |
| Camera side holes, depth `camera hole_depth` | 2.5 | 2.0–3.0 | photo |
| Lens, Ø `camera lens_d` | 8.9 | 8.7–9.1 | photo |
| VTX, side of the square `vtx side` | 23.5 | 23.3–23.7 | datasheet |
| VTX thickness `vtx t` | 8.0 | 7.8–8.2 | datasheet |
| VTX mounting holes, square pattern for M2 `vtx hole_pitch` | 20.0 | 19.9–20.1 | datasheet |
| Coax exit above the VTX bottom `vtx coax_z` | 5.4 | 4.9–5.9 | photo |
| USB port above the VTX bottom `vtx usb_z` | 2.7 | 2.2–3.2 | photo |
| Bind button (Link) from the antenna side `vtx link_y` | 7.2 | 6.7–7.7 | photo |
| Bind button (Link) above the VTX bottom `vtx link_z` | 5.9 | 5.5–6.3 | photo |
| Stock mounting screw, thread Ø `screw d` | 2.0 | 1.9–2.1 | datasheet |
| Stock mounting screw, length under the head `screw len` | 4.0 | 3.8–4.2 | datasheet |
| Stock mounting screw, head Ø `screw head_d` | **3.6** | 3.5–3.7 | caliper |
| Coax between the connectors `coax free_l` | 39.0 | 38.0–40.0 | photo |
| Coax, Ø `coax d` | 1.6 | 1.4–1.8 | photo |
| Antenna tube length `antenna len` | 27.0 | 26.5–27.5 | photo |
| Antenna tube, Ø `antenna d` | 4.1 | 3.9–4.3 | photo |
| Antenna cable, plug to tube `antenna cable_l` | 28.5 | 27.0–30.0 | photo |

<!-- /sizes -->

Models: camera [STEP](skills/fpv/ascent_lite_plus/step/ascent_lite_plus_camera.step) · [3D&nbsp;view](skills/fpv/ascent_lite_plus/stl/ascent_lite_plus_camera.stl),
VTX [STEP](skills/fpv/ascent_lite_plus/step/ascent_lite_plus_vtx.step) · [3D&nbsp;view](skills/fpv/ascent_lite_plus/stl/ascent_lite_plus_vtx.stl),
antenna [STEP](skills/fpv/ascent_lite_plus/step/ascent_lite_plus_antenna.step) · [3D&nbsp;view](skills/fpv/ascent_lite_plus/stl/ascent_lite_plus_antenna.stl).

What is easy to get wrong:

- **Ascent Lite without the plus** is different hardware: a 30.5 × 30.5 × 3.5 mm board with holes 25 × 25 mm apart, and the
  camera is 15.0 mm deep.
- **Only two of the four holes** in the bottom of the VTX are for mounting, on one diagonal. On the other one are the screws
  that hold the case together.
- **The "5.5 cm" coax** is that long with its connectors, only 39 mm are left between them.
- **To bind,** press the key in the recess. The white dot next to it, which the manual points at, is only a mark.
- **Without airflow** the VTX overheats in about 5 minutes.

## 3D models in STEP and STL

The tables link to a model of every part: STEP for CAD and STL, which GitHub shows in 3D right on its page. They are mock-ups
for checking fits and clearances in an assembly, and they hold only one value of each size, not its limits.

| Model | Where the origin is | What is only approximate |
|---|---|---|
| Servo | on the shaft axis, level with the tab underside. Z goes up the shaft, the wire leaves towards +X | the wire and the thread in the shaft. There are no splines or chamfers |
| Horn | on the axis, level with the arm top. The arms lie along X, the shaft socket is below | depth of the socket and of the screw recess |
| Screw | on the axis under the head. The head points up along Z | shape of the head. There is no thread |
| Camera | on the axis of the side holes. Y looks forward, Z up | – |
| VTX | in the centre of the bottom. Z points to the cooling fins, Y to the coax, X to the V G R T pads | the fins, connector slots and pads |
| Antenna | at the lower end of the tube, where the cable leaves. Z goes up | the thin part of the tube |

The cables of the FPV kit are left out, their shape depends on the layout.

## Fits tested by printing

Bambu Lab A1, PETG, 0.4 mm nozzle, 0.2 mm layers.

- **Pocket for a black MG90D horn,** two-arm or cross: the outline of the arms plus 0.2 mm on the width, 0.1 mm on each side.
  It is 2.2 mm deep for 2.0 mm arms. Small vertical ribs in the walls are crushed when the horn goes in, it clicks and has no
  play. [The whole recipe](skills/servos/SKILL.md#как-крепить-деталь-к-качалке), in Russian.
- **Pocket for a white SG90 horn:** the same outline, plus 0.2 mm on the width for the two-arm horn and plus 0.05 mm for the
  cross one. Ribs and a collar 0.8 mm high stand on top of these horns. If that side faces the floor of the pocket, the collar
  needs a hole and every rib a groove, or the horn stands on its ribs.
- **Screws through the horn:** drill its holes to 2.1 mm where the screws go, and use M2×6 into 1.7 mm holes in the plastic.
  M2×4 is short for this, it gets only 2 mm of plastic.
- **VTX wall:** 2.0 mm of plastic under the head of the stock M2×4 screw, 2.1 mm at most, and a plain 2.4 mm hole. Through
  4.0 mm the screw did not reach the thread.
- **Camera opening:** 14.2 mm for the 14.0 mm wide camera.

For an opening or a pocket take the upper limit of a size, for a support or a grip the lower one: then any real part fits.

## Example: FPV camera pan mount

[Ascent Lite+ Servo Gimbal 1D](https://github.com/J2GIS/ascent-lite-plus-servo-gimbal-1d) is a 3D-printed mount that turns the
Ascent Lite+ camera and its VTX together on one MG90D. All sizes of the bought parts in it come from here.

<a href="https://github.com/J2GIS/ascent-lite-plus-servo-gimbal-1d"><img src="https://raw.githubusercontent.com/J2GIS/ascent-lite-plus-servo-gimbal-1d/main/docs/fpv-camera-pan-mount.png" width="600" alt="Walksnail Ascent Lite+ camera and VTX on a 3D-printed pan mount with an MG90D servo"></a>

## Where the numbers come from

From the most trusted source to the least:

| Source | What it means |
|---|---|
| caliper | measured on a real part |
| own photo | read off a photo of the real part next to a 1:1 printout, about 0.1 mm |
| datasheet | text or a table of the manufacturer or a seller |
| drawing | written on a drawing |
| scaled | scaled off a drawing where it is not written |
| photo | scaled off a photo |
| similar | taken from a similar part |
| typical | a usual value without a source |

If a fit depends on a photo, a similar part or a typical value, measure yours first or print a small test piece. Links to the
sources and what they disagree about are in the `research.md` of each part.

Got one of these parts and a caliper? [Open an issue](https://github.com/J2GIS/3d-design-skills/issues) with what you measured,
most of all for the ES08MA horns and the SG90 itself. For the horns there is an
[A4 sheet to fill in](skills/measure-part/example/sg90_horns_blank.pdf), in Russian: the arrows show where to measure, the names
are the ones from the tables.

## Claude Code plugin

```
claude plugin marketplace add J2GIS/3d-design-skills
claude plugin install 3d-design-skills@j2gis
```

There are three skills. [servos](skills/servos/SKILL.md) and [fpv](skills/fpv/SKILL.md) give the sizes,
[measure-part](skills/measure-part/SKILL.md) helps to take them from a new part: Claude looks up what is known about it, draws it
with a name on every size, gives you a form for the caliper readings, checks them against a photo on a printed millimetre grid
and makes a test piece. They start by themselves when you talk about it, or by the commands `/3d-design-skills:servos`, `/3d-design-skills:fpv` and `/3d-design-skills:measure-part`. The
skills are written in Russian.

## Repository layout

One skill per type of part, one folder per model inside it:

```
scripts/           shared: checks the sizes, fills the README tables, draws, writes STEP and STL
skills/<type>/
  SKILL.md         common rules and a table, Claude picks the folder by it
  scripts/         models and drawings from the sizes
  <model>/
    sizes.toml     the sizes: value, limits, source
    research.md    where the numbers come from, where sources disagree, what to measure
    step/          mock-ups in STEP
    stl/           the same in STL, GitHub shows them in 3D
```

Servos also have a drawing, `servo.png`. A new type, motors or boards for example, is a new folder in `skills` with its own
`SKILL.md`. There are no sizes in `skills/measure-part`: it holds the way to measure a part, the scripts for the sheet and the
form, and an example.

`sizes.toml` comes first, the tables, drawings and models are made from it. After a change there:

```
python scripts/sizes.py                               # checks the files and says if the README is behind
python scripts/readme.py                              # tables in both READMEs
python skills/servos/scripts/model.py mg90d           # STEP and STL, needs build123d
python skills/servos/scripts/servo.py mg90d           # drawing of the body, needs matplotlib
python skills/servos/scripts/horns.py mg90d           # drawing of the horns, needs matplotlib
python skills/fpv/scripts/model.py ascent_lite_plus   # STEP and STL of the FPV kit
```

Needs Python 3.11 or newer. A model is written again only if it has changed.

## Licence

[BSD 3-Clause](LICENSE). The project has nothing to do with Tower Pro, EMAX, Caddx or Walksnail, the names only say which part
the sizes belong to.
