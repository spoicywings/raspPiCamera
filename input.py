import sys
import select
import termios
import tty
from gpiozero import Button
import time

"""
GPIO 26: Shutter
GPIO 19: Left/Up
GPIO 22: Select
GPIO 23: Right/Down
"""

class CameraInput:

    def __init__(self):

        # Enable keyboard input only when a terminal is available
        self.keyboard_enabled = sys.stdin.isatty()
        self.old_settings = None

        if self.keyboard_enabled:
            self.old_settings = termios.tcgetattr(sys.stdin)
            tty.setcbreak(sys.stdin.fileno())

        self.shutter = Button(
            26,
            pull_up=True,
            bounce_time=1.5
        )

        self.select = Button(
            22,
            pull_up=True,
            bounce_time=1.5
        )

        self.left = Button(
            19,
            pull_up=True,
            bounce_time=1.5
        )

        self.right = Button(
            23,
            pull_up=True,
            bounce_time=1.5
        )

    def get_command(self):

        if self.shutter.is_pressed:
            self.shutter.wait_for_release()
            time.sleep(0.05)
            return "SHUTTER"

        if self.select.is_pressed:
            self.select.wait_for_release()
            time.sleep(0.05)
            return "SELECT"

        if self.left.is_pressed:
            self.left.wait_for_release()
            time.sleep(0.05)
            return "LEFT"

        if self.right.is_pressed:
            self.right.wait_for_release()
            time.sleep(0.05)
            return "RIGHT"

        # Only check keyboard when a terminal is available
        if self.keyboard_enabled:

            if select.select([sys.stdin], [], [], 0)[0]:

                key = sys.stdin.read(1)

                if key in ("f", "F"):
                    return "AUTOFOCUS"

                elif key in ("a", "A"):
                    return "LEFT"

                elif key in ("d", "D"):
                    return "RIGHT"

                elif key == " ":
                    return "SELECT"

                elif key in ("q", "Q"):
                    return "QUIT"
                
                elif key in ("s", "S"):
                    return "SHUTTER"
                

        return None

    def close(self):

        # Restore terminal settings only if they were changed
        if self.keyboard_enabled and self.old_settings is not None:
            termios.tcsetattr(
                sys.stdin,
                termios.TCSADRAIN,
                self.old_settings
            )

        self.shutter.close()
        self.select.close()
        self.left.close()
        self.right.close()
