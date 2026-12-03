# XY motor analysis, 2026-12-03 (2504AH(ANX) vs Excit3D MAX / Kraken)

Decision (Matthew): **keep the four LDO-42STH48-2504AH(ANX) XY motors.** They are a custom long-shaft part LDO makes for Annex.
The K3 is already over-specced for its travel: four XY motors and very short belt paths.
The full analysis and model are in `3d-printing-research/hardware/stepper-shootout-2026-12/`.

- **Run current today is 2.1 A; the rating is 2.5 A.**
  - Model estimate at 2.5 A: about 55 N·cm vs 46 N·cm at 2.1 A, about 18% more torque.
  - Worth doing only once the motors are water-cooled.
  - While they're air-cooled, a textbook temperature coefficient gives about 6–7% torque loss at 90 °C.
- **Plan:** water-cool the XY motors after a toolhead redesign that drops the server fans. Nothing is assigned yet.
- **The tmc_autotune motor is `ldo-42sth48-2504ah`.** In the autotune database that name is an alias of `ldo-42sth48-2504ac`.
