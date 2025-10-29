#!/usr/bin/env python3
"""HC-SR04 ultrasonic sensor driver for Raspberry Pi.

This script provides a small HCSR04 class which works on a Raspberry Pi using
RPi.GPIO (BCM pin numbering). When RPi.GPIO is not available (development on a
non-Pi machine) this module will simulate distances so you can test logic.

Wiring (example using BCM pins):
  TRIG -> GPIO23
  ECHO -> GPIO24 (use a voltage divider to drop ECHO to 3.3V if your module is 5V)
  VCC  -> 5V
  GND  -> GND

See README.md for details.
"""

import time
import argparse
import sys
import logging
import random

try:
	import RPi.GPIO as GPIO
	_HAS_GPIO = True
except Exception:
	GPIO = None
	_HAS_GPIO = False
	logging.warning('RPi.GPIO not available. Running in MOCK mode (no hardware access).')


class HCSR04:
	"""HC-SR04 helper for measuring distance in cm.

	Example:
	  sensor = HCSR04(trigger_pin=23, echo_pin=24)
	  print(sensor.distance_cm())
	"""

	SPEED_OF_SOUND_CM_S = 34300.0

	def __init__(self, trigger_pin=23, echo_pin=24, gpio_mode=None, timeout_s=0.04):
		self.trigger = int(trigger_pin)
		self.echo = int(echo_pin)
		self.timeout = float(timeout_s)

		if _HAS_GPIO:
			if gpio_mode is None:
				gpio_mode = GPIO.BCM
			GPIO.setmode(gpio_mode)
			GPIO.setwarnings(False)
			GPIO.setup(self.trigger, GPIO.OUT)
			GPIO.setup(self.echo, GPIO.IN)
			GPIO.output(self.trigger, False)

	def _measure_pulse(self):
		"""Send trigger and measure echo pulse duration in seconds. None on timeout."""
		if not _HAS_GPIO:
			# Simulate distance between 2cm and 400cm
			simulated_dist = random.uniform(2.0, 400.0)
			return (simulated_dist * 2.0) / self.SPEED_OF_SOUND_CM_S

		# Ensure trigger low for a short time
		GPIO.output(self.trigger, False)
		time.sleep(0.0005)

		# Send 10us pulse
		GPIO.output(self.trigger, True)
		time.sleep(0.00001)
		GPIO.output(self.trigger, False)

		start = time.perf_counter()
		timeout_time = start + self.timeout

		# Wait for echo high
		while GPIO.input(self.echo) == 0:
			start = time.perf_counter()
			if start >= timeout_time:
				return None

		# Wait for echo low
		end = time.perf_counter()
		while GPIO.input(self.echo) == 1:
			end = time.perf_counter()
			if end >= timeout_time:
				return None

		return end - start

	def distance_cm(self):
		duration = self._measure_pulse()
		if duration is None:
			return None
		return (duration * self.SPEED_OF_SOUND_CM_S) / 2.0

	def cleanup(self):
		if _HAS_GPIO:
			GPIO.cleanup()


def _parse_args():
	p = argparse.ArgumentParser(description='Measure distance with HC-SR04')
	p.add_argument('--trig', type=int, default=23, help='BCM pin for TRIG (default 23)')
	p.add_argument('--echo', type=int, default=24, help='BCM pin for ECHO (default 24)')
	p.add_argument('--count', type=int, default=0, help='Number of readings; 0 = continuous')
	p.add_argument('--interval', type=float, default=1.0, help='Seconds between readings')
	return p.parse_args()


def main():
	args = _parse_args()
	sensor = HCSR04(trigger_pin=args.trig, echo_pin=args.echo)

	try:
		reads = args.count
		while True:
			d = sensor.distance_cm()
			if d is None:
				print('Timeout (no echo)')
			else:
				print(f'Distance: {d:.2f} cm')

			if reads > 0:
				reads -= 1
				if reads == 0:
					break

			time.sleep(args.interval)

	except KeyboardInterrupt:
		print('\nExiting...')
	finally:
		sensor.cleanup()


if __name__ == '__main__':
	main()

