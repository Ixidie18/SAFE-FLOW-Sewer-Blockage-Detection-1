import RPi.GPIO as GPIO
import time

# --- Pin Configuration ---
TRIG_PIN = 23       # Ultrasonic Trigger
ECHO_PIN = 24       # Ultrasonic Echo
PROXIMITY_PIN = 17  # E18-D80NK Output

# --- GPIO Setup ---
GPIO.setmode(GPIO.BCM)
GPIO.setup(TRIG_PIN, GPIO.OUT)
GPIO.setup(ECHO_PIN, GPIO.IN)
GPIO.setup(PROXIMITY_PIN, GPIO.IN) # Proximity sensor usually needs a pull-up if not built-in, but standard E18 is often NPN open collector

def get_distance():
    """
    Sends a pulse to the ultrasonic sensor and measures the return echo 
    to calculate distance.
    """
    # Ensure trigger is low
    GPIO.output(TRIG_PIN, False)
    time.sleep(0.000002)
    
    # Send 10us pulse
    GPIO.output(TRIG_PIN, True)
    time.sleep(0.00001)
    GPIO.output(TRIG_PIN, False)
    
    # Variables to hold time
    pulse_start = time.time()
    pulse_end = time.time()
    
    # Wait for Echo to go HIGH (start of pulse)
    # Added a timeout check to prevent infinite loops if sensor disconnects
    timeout = time.time() + 0.1 
    while GPIO.input(ECHO_PIN) == 0:
        pulse_start = time.time()
        if pulse_start > timeout:
            return None # Sensor timeout/error

    # Wait for Echo to go LOW (end of pulse)
    while GPIO.input(ECHO_PIN) == 1:
        pulse_end = time.time()
        if pulse_end > timeout:
            return None # Sensor timeout/error
        
    pulse_duration = pulse_end - pulse_start          

    # Speed of sound = 34300 cm/s
    # Distance = (Time * Speed) / 2
    distance = (pulse_duration * 34300) / 2 
    return distance

print("System Active: Monitoring both sensors...")

try:
    while True:
        # 1. Always trigger Ultrasonic Measurement (to check both sensors at the same time)
        dist = get_distance()
        
        # 2. Check Proximity Sensor
        sensor_state = GPIO.input(PROXIMITY_PIN)
        
        if dist is not None:
            if sensor_state == GPIO.LOW:
                # Beam broken: Print distance in red and add alert
                print(f"    Calculated Distance: \033[91m{dist:.2f} cm\033[0m")
                print("\033[91mALERT: Beam broken! Object detected at close proximity!\033[0m")
            else:
                # Beam intact: Print distance in normal color
                print(f"    Calculated Distance: {dist:.2f} cm")
                print("Beam intact. No alert.")
        else:
            print("    Ultrasonic Error: Measurement timed out")
            if sensor_state == GPIO.LOW:
                print("\033[91mALERT: Beam broken! (Ultrasonic failed)\033[0m")
            else:
                print("Beam intact.")
        
        # General loop delay (checks every 0.5 seconds)
        time.sleep(0.5)

except KeyboardInterrupt:
    print("\nProgram stopped by user.")
    GPIO.cleanup()
