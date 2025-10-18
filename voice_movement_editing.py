from DobotEDU import *

import speech_recognition as sr
import threading
import time


# Create a speech recognizer and microphone object from the
# speech_recognition library. These are used by the listener thread
# to capture audio and convert it to text.
r = sr.Recognizer()
mic = sr.Microphone()


# Shared command stack. The listener thread appends recognised commands
# here and the main thread reads them to control the robot.
# Note: access to this list is not synchronized in this script and
# could cause race conditions in heavy concurrent usage.
stack = []

# Amount to move on each command.
delta = 3

# Control flag for the listening loop. When set to False the listener stops.
chk = True


def move():
    """Background thread: listen for short speech snippets and append
    recognised motion tokens to the shared `stack` list.

    This function uses Google's free recognizer via `recognize_google`, which
    requires an internet connection. It also performs a short ambient noise
    calibration on each loop (adjust_for_ambient_noise), which causes a small
    delay but helps with recognition in noisy environments.
    """
    print("Recording...")

    while chk:
        print("Listening")
        # Use the microphone as the audio source. The 'with' context will
        # open the stream and ensure it is properly closed afterwards.
        with mic as source:
            # Calibrate for ambient noise. Increasing `duration` improves
            # calibration but makes the loop slower.
            r.adjust_for_ambient_noise(source, duration=1)
            # Listen for up to 2 seconds of speech. This bounds how long
            # the recognizer waits for each utterance.
            audio = r.listen(source, phrase_time_limit=2)
        print("Captured")

        try:
            # Convert speech to text using Google's web API
            text = r.recognize_google(audio)
            print(text)

            # Basic keyword matching to map spoken words into motion tokens.
            if "right" in text:
                stack.append("right")
            elif "left" in text:
                stack.append("left")
            elif "up" in text:
                stack.append("up")
            elif "down" in text:
                stack.append("down")
            elif "front" in text:
                stack.append("front")
            elif "back" in text:
                stack.append("back")
            elif "stop" in text:
                stack.append("stop")
            # Use split() for 'on'/'off' checks to avoid matching substrings
            elif "on" in text.split():
                stack.append("on")
            elif ("of" in text.split()) or ("off" in text.split()):
                # Note: speech recognizers sometimes transcribe 'off' as 'of'
                stack.append("off")
            else:
                print("Say move left,right,up,down,suction on,suction off")

        except sr.RequestError:
            # API/network error
            print("AI unreachable")
            break
        except sr.UnknownValueError:
            # Unable to understand audio
            print("Unable to recognise")

    print("Stopped recording")


def record():
    #Main thread: spawn the listener and consume commands from `stack`.
    global chk
    worker = threading.Thread(target=move, daemon=True)
    worker.start()

    start = time.time()
    try:
        while True:
            # When no commands are available
            if len(stack) == 0:
                continue

            # Query the current pose from the robot.
            pose = magician.get_pose()
            x, y, z, r, j = pose['x'], pose['y'], pose['z'], pose['r'], pose['jointAngle']

            # Use the most recent command (stack[-1]). Note: the script
            # currently does not remove commands from the stack; it simply
            # re-reads the last command until the user says a new one.
            motion = stack[-1]

            #breaks the loop and stops the robot when motion is False
            if motion == False:
                break
            elif motion == "left":
                magician.ptp(mode=2, x=x - delta, y=y, z=z, r=r)
            elif motion == "right":
                magician.ptp(mode=2, x=x + delta, y=y, z=z, r=r)
            elif motion == "front":
                magician.ptp(mode=2, x=x, y=y + delta, z=z, r=r)
            elif motion == "back":
                magician.ptp(mode=2, x=x, y=y - delta, z=z, r=r)
            elif motion == "up":
                magician.ptp(mode=2, x=x, y=y, z=z + delta, r=r)
            elif motion == "down":
                magician.ptp(mode=2, x=x, y=y, z=z - delta, r=r)
            elif motion == "on":
                magician.set_endeffector_suctioncup(enable=True, on=True)
            elif motion == "off":
                magician.set_endeffector_suctioncup(enable=True, on=False)
            else:
                #For the stop condition.
                pass

    except KeyboardInterrupt:
        # Stop listening and exit when user presses Ctrl+C. However this may not work all the time and the program will need to be killed manually.
        print("Stopping")
        chk = False

    # Wait briefly for the worker to stop; don't block indefinitely.
    worker.join()
    print("Execution complete")


record()

