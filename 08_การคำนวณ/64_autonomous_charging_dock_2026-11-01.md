# 64 — แท่นชาร์จอัตโนมัติ ARIA: preliminary engineering design

> **หมายเหตุเลขไฟล์ (30 ธ.ค. 2026):** บันทึกนี้เดิมใช้เลข 23 บน Windows เปลี่ยนเลขเพราะซ้ำกับไฟล์อื่นตอนรวมงานสองเครื่อง ตัวเลขคำนวณไม่ได้แก้

Date: 2026-11-01 (Asia/Bangkok). Status: concept and design targets; not fabrication wiring, validated CAD, or measured performance. No firmware changed.

## Latest direction — wireless inductive charging (user clarification, 2026-11-01)

**[ผู้ใช้ยืนยัน] The requested interface is wireless charging, not a magnetic electrical connector.** The contact/pilot design below is retained as the earlier alternative. It is superseded as the preferred power-transfer interface; the navigation and safety workflow remain relevant. Previous contact resistance, contact ratings and adapter sizing do not establish the wireless system ratings.

Proposed chain: isolated DC supply → matched transmitter controller/resonant network/TX coil → magnetic coupling across enclosure and air gap → RX coil/resonant network/rectifier/regulator → compatible 4S CC/CV charger with system power path → documented BMS charging port → existing LiPo pack. SYS supplies Pi/ESP through correctly rated regulators. A wireless receiver is not automatically a 4S battery charger. No direct connection of an unregulated coil/rectifier to the battery.

Mechanical preference [ข้อเสนอ]: opposing vertical coil faces on the dock and the front of the robot, behind nonconductive covers; shallow guides and a mechanical stop define lateral position, angle and gap. Validate against actual brush, bumper and camera geometry. This is an engineering preference to reduce floor clearance/debris problems, not a measured superiority claim. An underside coil and floor pad remains an alternative after checking ground clearance and debris exposure. Stationary permanent magnets are optional alignment aids, not the energy source; any added magnets/metal require revalidation against the selected wireless module documentation.

Select a matched TX/RX module set first, with documented continuous receiver DC output, voltage, permitted gap/offset, thermal derating, communication/loss-of-receiver shutdown and foreign-object detection. Size receiver output for both battery charging and docked logic, then size the source for conversion/coupling losses at worst-case accepted alignment. Do not reuse the old adapter target or promise the old charge current without this budget. No exact wireless module, coil gap, operating frequency, adapter rating, efficiency or charge time is locked here.

Use the supplier-specified ferrite backing and metal clearance; place screws/chassis/battery outside the specified keep-out region. Measure both coil temperatures and battery temperature. Foreign conductive debris can heat in the field, particularly relevant to a vacuum robot. Validate FOD/thermal shutdown and EMI effects on camera, encoders, UART and localization in the final assembled enclosure; a bare-module test is insufficient.

Dock workflow: navigate → align → stop → receiver identification/low-power detection → enable controlled power → validate RX voltage and **battery-side** charging current (or valid full-charge status) → monitor temperature/status. No contact pilot is needed for wireless power; use the chosen TX/RX detection protocol. Loss of receiver or unacceptable alignment/temperature must reduce or stop transmission. Stop transfer before autonomous undocking.

First prototype gate: bench-test matched TX/RX with a current-limited source and dummy electronic load over expected gap/offset, record available continuous output and thermal behavior; then integrate the validated 4S charger/BMS and power path; only then mount on the robot. Gap, alignment and thermal operating margins remain [ยังไม่ตัดสินใจ] until module documentation and test data are available. No new numerical calculation is claimed in this clarification.

Primary sources inspected: [ADI AN-138](https://www.analog.com/en/resources/app-notes/an-138fc.html) for inductive TX/RX principles (its example charging IC is **not selected for this 4S pack**); [WPC foreign-object detection introduction](https://www.wirelesspowerconsortium.com/media/cd4ljryt/qi-v13-introduction.pdf); [Würth coil matching](https://www.we-online.com/en/products/components/service/mix-match). Older WPC material is used for physical principles, not a claim of current certification requirements.

## 64.1 Confirmed context and open interfaces

- [ผู้ใช้ยืนยัน] Existing GNB 4S 2200 mAh pack now has a balancing BMS. This supersedes the previous no-BMS assumption **for this proposed upgrade**. BMS model, current rating, protection thresholds, balancing current, temperature protection, and common P− versus separate C− ports remain unknown. See C48.
- [ผู้ใช้ยืนยัน] Goal is return from any reachable position in a room and dock automatically, not only local docking.
- [สเปก] Pack GNB22004S100A: 4S1P, 14.8 V nominal, 2200 mAh. Existing project target is 16.8 V full and 1C charging. Manufacturer page now lists 1C–5C; retain 1C as the design ceiling pending label/manual confirmation, not a newly claimed manufacturer maximum. See C49.
- [ตรวจซอร์ส] `src/pins.h` identifies ESP32-S3, wheel encoders, UART to Pi 5, camera lift/tilt, and reserved battery/current sensing. A reserved pin or telemetry value of zero is not a functioning sensor. C26 removed ultrasonic for manual operation; C27 records incomplete sensing. Do not assume obstacle/cliff safety exists.
- [ยังไม่ตัดสินใจ] Actual body width W, length L, wheelbase, front contact mounting space, folded camera optical pose, LiDAR placement, maximum floor threshold, and docking floor material. Use dimension variables until measured on the assembled robot. Existing scissor/servo conflicts C41/C45 must be closed or the mast mechanically secured in its travel pose before autonomous tests.
- [ขอบเขต] One mapped indoor floor, reachable dock with clear approach, ordinary lighting and traversable floor. Closed doors, moved dock, stairs, glass/low objects, loss of localization, and blocked paths require detection and safe failure; “anywhere” is not a guarantee when no path exists.

## 64.2 Chosen architecture

Recommended development baseline: Pi 5 runs ROS 2 Jazzy + Nav2, SLAM Toolbox for initial mapping and AMCL for localization in a saved map. Verify actual Pi OS/architecture and available CPU/USB/power before installation. This is a proposal, not an installed stack.

Sensors: 2D LiDAR with clear scan plane; actual wheel encoder feedback; IMU as an integration option; calibrated camera for AprilTag relative dock pose; front short-range distance sensor; physical bumper; downward cliff sensors if the accessible area includes drops. A planar LiDAR alone cannot see every low obstacle or drop. Choose exact sensor models only after reviewing their datasheets and mounting/power constraints; no purchase BOM is locked here.

Localization chain: map → odom → base_link; fixed calibrated base_link → lidar/camera transforms. Existing lift/tilt camera requires a reproducible measured docking pose and corresponding transform, or an additional fixed docking camera. A commanded servo angle alone is not proof of optical pose. Use a low/recessed contact layout only after checking brush and camera sight lines.

Pi planning → single command arbiter → existing UART velocity interface → ESP32 wheel closed-loop controller. ESP32 retains command expiry, watchdog, emergency stop, bumper/cliff handling, and charging movement interlock. The docking supervisor owns contact validation and aborts; hardware controls charging independently of Pi/Wi-Fi. Audit whether encoder/PID/telemetry currently work before treating the interface as usable for navigation.

Autonomous mode must not depend on an open browser heartbeat. Replace browser-dependent motion authorization with an explicit autonomy lease and Pi↔ESP heartbeat while preserving emergency stop and command expiry. Manual override first cancels the autonomous goal and stops motion; never allow two writers to the motors.

## 64.3 Mechanical concept

Front-in docking for a forward-facing camera. Wall-backed dock, fixed anti-slip base, no wheel-climbing ramp in the first prototype. Protect contacts from side brush, debris, and liquid. Rounded shallow funnel guides correct small lateral error; they must not clamp wheels or defeat bumper/cliff protection. Contacts engage only after most alignment is complete. Mechanical stop carries the push load; spring contacts do not act as the stop.

All dimensions below are [เป้าหมายออกแบบ], not measured CAD:

| Feature | Initial target | Verification |
|---|---|---|
| Dock outer width | W + 100 mm | Includes guides; confirm corridor access |
| Guide mouth clear width | W + 60 mm | ±30 mm geometric capture for zero yaw only |
| Guide throat clear width | W + 10 mm | ±5 mm nominal, subject to print and body tolerances |
| Guide depth | 120–150 mm | Rounded, compliant entrance; test yaw/wheel clearance |
| Base depth | 200–250 mm | Fix to wall/floor rather than relying on unspecified mass |
| Spring travel used in docking | 2–3 mm | Candidate contact must permit more travel without bottoming |
| Tag black-square side | 100–120 mm initial trial | Specify printed size; calibrate and test actual range/FOV |
| Staging distance from contact plane | 0.8 m initial target | Increase for footprint and turning clearance |
| Clear approach area | 1.0 m deep initial target | Side clearance determined from swept footprint |

Two broad robot pads (+/−), compliant replaceable dock contacts, plus one low-energy identification/pilot contact with common return: three functional contacts. Use one appropriately rated power contact per pole initially; if parallel contacts are later used, do not assume equal current sharing. Key/recess and space contacts so body misalignment cannot bridge polarities. Pilot opens before power contacts separate and closes after they are seated; ground engages first/disengages last where connector geometry permits. Final sequencing needs measured tolerance drawings. Pilot identification plus mechanical presence enables current-limited power; a random metal bridge must not activate full dock power.

Mechanical sizing calculations are in §64.6; chassis fastening, guide strength and contact forces need real part data. Require structural safety factor ≥2 against measured peak docking push load as an initial acceptance target, not an achieved result. Test a physical pull/slide load ≥2× measured docking push without base movement. Set motor force/current limit below verified structural and contact limits.

## 64.4 Electrical concept — conditioned on BMS topology

External enclosed, isolated AC/DC adapter → dock input protection → normally-off DC switch/eFuse with controlled inrush → dock contacts → robot reverse-current/input protection → **4S CC/CV charger with system power path**.

From charger: SYS → existing appropriately rated regulators → Pi/ESP logic; BAT → protected BMS charging port → 4S pack. Actual return connections must follow the exact BMS manual. With separate C− and P−, do not join them to create a shared ground or bypass protection; use an explicitly compatible topology/isolated interfaces where needed. Main discharge path, existing fuse, motor rails, and 12 V regulator headroom must be recalculated including BMS losses (open C9). Do not route motor discharge through a charger SYS output unless its entire current path is rated for measured stall current. During charging, drive/brush/blower are hardware inhibited.

Candidate to evaluate, not a finalized board: TI BQ25798, documented for 1–4 Li-ion/polymer cells, 3.6–24 V operating input, power path, battery thermistor monitoring and charging safety timer. A bare IC/reference board is not a ready-to-wire robot charger; review default registers, boot/reset behavior, 4S configuration, termination, NTC, inrush and BMS interaction. Keep charging disabled until valid 4S parameters are established. A balancing BMS does not replace CC/CV regulation or charger termination.

Targets: 20 V nominal dock supply; 16.8 V nominal pack CV (verify actual cell limit and charger worst-case regulation accuracy); initial test current 1.0 A, validated maximum 2.2 A. Hardware current limit must ensure actual battery current stays within 2.2 A including charger tolerance. For a ±5% current regulator, the commanded ceiling is ≤2.2/1.05 = 2.095 A; use ≤2.09 A until measured/calibrated. A 20 V/4 A adapter is a sizing target, not a verified product recommendation. All input parts must tolerate maximum adapter voltage and clamped transients; operate below working ratings, not absolute maxima.

Require pack temperature sensing attached to the battery, not only the charger IC; charge temperature limits follow the pack/BMS documentation (not yet available). Validate BMS protection/balance operation rather than assuming that “balance” implies every protection. Charge timeout, open/short temperature sensor, invalid cell count/voltage, contact bounce, reverse feed, brownout and BMS cutoff must disable charging. Fault recovery requires clear status and a controlled retry; do not automatically resume repeatedly after BMS overvoltage trips. Prefer per-cell telemetry; define a validated balancing dwell/completion policy so charger termination does not leave a persistently imbalanced pack.

Hardware defaults: dock power switch off after reset/lost pilot; robot reverse-blocking prevents battery voltage on exposed pads; charge IC autonomously enforces CC/CV/temperature/time protections after configuration. No direct 20 V connection to battery. No charge through 5-pin balance harness. No permanent trickle charging of the LiPo. A full-charge BMS disconnect must not be the normal termination mechanism.

## 64.5 Supervisor and feedback

IDLE / WORK → RETURN_REQUESTED → NAV_TO_STAGING → FIND_TAG → ALIGN → CREEP → VERIFY_CONTACT → CHARGING → FULL → UNDOCK. Any unsafe sensor/charger/localization condition → SAFE_STOP/FAULT.

- User return command or measured energy reserve requests return. Finish/cancel cleaning, turn off brush/blower, secure mast, navigate to staging, then use visual servoing. Initial final approach target ≤20 mm/s; commission for actual stiction and stopping distance. Near-contact tag loss stops motion unless a separately validated short-range approach controller has taken over. No blind search motions near stairs or unknown space.
- At contact: stop/brake; valid pilot and seating; protected soft power-up; validate dock voltage, charger/BMS status and **battery-side** positive charging current. Charger input current can be consumed entirely by Pi and is insufficient proof of charging. For a full pack, valid charger DONE + valid battery/cell readings may declare FULL without a positive current threshold. A contact switch alone never means CHARGING.
- Initial targets: stable seating for 1 s, charge-start verification within 10 s, at most 3 docking attempts. These are [เป้าหมายออกแบบ] requiring contact debounce and charger startup testing. Retreat only with rear path verified; no rear sensor means no automatic retreat. Time/energy limits apply across all retries.
- Undock: disable charge; request dock power-off; confirm charge current decays; release motor inhibit only in authorized undock state, then separate contacts under a validated sequence. If unable to confirm dock off, use a connector/switch arrangement rated for that event and stop rather than assuming it is safe.
- Lost localization/no path/too little reserve → stop, notify locally and on UI. Resume navigation only after pose/path recovery. Wi-Fi loss alone must not invalidate an otherwise healthy local autonomous controller.
- Proposed telemetry: dock_state, power_present, pilot_valid, contact_present, v_pack, v_cell[4] if available, i_battery_signed, t_pack, charger_status/fault, bms_status, localization_quality, return_reason, retry_count. Reserve message IDs after reviewing current protocol; no GPIO assignments made in this concept.

## 64.6 Calculation register

Every calculation below is provisional and has assumptions → formula → substitution with units → result → confidence. No physical measurements are claimed.

1. Battery charging ceiling: assume existing 2.2 Ah pack and design policy 1C. I = C_rate × Q = 1 h⁻¹ × 2.2 Ah = **2.2 A** [คำนวณจากสเปก + นโยบายออกแบบ]. Including candidate ±5% regulator tolerance: I_set ≤2.2 A/1.05 = **2.095 A**, choose ≤**2.09 A** [คำนวณ]. Does not increase the historical 1C policy.
2. Maximum nominal battery charge power: assume 16.8 V CV and conservative 2.2 A ceiling. P = VI = 16.8 V ×2.2 A = **36.96 W** [คำนวณ]. CV-stage current normally tapers; this is a sizing bound, not continuous measured power.
3. Dock source sizing: assume 90% charger efficiency, **20 W docked logic/sensor demand** at downstream loads, and 25% design reserve; motors off. P_req = (P_charge + P_logic)/η ×1.25 = (36.96 W+20 W)/0.90 ×1.25 = **79.11 W** [คำนวณจากประมาณการ]. A nominal 20 V×4 A = **80 W** source only narrowly covers this reserve. Available capacity above pre-reserve load: 80/63.29−1 = **26.4%**. If docked logic exceeds 20 W, lower charge current or upsize source. Measure camera/LiDAR/Pi worst-case and buck losses before purchase; do not use charger efficiency alone as total system efficiency after validation.
4. Contact path sizing: assume the same pre-reserve worst-case load and 20 V. I_in = (36.96 W+20 W)/(0.90×20 V) = **3.164 A** [คำนวณ]. Candidate **≥5 A continuous per power pole** at actual ambient/compression gives rating/load =5/3.164 = **1.58**, or 58% headroom [คำนวณ]. This is a selection target; current sharing, published rating conditions and thermal test must be checked. The full 4 A source may be drawn under limits; rate all protection/wiring for the chosen hardware current limit too.
5. Contact heat criterion: assume combined resistance of both power contacts **R_loop≤0.050 Ω** as a test target at end of life. ΔV=IR=3.164 A×0.050 Ω=**0.158 V**; P_loss=I²R=(3.164 A)²×0.050 Ω=**0.501 W**, total for the pair [คำนวณจากเป้าหมาย]. At 4 A hardware limit: **0.20 V, 0.80 W**. Pass only after measured temperature remains within contact/housing limits under dust and misalignment. Target temperature rise ≤15°C at rated test load is provisional, not a material safety guarantee.
6. Adapter voltage margin to candidate IC working ceiling: assume exactly 20 V and 24 V operating maximum. ΔV=24−20=**4 V**, 20% relative to 20 V [คำนวณจากสเปก]. Real margin =24 V−V_adapter,max−V_transient,residual; currently unknown. Include tolerance/OVP/clamp, never use the 30 V absolute maximum as a normal operating allowance.
7. Guide capture: assume body width W, no yaw, negligible compliance. e_mouth=(W+60−W)/2=**±30 mm**; e_throat=(W+10−W)/2=**±5 mm** [คำนวณจากเป้าหมาย]. At yaw θ use projected width W|cosθ|+L|sinθ| and actual swept footprint; no yaw capture tolerance is claimed without W/L. Manufacturing errors reduce both margins.
8. Final creep stopping: assume v=0.020 m/s, control reaction t=0.150 s, effective deceleration a=0.20 m/s² on level ground. d=vt+v²/(2a)=0.020×0.150+0.020²/(2×0.20)=**0.004 m =4 mm** [คำนวณจากประมาณการ]. Reserve ≥2× this model distance =**8 mm** before rigid collision, plus measured backlash, contact compliance and geometry errors. This is not an achieved stop distance; revise after latency/braking tests. If stiction prevents low-speed control, fix drive feedback before autonomous docking.
9. Return reserve example: assume P_return=25 W including new sensors, speed=0.15 m/s, reachable route=10 m, three 20 s approach attempts, contingency=60 s. t=10/0.15+3×20+60=**186.7 s**; E=P×t/3600=25×186.7/3600=**1.30 Wh**; factor 2 reserve=**2.59 Wh** [คำนวณจากประมาณการ]. Compare with measured usable energy **above** BMS/controller cutoff, not nominal pack energy or pack voltage alone. If those assumptions are exceeded, return earlier. No numeric SOC trigger is validated; old 15.2/14.0 V thresholds require BMS/headroom review.
10. Charge time scale: assume replenishing ΔQ=1.54 Ah (70% of nominal capacity) at actual 2.0 A CC. t_CC=ΔQ/I=1.54 Ah/2.0 A=**0.77 h=46.2 min** [คำนวณ]. Actual charging takes longer due to CV taper/balancing/thermal limits; no completion-time guarantee. Use measured charger DONE, not this timer.

## 64.7 Work packages and acceptance

Planning estimate [ประมาณการ]: 4–6 weeks if existing drive feedback works and hardware is available; otherwise 6–8+ weeks. Gates are sequential where safety depends on prior results, not a calendar guarantee.

| Phase | Work | Exit condition |
|---|---|---|
| A, 2–3 working days | Audit actual BMS/ports, chassis dimensions, regulators, telemetry, encoder/PID; measure docked/return load | Wiring interface and power budget verified; no dummy battery/current feedback |
| B, 3–5 days | Fixed bench charge assembly, then manually seat dock with guarded contacts | Stable power path with Pi on; no motion during charge; measured CC/CV, termination, BMS, NTC, power-loss and reverse-feed tests pass |
| C, 4–7 days | Install sensors; calibrate wheel geometry and TF; map/localize; integrate Nav2 and motor arbiter | Reach staging from mapped test positions; lose pose/blocked path leads to stop; obstacle/bumper/cliff tests pass |
| D, 3–5 days | Funnel prototype, tag pose estimation, visual alignment, contact/pilot and supervised docking | ≥19/20 docks under declared lighting/floor/offset envelope with ≤3 attempts each; no damaging impacts or unsafe recovery |
| E, 3–5 days | Low-reserve trigger, full return/charge/undock, fault injection and endurance | ≥29/30 full-cycle returns across ≥10 reachable start poses; log attempts, elapsed time, reserve and fault outcomes |

Acceptance percentages are prototype targets, not reliability certification. Include deliberately blocked dock, changed lighting, dirty contacts, moved tag, full battery, low battery, tag disappearance, disconnected BMS/temperature sensor, Pi/ESP reset, charger fault and loss of dock power. Inject electrical faults with current-limited instrumentation/dummy loads; do not deliberately short an exposed battery or overcharge cells. Existing 3-minute competition runtime is not evidence of indoor autonomous-return endurance.

Procurement categories: 2D LiDAR; optional IMU; short-range/bumper/cliff sensing; verified 4S charger/power-path board; battery thermistor and signed battery-current sensing; 20 V supply sized after measurements; rated spring contacts/pads/pilot; eFuse/reverse block/appropriate fusing; enclosure and wall-fixed guides. No price estimate or exact purchase BOM until interface audit.

## 64.8 Sources inspected 2026-11-01

- Local: `src/pins.h`, `src/robot/comm.cpp`, `platformio.ini`, calculation files 10/13/14/18/22 and project architecture. Current checkout contains unrelated user changes; preserved.
- Pack manufacturer (same exact model; newly lists 1C–5C): https://www.gaoneng.shop/products/gaoneng-gnb-4s-14.8v-2200mah-100c-xt60-lipo-battery
- TI candidate charger features/ratings (not finalized hardware): https://www.ti.com/product/BQ25798
- TI example balancing protector documentation, used only to distinguish protection/balancing from charging, **not identification of user's BMS**: https://www.ti.com/product/BQ77915
- Nav2 mapping/localization setup: https://docs.nav2.org/rolling/configuration_and_development/first_time_robot_setup_guide/sensors/mapping_localization/
- Nav2 Jazzy docking/staging/perception workflow: https://docs.nav2.org/jazzy/tutorials/general_tutorials/using_docking/

Next engineering gate: identify BMS/ports and measure actual chassis and power. The concept remains useful without those answers; final schematic, rated BOM and manufacturing CAD remain open.
