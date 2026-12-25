import time
import board
import adafruit_vl53l1x
import digitalio
from asyncio import sleep as async_sleep

#i2c = board.I2C()  # uses board.SCL and board.SDA
i2c_stemma = board.STEMMA_I2C()  # For using the built-in STEMMA QT connector on a microcontroller

xshut = [
    digitalio.DigitalInOut(board.D6),
    digitalio.DigitalInOut(board.D5),
]

for shutdown_pin in xshut:
    # Set the shutdown pins to output, and pull them low, shutting down the sensor.
    shutdown_pin.switch_to_output(value=False)
time.sleep(0.020) # Allow sensors to reset completely
# All VL53L1X sensors are now off.

sensors = []
# Change the address of the additional VL53L1X sensors.
for pin_number, shutdown_pin in enumerate(xshut):
    # Turn on one VL53L1X sensor
    shutdown_pin.value = True
    # Allow sensor to boot
    time.sleep(0.020)
    # Instantiate the VL53L1X I2C object and insert it into the list.
    # This also performs VL53L1X hardware check.
    sensor = adafruit_vl53l1x.VL53L1X(i2c_stemma)
    sensors.append(sensor)
    # This ensures no address change on one sensor board, specifically the last one in the series.
    if pin_number < len(xshut) - 1:
        # The default address is 0x29. Update it to an address that is not already in use.
        sensor.set_address(pin_number + 0x2a)

# Print the various sensor I2C addresses to the serial console.
#if i2c_stemma.try_lock():
#    print("Sensor I2C addresses:", [hex(x) for x in i2c_stemma.scan()])
#    i2c_stemma.unlock()

for s in sensors:
    s.distance_mode = 2 # 1: SHORT, 2: LONG
    s.timing_budget = 100 # in ms
    s.start_ranging()
    # Optional: Retrieve the sensor's model ID, module type, and mask revision
    #model_id, module_type, mask_rev = s.model_info

last_dist = [None] * len(sensors)

def median(data):
    sorted_data = sorted(data)
    n = len(sorted_data)
    mid = n // 2
    
    # Return the middle element for odd lengths, or the average of the two middle elements for even lengths
    if n % 2 == 1:
        return sorted_data[mid]
    else:
        return (sorted_data[mid - 1] + sorted_data[mid]) / 2

def print_stats_on_array(logger, orig_array):
    a = [v for v in orig_array if v]
    logger("Collected", len(a), "non-None samples in 2 seconds")
    if (len(a) == 0):
        return
    ave = sum(a)/len(a)
    med = median(a)
    logger(f"Min: {min(a)}, Max: {max(a)}, Ave: {ave}, Median: {med}")
    logger(f"First sample ({a[0]}) differs from long term median by {(10*abs(med-a[0])):.1f}mm")

def collect_timings(logger):
    global sensors
    dvals1 = []
    dvals2 = []
    start_time = time.monotonic()
    while True:
        if sensors[0].data_ready :
            dvals1.append(sensors[0].distance)
            sensors[0].clear_interrupt()
        if sensors[1].data_ready :
            dvals2.append(sensors[1].distance)
            sensors[1].clear_interrupt()
        time.sleep(0.001)
        if time.monotonic() - start_time > 2.0:
            break

    logger("Up:")
    print_stats_on_array(logger, dvals1)
    logger("Over:")
    print_stats_on_array(logger, dvals2)

async def loop_read_lidar():
    global sensors, last_dist
    while True:
        for i, s in enumerate(sensors): 
            if s.data_ready :
                reading = s.distance
                d = reading if reading is not None else 555.5 # If the distance is too great, sensor returns None
                last_dist[i] = int(d * 10)  # convert to mm
                s.clear_interrupt()
        await async_sleep(0.02) # 20 ms between readings


def get_distances():
    global last_dist
    return last_dist
