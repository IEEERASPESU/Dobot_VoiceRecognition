# Voice-Controlled Dobot Magician Arm

This project allows you to **control a Dobot Magician robotic arm using voice commands** in real time.  
Speech is captured through a microphone, converted to text using Google's Speech Recognition API, and translated into robot movement commands.

---

## Features

- Real-time speech recognition using `speech_recognition`
- Voice commands for 3D motion and suction control
- Continuous background listening in a separate thread
- Adjustable movement step size (`delta`)

---

## How It Works

1. The **listener thread** continuously records short snippets of speech and converts them to text using the `recognize_google()` API.
2. Recognized keywords (`left`, `right`, `up`, `down`, etc.) are pushed into a shared list called `stack`.
3. The **main thread** constantly checks for the latest command in `stack` and sends motion commands to the **Dobot Magician** through the `DobotEDU` library.
4. The process continues until you press **Ctrl + C**, which safely stops both threads.

---

## Supported Voice Commands

| Command      | Action                                  |
|---------------|------------------------------------------|
| `Move left`        | Move the arm left (−X direction)         |
| `Move right`       | Move the arm right (+X direction)        |
| `Move front`       | Move the arm forward (+Y direction)      |
| `Move back`        | Move the arm backward (−Y direction)     |
| `Move up`          | Move the arm upward (+Z direction)       |
| `Move down`        | Move the arm downward (−Z direction)     |
| `Suction on`       | Turn suction cup **on**                  |
| `Suction off`      | Turn suction cup **off**                 |
| `stop`             | Stop robot motion                        |

> **Tip:** Speech recognizers sometimes interpret “off” as “of,” so both are supported.

---

## Dependencies

Make sure you have the following Python libraries installed:

```bash
pip install speechrecognition
```

---

## Hardware Requirements

- **Dobot Magician** robotic arm
- **Working microphone**
- **Stable internet connection** (for Google Speech API)
- **Dobot Lab**

---

## How to Run

1. Open Dobot Lab in your browser and navigate to Python Lab.
2. Connect your Dobot Magician to your computer.
3. Upload this code and run the program (green flag).
4. Speak one of the supported commands (e.g., “move up”, “suction on”).
5. Stop the program (red box).

---

## Notes

- The recognizer calibrates ambient noise before each listening cycle. You can speed this up by reducing:
  ```python
  r.adjust_for_ambient_noise(source, duration=1)
  ```
  to a smaller duration.

- The code does not currently remove commands from the stack; it simply reads the latest one repeatedly.

- For better performance, ensure a quiet environment.

- Voice recognition uses Google’s free API — an internet connection is required.

- Since we are connecting to an api over the internet there will be some time lag before the instruction is recognised.

---

## Possible Improvements

- Configure the code to work on the rotational axes.
- Use the existing voice recognition in the dobot python lab.

---

Safety notes (important)
-------------------------
- Always run the robot with an empty workspace or with emergency stop within reach while testing. Start with very low sensitivity values and small safe coordinate ranges.
- Test movement logic without the end effector attached first. Use dry runs where the robot is moving in the air to confirm axes map the way you expect.

---

## Author

**Ashvin Lobo**  
Project: *Voice Controlled Dobot Magician*  
Language: *Python 3*  
Version: *1.0
