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

print("System Active: Waiting for beam break...")

try:
    while True:
        # 1. Check Proximity Sensor
        # E18-D80NK typically pulls to LOW (0) when an object is detected
        sensor_state = GPIO.input(PROXIMITY_PIN)
        
        if sensor_state == GPIO.LOW:
            print(">>> Beam broken! Object detected.")
            
            # 2. Trigger Ultrasonic Measurement
            dist = get_distance()
            
            if dist is not None:
                # Print distance in red color using ANSI escape codes
                print(f"    Calculated Distance: \033[91m{dist:.2f} cm\033[0m")
                # Add an alert message after showing the distance
                print("\033[91mALERT: Object detected at close proximity!\033[0m")
            else:
                print("    Ultrasonic Error: Measurement timed out")
                
            # Optional: Short delay to prevent flooding console while object remains
            time.sleep(0.5) 
            
        else:
            # If beam is NOT broken, do nothing (or just print status)
            print("Beam intact. No calculation.")
            
        # General loop delay (checks every 0.5 seconds as requested)
        time.sleep(0.5)

except KeyboardInterrupt:
    print("\nProgram stopped by user.")
    GPIO.cleanup()
