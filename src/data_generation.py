import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

class HospitalDataGenerator:
    def __init__(self, num_employees=30, num_activities=12, days=7, time_slots=96):
        self.num_employees = num_employees
        self.num_activities = num_activities
        self.days = days
        self.time_slots = time_slots
        self.time_step = 15  # minutes
        
        # Hospital-specific setup
        self.setup_employees()
        self.setup_activities()
        self.setup_demand_patterns()
        
    def setup_employees(self):
        """Create hospital staff with roles and skills"""
        self.employees = []
        roles = ['Doctor', 'Nurse', 'Technician', 'Admin', 'Support']
        departments = ['ER', 'ICU', 'Surgery', 'Pediatrics', 'General']
        
        for i in range(self.num_employees):
            employee = {
                'id': f'E{i+1:03d}',
                'role': random.choice(roles),
                'department': random.choice(departments),
                'experience_level': random.randint(1, 5),  # 1-5 scale
                'max_daily_hours': random.choice([8, 10, 12]),
                'preferred_shifts': random.sample(['Morning', 'Evening', 'Night'], 2)
            }
            self.employees.append(employee)
    
    def setup_activities(self):
        """Define hospital activities with priorities"""
        self.activities = [
            {'id': 'ER_Triage', 'name': 'Emergency Triage', 'priority': 10, 'min_staff': 2},
            {'id': 'Critical_Care', 'name': 'Critical Patient Care', 'priority': 10, 'min_staff': 1},
            {'id': 'Surgery', 'name': 'Surgical Procedures', 'priority': 9, 'min_staff': 3},
            {'id': 'Medication', 'name': 'Medication Administration', 'priority': 8, 'min_staff': 2},
            {'id': 'Patient_Monitoring', 'name': 'Patient Monitoring', 'priority': 7, 'min_staff': 1},
            {'id': 'Diagnostic_Test', 'name': 'Diagnostic Testing', 'priority': 7, 'min_staff': 1},
            {'id': 'Consultation', 'name': 'Patient Consultation', 'priority': 6, 'min_staff': 1},
            {'id': 'Discharge', 'name': 'Patient Discharge', 'priority': 6, 'min_staff': 1},
            {'id': 'Admin', 'name': 'Administrative Work', 'priority': 4, 'min_staff': 1},
            {'id': 'Cleaning', 'name': 'Area Cleaning', 'priority': 3, 'min_staff': 1},
            {'id': 'Equipment', 'name': 'Equipment Maintenance', 'priority': 3, 'min_staff': 1},
            {'id': 'Training', 'name': 'Staff Training', 'priority': 2, 'min_staff': 1}
        ]
    
    def setup_demand_patterns(self):
        """Create realistic hospital demand patterns"""
        self.demand_patterns = {}
        
        # Emergency activities - high demand 24/7 with peaks
        self.demand_patterns['ER_Triage'] = self._create_emergency_demand()
        self.demand_patterns['Critical_Care'] = self._create_emergency_demand()  # Similar to ER
        
        # Scheduled activities - daytime peaks
        self.demand_patterns['Surgery'] = self._create_surgery_demand()
        self.demand_patterns['Consultation'] = self._create_consultation_demand()
        
        # Continuous care activities
        self.demand_patterns['Medication'] = self._create_continuous_demand()
        self.demand_patterns['Patient_Monitoring'] = self._create_continuous_demand()
        self.demand_patterns['Diagnostic_Test'] = self._create_consultation_demand()
        
        # Other activities
        self.demand_patterns['Discharge'] = self._create_discharge_demand()
        self.demand_patterns['Admin'] = self._create_admin_demand()
        self.demand_patterns['Cleaning'] = self._create_cleaning_demand()
        self.demand_patterns['Equipment'] = self._create_equipment_demand()
        self.demand_patterns['Training'] = self._create_training_demand()
    
    def _create_emergency_demand(self):
        """ER demand: peaks in evening, but always minimum staff"""
        demand = []
        for day in range(self.days):
            daily_demand = []
            for hour in range(24):
                # Base demand + evening peak
                base = 2  # minimum staff
                if 18 <= hour <= 22:  # evening peak
                    base += random.randint(2, 4)
                elif 8 <= hour <= 12:  # morning moderate
                    base += random.randint(1, 2)
                daily_demand.extend([base] * 4)  # 4 slots per hour
            demand.append(daily_demand)
        return demand
    
    def _create_surgery_demand(self):
        """Surgery demand: only during day, peaks in morning"""
        demand = []
        for day in range(self.days):
            daily_demand = []
            for hour in range(24):
                if 7 <= hour <= 17:  # surgery hours
                    if 8 <= hour <= 12:  # peak surgery hours
                        staff = random.randint(2, 4)
                    else:
                        staff = random.randint(1, 2)
                else:
                    staff = 0  # no surgeries
                daily_demand.extend([staff] * 4)
            demand.append(daily_demand)
        return demand

    def _create_consultation_demand(self):
        """Consultation demand: daytime hours"""
        demand = []
        for day in range(self.days):
            daily_demand = []
            for hour in range(24):
                if 8 <= hour <= 18:  # consultation hours
                    if 10 <= hour <= 14:  # peak hours
                        staff = random.randint(2, 3)
                    else:
                        staff = random.randint(1, 2)
                else:
                    staff = 0
                daily_demand.extend([staff] * 4)
            demand.append(daily_demand)
        return demand

    def _create_continuous_demand(self):
        """Continuous care: 24/7 with variations"""
        demand = []
        for day in range(self.days):
            daily_demand = []
            for hour in range(24):
                base = 1  # minimum staff
                if 6 <= hour <= 22:  # higher during active hours
                    base += random.randint(1, 2)
                daily_demand.extend([base] * 4)
            demand.append(daily_demand)
        return demand

    def _create_discharge_demand(self):
        """Discharge: morning and afternoon peaks"""
        demand = []
        for day in range(self.days):
            daily_demand = []
            for hour in range(24):
                if 9 <= hour <= 16:  # discharge hours
                    staff = random.randint(1, 2)
                else:
                    staff = 0
                daily_demand.extend([staff] * 4)
            demand.append(daily_demand)
        return demand

    def _create_admin_demand(self):
        """Admin: regular office hours"""
        demand = []
        for day in range(self.days):
            daily_demand = []
            for hour in range(24):
                if 8 <= hour <= 17:  # office hours
                    staff = random.randint(1, 2)
                else:
                    staff = 0
                daily_demand.extend([staff] * 4)
            demand.append(daily_demand)
        return demand

    def _create_cleaning_demand(self):
        """Cleaning: early morning and evening"""
        demand = []
        for day in range(self.days):
            daily_demand = []
            for hour in range(24):
                if 5 <= hour <= 8 or 18 <= hour <= 21:  # cleaning times
                    staff = random.randint(1, 2)
                else:
                    staff = 0
                daily_demand.extend([staff] * 4)
            demand.append(daily_demand)
        return demand

    def _create_equipment_demand(self):
        """Equipment: sporadic throughout day"""
        demand = []
        for day in range(self.days):
            daily_demand = []
            for hour in range(24):
                if random.random() > 0.7:  # 30% chance of needing staff
                    staff = 1
                else:
                    staff = 0
                daily_demand.extend([staff] * 4)
            demand.append(daily_demand)
        return demand

    def _create_training_demand(self):
        """Training: specific time blocks"""
        demand = []
        for day in range(self.days):
            daily_demand = []
            for hour in range(24):
                # Training usually 1-2 times per week during work hours
                if day in [2, 4] and 14 <= hour <= 16:  # Wed & Fri 2-4 PM
                    staff = random.randint(2, 4)
                else:
                    staff = 0
                daily_demand.extend([staff] * 4)
            demand.append(daily_demand)
        return demand

    def generate_compatibility_matrix(self):
        """Create employee-activity compatibility based on roles"""
        compatibility = {}
        role_skills = {
            'Doctor': ['ER_Triage', 'Critical_Care', 'Surgery', 'Consultation', 'Diagnostic_Test', 'Discharge'],
            'Nurse': ['ER_Triage', 'Critical_Care', 'Medication', 'Patient_Monitoring', 'Discharge'],
            'Technician': ['Diagnostic_Test', 'Equipment', 'Patient_Monitoring'],
            'Admin': ['Admin', 'Discharge', 'Training'],
            'Support': ['Cleaning', 'Equipment', 'Admin']
        }
        
        for emp in self.employees:
            compatible_activities = role_skills.get(emp['role'], [])
            for activity in self.activities:
                comp_value = 1 if activity['id'] in compatible_activities else 0
                compatibility[(emp['id'], activity['id'])] = comp_value
                
        return compatibility

    def generate_availability_matrix(self):
        """Create employee availability considering roles and preferences"""
        availability = {}
        
        for emp in self.employees:
            for day in range(self.days):
                for slot in range(self.time_slots):
                    hour = slot // 4  # Convert slot to hour
                    
                    # Base availability based on role
                    if emp['role'] in ['Doctor', 'Nurse']:
                        # Medical staff available 24/7 but with preferences
                        available = True
                    else:
                        # Support staff typically day shifts
                        available = 6 <= hour <= 22
                    
                    # Adjust based on individual preferences
                    if 'Morning' in emp['preferred_shifts'] and not (6 <= hour <= 14):
                        available = random.random() > 0.7  # 30% available outside preference
                    elif 'Evening' in emp['preferred_shifts'] and not (14 <= hour <= 22):
                        available = random.random() > 0.7
                    elif 'Night' in emp['preferred_shifts'] and not (22 <= hour <= 6):
                        available = random.random() > 0.7
                    
                    availability[(emp['id'], slot, day)] = 1 if available else 0
                    
        return availability

    def generate_demand_data(self):
        """Generate complete demand dataset"""
        demand_data = []
        
        for activity in self.activities:
            activity_id = activity['id']
            pattern = self.demand_patterns.get(activity_id, self._create_default_demand())
            
            for day in range(self.days):
                for start_slot in range(0, self.time_slots, 4):  # 1-hour windows
                    end_slot = min(start_slot + 4, self.time_slots)
                    total_demand = sum(pattern[day][start_slot:end_slot])
                    
                    if total_demand > 0:
                        demand_data.append({
                            'activity': activity_id,
                            'day': day,
                            'start_slot': start_slot,
                            'end_slot': end_slot,
                            'demand_minutes': total_demand * 15,  # Convert to minutes
                            'priority': activity['priority']
                        })
        
        return demand_data

    def _create_default_demand(self):
        """Default demand pattern for activities without specific patterns"""
        demand = []
        for day in range(self.days):
            daily_demand = [random.randint(0, 2) for _ in range(self.time_slots)]
            demand.append(daily_demand)
        return demand

    def save_datasets(self):
        """Save all generated datasets to files"""
        # Save employees
        emp_df = pd.DataFrame(self.employees)
        emp_df.to_csv('data/raw/hospital_employees.csv', index=False)
        
        # Save activities
        act_df = pd.DataFrame(self.activities)
        act_df.to_csv('data/raw/hospital_activities.csv', index=False)
        
        # Save compatibility matrix
        compatibility = self.generate_compatibility_matrix()
        comp_data = [{'employee': k[0], 'activity': k[1], 'compatible': v} 
                    for k, v in compatibility.items()]
        comp_df = pd.DataFrame(comp_data)
        comp_df.to_csv('data/raw/hospital_compatibility.csv', index=False)
        
        # Save demand data
        demand_data = self.generate_demand_data()
        demand_df = pd.DataFrame(demand_data)
        demand_df.to_csv('data/raw/hospital_demand.csv', index=False)
        
        # Save availability matrix
        availability = self.generate_availability_matrix()
        avail_data = [{'employee': k[0], 'time_slot': k[1], 'day': k[2], 'available': v}
                     for k, v in availability.items()]
        avail_df = pd.DataFrame(avail_data)
        avail_df.to_csv('data/raw/hospital_availability.csv', index=False)
        
        print("✅ Hospital datasets generated successfully!")
        print(f"📊 Employees: {len(self.employees)}")
        print(f"📊 Activities: {len(self.activities)}")
        print(f"📊 Demand entries: {len(demand_data)}")
        print(f"📊 Availability entries: {len(avail_data)}")

# Generate the data
if __name__ == "__main__":
    print("🏥 Generating Hospital Scheduling Data...")
    generator = HospitalDataGenerator(num_employees=30, num_activities=12, days=7, time_slots=96)
    generator.save_datasets()