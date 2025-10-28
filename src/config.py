# config.py - Configuration parameters

# Hospital scheduling parameters
class Config:
    # Time settings
    TIME_SLOT_MINUTES = 15
    SLOTS_PER_HOUR = 4
    SLOTS_PER_DAY = 96
    PLANNING_DAYS = 7
    
    # Legal constraints (in time slots)
    MAX_DAILY_HOURS = 8 * 4  # 8 hours in 15-min slots
    MAX_CONSECUTIVE_DAYS = 6
    MIN_REST_BETWEEN_SHIFTS = 11 * 4  # 11 hours
    
    # Hospital-specific constraints
    MIN_NURSE_TO_PATIENT_RATIO = 0.2
    EMERGENCY_COVERAGE_MIN_STAFF = 2
    
    # Optimization parameters
    TIME_LIMIT = 3600  # 1 hour
    MIP_GAP = 0.05
    
    # File paths
    DATA_PATH = "data/raw/"
    RESULTS_PATH = "results/"