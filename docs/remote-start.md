# Remote start (experiment)

[Deutsch](de/fernstart.md)

**State: draft.** Firmware and circuit have not been tested on any machine. The normal firmware `washery.yaml` and the
ready-made firmware only read. Remote start is kept separately in `washery.fernstart.yaml` and is locked until you have entered
your own start command.

## The idea

1. Load the laundry, close the door, choose a programme, set a **late start time** on the machine and start it.
2. Home Assistant or the web page can bring this start time forward, for example when there is solar power.
3. If nothing happens or Washery fails, the machine starts at the time you set.

The start time on the machine is the permission. Without it nothing can be started remotely, and it only applies to this one
load. A washing machine should not run unattended, so only start it when someone is at home.

## What the firmware checks

- Only for AEG and Electrolux (MACS), and only once the machine has been detected from valid messages.
- The state is "Delayed start" and at most 10 seconds old, the door is closed, there is no error code.
- Only programme settings (`50`), start (`51 00 60`) and pause (`51 00 62`) are sent, only from the control panel to the main
  board. If anything else is in the list, everything stays locked. The motor controller is never addressed.
- The line must be silent for 50 ms. The device reads its own message back. If it is disturbed, there are at most two more
  attempts.
- The machine must answer with `98 <checksum>` and then report "Running". Otherwise "Remote start" says that you should check
  the machine. A command without an answer is not repeated.

## What speaks for and against it

- According to [esphome_electrolux_macs](https://github.com/agocsdaniel/esphome_electrolux_macs), the control panel, main board
  and the manufacturer's Wi-Fi module are connected to the same line.
- Start commands have been recorded on [EWX washing machines](https://github.com/agocsdaniel/esphome_electrolux_macs) and an
  [AEG dryer](https://github.com/Olaf-laboratory/aeg-dryer-macs-esphome) (`51 00 60 …`).
- No example is known of someone sending them. It is also open whether a start command during the delayed start is enough or
  whether pause and a new programme setting are needed first, and how the control panel reacts to messages it did not send.

## Circuit

In addition to the [reading circuit](hardware.md#circuit). The same warnings apply, the electronics are not isolated from the
mains.

![Circuit diagram for remote start](../gehaeuse/schaltplan-2-fernstart-en.png)

| Part | Purpose |
|---|---|
| Q1 BC547, Q2 BC557 | switch DATA to 5 V when D9 is at 3.3 V |
| R3, R5: 4.7 kΩ | base current for Q1 and Q2 |
| R4, R6: 10 kΩ | keep both transistors off while D9 is undefined, for example during boot |
| R7: 220 Ω | limits the current to about 22 mA if another device holds DATA at 0 V at the same time |

The draft assumes that DATA idles at 0 V and that every device only switches to 5 V. **You have to measure this on your own
machine first.**

220 Ω is a starting value for a line with about 900 Ω between DATA and GND, as measured on an unpowered AEG L6FB4047EP.
Together with the reading circuit this gives:

| Resistor R7 | DATA while sending | Current against a device at 0 V |
|---|---|---|
| 470 Ω | 3.1 V, not enough | 10 mA |
| **220 Ω** | **3.9 V** | **22 mA** |
| 150 Ω | 4.2 V | 33 mA |

The ESP reads its own message back at D10. With 3.9 V on DATA, 4.7 kΩ and 10 kΩ leave about 2.6 V there, about 2.5 V are
needed.

Common 5 V inputs only recognise a high level reliably from about 3.5 V. What the control panel really needs and how much
current it can take is unknown. So before you build this, measure how high DATA goes when the machine itself sends.

The [soldering plan](../gehaeuse/README.md#soldering-plan) puts the reading and starting circuits on a stripboard with 10 x 8
holes that fits the "Complete" enclosure.

## Order of steps

1. Install the reading circuit and check for a week whether state, door and time left are right.
2. Record the start command: open the "Bus" page, set a start time on the machine and start it. Then press pause by hand, set
   the start time to 0 and start. Use "Save as file". You need the messages from the control panel to the main board.
3. Check the idle level and the signal level of the line, then build the circuit and test it at your desk: without a signal on
   D9 the output must not pull towards 5 V, not even when switching on.
4. Enter the data part of the messages in `start_nachrichten`, for example `51 00 60 00 00 1B 03`, and install.
5. First attempt with an empty drum, standing next to the machine, with the tap and mains plug within reach.
