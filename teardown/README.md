# Teardown

Some things about the robot can only be found by opening it, and the examined robot has not been opened yet. The printed name of the
carrier board (the board that holds the computer's module), the revision of the control board, the plugs and screws, and the model of each single servo still have to be read there.
This part tells how to open the robot, how to picture and measure what you find, and how to bring the robot back. Nobody has tried it yet. What is
learned about a part then goes to that part's page under [hardware](../hardware/README.md).

The work goes in twelve layers, from the outside inward and back again. One point in it must never be skipped: the battery
comes out, and the supplies are measured to be dead, before anything behind them is touched. The battery input and the charger jack
[stay live with the power switch off](../hardware/power.md#what-is-live-when), so the switch alone does not make the robot safe to work on.
In the drawing this gate is layer 2. Everything after it is done without power, until the battery goes back in during layer 10.

```mermaid
flowchart TB
  running["Layer 1: read and photograph<br/>the running robot"] --> gate{"Layer 2: battery out<br/>and no voltage left?"}
  gate -- no --> stop[Go no further]
  gate -- yes --> outside["Layers 3 to 5:<br/>outside, lidar, arm"]
  outside --> boards["Layers 6 to 8: body,<br/>computer, control board"]
  boards --> legs["Layer 9: legs,<br/>servos, frame"]
  legs --> refit["Layers 10 and 11: refit,<br/>first power-on, measure"]
  refit --> close["Layer 12: close the body,<br/>stand, walk"]
```

- To open the robot, for the whole teardown or for one part, read the [teardown plan](teardown-plan.md), its safety rules first.
- To take pictures and readings that others can use, read [teardown photographs and measurements](teardown-photographs-and-measurements.md) before the first one.
- To note what came off, and to find its way back, keep the [teardown record](teardown-record.md). It is still empty.
- To put the robot together and switch it on again, follow [refitting and first power-on](refitting-and-first-power-on.md), also if you opened it for one part only.
- To see what still has to be found out, read the [open questions for the teardown](../overview/open-questions-teardown.md).

<!-- BEGIN GENERATED index part=teardown -->
- [Teardown plan](teardown-plan.md) -- How to take the robot apart and put it back working -- safety rules, the battery and power checks, what to photograph and measure at each layer, the tools, and which questions stay open.
- [Teardown photographs and measurements](teardown-photographs-and-measurements.md) -- How to photograph, measure and publish what a teardown shows -- light and views for a board, how to write down lengths, plugs, markings and continuity, and how to clean pictures of private data before publishing.
- [Teardown record](teardown-record.md) -- The log of a teardown, read backward to refit the robot -- each step with its fasteners and unplugged cables, notes for refitting, the photographs, and the checks that show whether everything works again. Still empty. _(outline)_
- [Refitting and first power-on](refitting-and-first-power-on.md) -- Layers 10 to 12 of the teardown -- put the robot together, look for a short, check voltages and servo positions before anything moves, measure under power with the body open, close it and walk.
<!-- END GENERATED -->
