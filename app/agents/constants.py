# Author: Ala Rmida
# Liquid level to restart machine after full liquid level shutdown
LIQUID_LEVEL_RESTART = 9

# Maximum liquid capacity in a scale of 10
MAX_LIQUID_LEVEL = 10

# Minimum liquid level for liquid recycling duty 
MINIMUM_LIQUID_TO_RECYCLE = 0

# Maximum number of liters the tank can hold
MAX_TANK_LITERS = 10  # in liters

# Timeout to stop liquid service
LIQUID_SERVICE_TIMEOUT = 600  # in seconds

# Time between UV filter auto ignition
UVFILTER_BETWEEN_AUTO_IGNITION = 600  # in seconds

# Duration of UV filter auto ignition
UVFILTER_AUTO_IGNITION_DURATION = 10  # in seconds

# Time it takes for the defrost cycle to complete
DEFROST_TIME = 120  # in seconds

# Time it takes for the defrost cycle to complete
PUMP_KOed_TIME = 1200  # in seconds

# Time between defrost cycles
DEFROST_CHECKOUT_TIME = 600  # in seconds

# Compressor time on in seconds
COMPRESSOR_TIME_ON = 600

# compressor time off in seconds
COMPRESSOR_TIME_OFF = 120

# Time between liquid recycling processes
LIQUID_RECYCLING_PERIOD = 3600  # in seconds

# Time to empty the liquid tank
TANK_EMPTY_TIME = 60  # in seconds

# Maximum liquid pressure for the system
MAX_LIQUID_PRESSURE = 6  # in bar

# Collector at minumum liquid
LOW_COLLECTOR = 1  # no unit

# Maximum collector temperature for high performance
HIGH_COLLECTOR = 0  # no unit

# Time in seconds before the pump is checked as defected
CHECK_TIMEOUT_PUMP = 60  # in seconds

# Minimum temperature that can be maintained in the system
MIN_TEMPERATURE = -15  # in degrees Celsius

# Minimum temperature for valve operation
MIN_VALVE_TEMPERATURE = -15  # in degrees Celsius

# Minimum valve position for operation
MIN_VALVE_POSITION = 3  # in a scale of 15

# Initial valve position
INITIAL_VAlVE_POSITION = 15  # in a scale of 15

# Time between saving system data
SAVE_PERIOD = 60  # in seconds

# Time before checking for system status
CHECK_TIMEOUT = 300  # in seconds

# Temperature at which the defrost cycle begins
DEFROST_TEMPERATURE = 1  # in degrees Celsius

# Lookup table for saturation temperature as a function of humidity and temperature
SATURATION_TEMPERATURE_HUMIDITY = {
    -10: 1.600395541,
    -9: 1.750432656,
    -8: 1.910472252,
    -7: 2.080514331,
    -6: 2.27056137,
    -5: 2.480613369,
    -4: 2.700667861,
    -3: 2.940727321,
    -2: 3.19078928,
    -1: 3.470858692,
    0: 3.770933087,
    1: 4.061005022,
    2: 4.361079468,
    3: 4.691161383,
    4: 5.031245819,
    5: 5.401337739,
    6: 5.791434673,
    7: 6.211539108,
    8: 6.661651056,
    9: 7.131768049,
    10: 7.63189258,
    11: 8.162024663,
    12: 8.732166796,
    13: 9.332316517,
    14: 9.967475087,
    15: 10.60263383,
    16: 11.40283378,
    17: 12.1030091,
    18: 12.90320954,
    19: 13.80343514,
    20: 14.70366108,
    21: 15.70391227,
    22: 16.70416388,
    23: 17.70441592,
    24: 18.90471836,
    25: 20.10502136,
    26: 21.40534998,
    27: 22.70567929,
    28: 24.10603438,
    29: 25.60641538,
    30: 27.20682239,
    31: 28.90725557,
    32: 30.60768993,
    33: 32.50817586,
    34: 34.50868843,
    35: 36.60922783,
    36: 38.80979426,
    37: 41.11038794,
    38: 43.6110344,
    39: 46.11168332,
    40: 48.91241101,
    41: 51.81316714,
    42: 54.81395206,
    43: 58.01479159,
    44: 61.5157118,
    45: 64.31645743,
    46: 68.81764321,
    47: 72.91873242,
    48: 77.11985359,
    49: 81.62105889,
    50: 86.32232343,
    51: 91.42369993,
    52: 96.72513773,
    53: 102.0265857,
    54: 108.0282275,
    55: 115.0301439,
    56: 121.0318125,
    57: 128.033759,
    58: 136.0359871,
    59: 144.0382351,
    60: 152.0405042,
    61: 161.0430633,
    62: 171.0459169,
    63: 181.0488004,
    64: 192.0519866,
    65: 204.0554811,
    66: 217.0592901,
    67: 230.0631457,
    68: 245.0676028,
    69: 260.0721187,
    70: 277.0772551
}
