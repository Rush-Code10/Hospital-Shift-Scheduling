import pulp
import pandas as pd
import numpy as np
from src.config import Config

class HospitalSchedulingModel:
    def __init__(self):
        self.config = Config()
        self.load_data()
        self.model = None
        self.variables = {}
        
    def load_data(self):
        """Load all hospital datasets"""
        print("📂 Loading hospital data...")
        
        # Load employees
        self.employees_df = pd.read_csv('data/raw/hospital_employees.csv')
        self.employees = self.employees_df['id'].tolist()
        
        # Load activities
        self.activities_df = pd.read_csv('data/raw/hospital_activities.csv')
        self.activities = self.activities_df['id'].tolist()
        
        # Load compatibility matrix
        self.compatibility_df = pd.read_csv('data/raw/hospital_compatibility.csv')
        self.compatibility = {}
        for _, row in self.compatibility_df.iterrows():
            self.compatibility[(row['employee'], row['activity'])] = row['compatible']
        
        # Load availability matrix
        self.availability_df = pd.read_csv('data/raw/hospital_availability.csv')
        self.availability = {}
        for _, row in self.availability_df.iterrows():
            self.availability[(row['employee'], row['time_slot'], row['day'])] = row['available']
        
        # Load demand data
        self.demand_df = pd.read_csv('data/raw/hospital_demand.csv')
        
        print(f"✅ Loaded: {len(self.employees)} employees, {len(self.activities)} activities")
        print(f"✅ Demand entries: {len(self.demand_df)}")
    
    def create_variables(self):
        """Create all MILP variables as defined in the paper"""
        print("🔧 Creating MILP variables...")
        
        # Main assignment variable: x(r,a,t,d)
        self.variables['x'] = {}
        for r in self.employees:
            for a in self.activities:
                for d in range(self.config.PLANNING_DAYS):
                    for t in range(self.config.SLOTS_PER_DAY):
                        if self.compatibility.get((r, a), 0) == 1:
                            self.variables['x'][(r, a, t, d)] = pulp.LpVariable(
                                f"x_{r}_{a}_{t}_{d}", cat='Binary'
                            )
        
        # Slack variables for demand: α(a,d,t1,t2)
        self.variables['alpha'] = {}
        for _, demand in self.demand_df.iterrows():
            key = (demand['activity'], demand['day'], demand['start_slot'], demand['end_slot'])
            self.variables['alpha'][key] = pulp.LpVariable(
                f"alpha_{demand['activity']}_{demand['day']}_{demand['start_slot']}_{demand['end_slot']}", 
                lowBound=0, cat='Continuous'
            )
        
        # Work status variable: z(r,d)
        self.variables['z'] = {}
        for r in self.employees:
            for d in range(self.config.PLANNING_DAYS):
                self.variables['z'][(r, d)] = pulp.LpVariable(
                    f"z_{r}_{d}", cat='Binary'
                )
        
        print(f"✅ Created {len(self.variables['x'])} assignment variables")
        print(f"✅ Created {len(self.variables['alpha'])} slack variables")
    
    def create_constraints(self):
        """Create all constraints as defined in the paper"""
        print("🔧 Adding constraints to model...")
        
        # (D4) Each employee can perform at most one activity at a time
        constraint_count = 0
        for r in self.employees:
            for d in range(self.config.PLANNING_DAYS):
                for t in range(self.config.SLOTS_PER_DAY):
                    activities_at_time = [
                        self.variables['x'].get((r, a, t, d), 0)
                        for a in self.activities 
                        if (r, a, t, d) in self.variables['x']
                    ]
                    if activities_at_time:
                        self.model += pulp.lpSum(activities_at_time) <= 1, f"D4_{r}_{t}_{d}_{constraint_count}"
                        constraint_count += 1
        
        # (L1) Maximum daily hours
        for r in self.employees:
            max_slots = self.employees_df[
                self.employees_df['id'] == r
            ]['max_daily_hours'].values[0] * self.config.SLOTS_PER_HOUR
            
            for d in range(self.config.PLANNING_DAYS):
                daily_work = [
                    self.variables['x'][(r, a, t, d)]
                    for a in self.activities 
                    for t in range(self.config.SLOTS_PER_DAY)
                    if (r, a, t, d) in self.variables['x']
                ]
                if daily_work:
                    self.model += pulp.lpSum(daily_work) <= max_slots, f"L1_{r}_{d}_{constraint_count}"
                    constraint_count += 1
        
        # (G2) Demand satisfaction (soft constraint)
        for _, demand in self.demand_df.iterrows():
            a, d, t1, t2 = demand['activity'], demand['day'], demand['start_slot'], demand['end_slot']
            alpha_key = (a, d, t1, t2)
            
            # Sum of assigned minutes in this time window
            total_assigned = []
            for r in self.employees:
                for t in range(t1, t2):
                    if (r, a, t, d) in self.variables['x']:
                        total_assigned.append(self.variables['x'][(r, a, t, d)] * self.config.TIME_SLOT_MINUTES)
            
            if total_assigned:
                self.model += (
                    pulp.lpSum(total_assigned) + self.variables['alpha'][alpha_key] >= 
                    demand['demand_minutes']
                ), f"G2_{a}_{d}_{t1}_{t2}_{constraint_count}"
                constraint_count += 1
        
        # (G4) Compatibility between employee and activity
        for (r, a), compatible in self.compatibility.items():
            if compatible == 0:  # Not compatible
                for d in range(self.config.PLANNING_DAYS):
                    for t in range(self.config.SLOTS_PER_DAY):
                        if (r, a, t, d) in self.variables['x']:
                            self.model += self.variables['x'][(r, a, t, d)] == 0, f"G4_{r}_{a}_{t}_{d}_{constraint_count}"
                            constraint_count += 1
        
        # (G5) Compatibility between employee and time slot
        for (r, t, d), available in self.availability.items():
            if available == 0:  # Not available
                for a in self.activities:
                    if (r, a, t, d) in self.variables['x']:
                        self.model += self.variables['x'][(r, a, t, d)] == 0, f"G5_{r}_{a}_{t}_{d}_{constraint_count}"
                        constraint_count += 1
        
        print(f"✅ Added {constraint_count} constraints")
    
    def create_objective(self):
        """Create the objective function"""
        print("🎯 Setting up objective function...")
        
        # Part 1: Weighted uncovered demand
        demand_penalty = 0
        for _, demand in self.demand_df.iterrows():
            a, d, t1, t2 = demand['activity'], demand['day'], demand['start_slot'], demand['end_slot']
            alpha_key = (a, d, t1, t2)
            priority = demand['priority']
            
            demand_penalty += self.variables['alpha'][alpha_key] * priority
        
        # Part 2: Employee-task suitability cost
        suitability_cost = 0
        for (r, a, t, d), var in self.variables['x'].items():
            # Simple suitability: higher cost for less experienced staff on critical tasks
            activity_priority = self.activities_df[
                self.activities_df['id'] == a
            ]['priority'].values[0]
            
            employee_exp = self.employees_df[
                self.employees_df['id'] == r
            ]['experience_level'].values[0]
            
            # Cost increases with task priority and decreases with experience
            cost = activity_priority / max(employee_exp, 1)
            suitability_cost += var * cost
        
        # Minimize total cost
        self.model += demand_penalty + (suitability_cost * 0.01)  # Scale suitability cost
        
        print("✅ Objective function created")
    
    def solve(self):
        """Solve the MILP model"""
        print("🚀 Starting MILP optimization...")
        
        # Create model
        self.model = pulp.LpProblem("Hospital_Scheduling", pulp.LpMinimize)
        
        # Build model
        self.create_variables()
        self.create_constraints()
        self.create_objective()
        
        # Solve
        solver = pulp.PULP_CBC_CMD(timeLimit=300, gapRel=0.1)  # Reduced for testing
        self.model.solve(solver)
        
        # Print results
        print(f"📊 Solution status: {pulp.LpStatus[self.model.status]}")
        if self.model.status == pulp.LpStatusOptimal:
            print(f"📊 Objective value: {pulp.value(self.model.objective)}")
        
        return self.model.status
    
    def save_solution(self):
        """Save the optimized schedule"""
        print("💾 Saving solution...")
        
        # Extract assignments
        assignments = []
        for (r, a, t, d), var in self.variables['x'].items():
            if pulp.value(var) > 0.5:  # Binary variable is 1
                assignments.append({
                    'employee': r,
                    'activity': a,
                    'time_slot': t,
                    'day': d,
                    'hour': t // 4,
                    'minute': (t % 4) * 15
                })
        
        assignments_df = pd.DataFrame(assignments)
        assignments_df.to_csv('results/schedules/integrated_solution.csv', index=False)
        
        # Calculate coverage statistics
        total_demand = self.demand_df['demand_minutes'].sum()
        covered_demand = total_demand
        for (a, d, t1, t2), alpha_var in self.variables['alpha'].items():
            covered_demand -= pulp.value(alpha_var)
        
        coverage_rate = (covered_demand / total_demand) * 100 if total_demand > 0 else 0
        
        print(f"📈 Coverage Statistics:")
        print(f"   Total demand: {total_demand:.0f} minutes")
        print(f"   Covered demand: {covered_demand:.0f} minutes")
        print(f"   Coverage rate: {coverage_rate:.2f}%")
        print(f"   Total assignments: {len(assignments)}")
        
        return assignments_df

# Test the model
if __name__ == "__main__":
    print("🏥 Testing Integrated MILP Model...")
    model = HospitalSchedulingModel()
    status = model.solve()
    
    if status == pulp.LpStatusOptimal:
        model.save_solution()
        print("✅ Integrated model solved successfully!")
    else:
        print("❌ Model did not reach optimal solution")