import pulp
import pandas as pd
import numpy as np
from src.config import Config

class TwoPhaseSchedulingModel:
    def __init__(self):
        self.config = Config()
        self.load_data()
        self.phase1_model = None
        self.phase2_model = None
        self.variables_phase1 = {}
        self.variables_phase2 = {}
        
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
    
    def phase1_shift_design(self):
        """Phase 1: Design shifts without considering specific tasks"""
        print("\n🔄 PHASE 1: Shift Design")
        print("=" * 40)
        
        self.phase1_model = pulp.LpProblem("Phase1_Shift_Design", pulp.LpMinimize)
        
        # Create shift variables: work(r,t,d) - employee r works at time t on day d
        self.variables_phase1['work'] = {}
        for r in self.employees:
            for d in range(self.config.PLANNING_DAYS):
                for t in range(self.config.SLOTS_PER_DAY):
                    if self.availability.get((r, t, d), 0) == 1:
                        self.variables_phase1['work'][(r, t, d)] = pulp.LpVariable(
                            f"work_{r}_{t}_{d}", cat='Binary'
                        )
        
        # Shift start and end variables
        self.variables_phase1['shift_start'] = {}
        self.variables_phase1['shift_end'] = {}
        for r in self.employees:
            for d in range(self.config.PLANNING_DAYS):
                self.variables_phase1['shift_start'][(r, d)] = pulp.LpVariable(
                    f"start_{r}_{d}", lowBound=0, upBound=self.config.SLOTS_PER_DAY-1, cat='Integer'
                )
                self.variables_phase1['shift_end'][(r, d)] = pulp.LpVariable(
                    f"end_{r}_{d}", lowBound=0, upBound=self.config.SLOTS_PER_DAY-1, cat='Integer'
                )
        
        # Constraints for Phase 1
        constraint_count = 0
        
        # Link work variables with shift start/end
        for r in self.employees:
            for d in range(self.config.PLANNING_DAYS):
                for t in range(self.config.SLOTS_PER_DAY):
                    if (r, t, d) in self.variables_phase1['work']:
                        # If working at time t, then shift start <= t and shift end >= t
                        self.phase1_model += (
                            self.variables_phase1['shift_start'][(r, d)] <= t + 
                            self.config.SLOTS_PER_DAY * (1 - self.variables_phase1['work'][(r, t, d)]),
                            f"P1_start_{r}_{t}_{d}_{constraint_count}"
                        )
                        constraint_count += 1
                        
                        self.phase1_model += (
                            self.variables_phase1['shift_end'][(r, d)] >= t * 
                            self.variables_phase1['work'][(r, t, d)],
                            f"P1_end_{r}_{t}_{d}_{constraint_count}"
                        )
                        constraint_count += 1
        
        # Maximum daily hours
        for r in self.employees:
            max_slots = self.employees_df[
                self.employees_df['id'] == r
            ]['max_daily_hours'].values[0] * self.config.SLOTS_PER_HOUR
            
            for d in range(self.config.PLANNING_DAYS):
                daily_work = [
                    self.variables_phase1['work'][(r, t, d)]
                    for t in range(self.config.SLOTS_PER_DAY)
                    if (r, t, d) in self.variables_phase1['work']
                ]
                if daily_work:
                    self.phase1_model += (
                        pulp.lpSum(daily_work) <= max_slots,
                        f"P1_max_hours_{r}_{d}_{constraint_count}"
                    )
                    constraint_count += 1
        
        # Objective: Maximize coverage of total demand
        total_demand_penalty = 0
        
        # Create aggregated demand per time slot
        time_slot_demand = {}
        for _, demand in self.demand_df.iterrows():
            d, t1, t2 = demand['day'], demand['start_slot'], demand['end_slot']
            for t in range(t1, t2):
                key = (t, d)
                if key not in time_slot_demand:
                    time_slot_demand[key] = 0
                time_slot_demand[key] += demand['priority'] * 0.1  # Weight by priority
        
        # Add slack for each time slot
        self.variables_phase1['demand_slack'] = {}
        for (t, d), demand_val in time_slot_demand.items():
            self.variables_phase1['demand_slack'][(t, d)] = pulp.LpVariable(
                f"slack_{t}_{d}", lowBound=0, cat='Continuous'
            )
            
            # Total staff working at this time
            total_staff = [
                self.variables_phase1['work'][(r, t, d)]
                for r in self.employees
                if (r, t, d) in self.variables_phase1['work']
            ]
            
            if total_staff:
                self.phase1_model += (
                    pulp.lpSum(total_staff) + self.variables_phase1['demand_slack'][(t, d)] >= 
                    demand_val
                ), f"P1_demand_{t}_{d}_{constraint_count}"
                constraint_count += 1
            
            total_demand_penalty += self.variables_phase1['demand_slack'][(t, d)]
        
        self.phase1_model += total_demand_penalty
        
        # Solve Phase 1
        print("🚀 Solving Phase 1: Shift Design...")
        solver = pulp.PULP_CBC_CMD(timeLimit=150, gapRel=0.1)  # 2.5 minutes
        self.phase1_model.solve(solver)
        
        print(f"📊 Phase 1 status: {pulp.LpStatus[self.phase1_model.status]}")
        if self.phase1_model.status == pulp.LpStatusOptimal:
            print(f"📊 Phase 1 objective: {pulp.value(self.phase1_model.objective)}")
        
        return self.phase1_model.status
    
    def phase2_task_assignment(self):
        """Phase 2: Assign specific tasks to pre-designed shifts"""
        print("\n🔄 PHASE 2: Task Assignment")
        print("=" * 40)
        
        self.phase2_model = pulp.LpProblem("Phase2_Task_Assignment", pulp.LpMinimize)
        
        # Create task assignment variables only within designed shifts
        self.variables_phase2['x'] = {}
        fixed_shifts = self.get_designed_shifts()
        
        for r in self.employees:
            for d in range(self.config.PLANNING_DAYS):
                if (r, d) in fixed_shifts:
                    shift_start, shift_end = fixed_shifts[(r, d)]
                    for a in self.activities:
                        for t in range(shift_start, shift_end + 1):
                            if (self.compatibility.get((r, a), 0) == 1 and 
                                self.availability.get((r, t, d), 0) == 1):
                                self.variables_phase2['x'][(r, a, t, d)] = pulp.LpVariable(
                                    f"x2_{r}_{a}_{t}_{d}", cat='Binary'
                                )
        
        # Slack variables for demand
        self.variables_phase2['alpha'] = {}
        for _, demand in self.demand_df.iterrows():
            key = (demand['activity'], demand['day'], demand['start_slot'], demand['end_slot'])
            self.variables_phase2['alpha'][key] = pulp.LpVariable(
                f"alpha2_{demand['activity']}_{demand['day']}_{demand['start_slot']}_{demand['end_slot']}", 
                lowBound=0, cat='Continuous'
            )
        
        # Constraints for Phase 2
        constraint_count = 0
        
        # (D4) One activity at a time
        for r in self.employees:
            for d in range(self.config.PLANNING_DAYS):
                for t in range(self.config.SLOTS_PER_DAY):
                    activities_at_time = [
                        self.variables_phase2['x'].get((r, a, t, d), 0)
                        for a in self.activities 
                        if (r, a, t, d) in self.variables_phase2['x']
                    ]
                    if activities_at_time:
                        self.phase2_model += (
                            pulp.lpSum(activities_at_time) <= 1, 
                            f"P2_D4_{r}_{t}_{d}_{constraint_count}"
                        )
                        constraint_count += 1
        
        # (G2) Demand satisfaction
        for _, demand in self.demand_df.iterrows():
            a, d, t1, t2 = demand['activity'], demand['day'], demand['start_slot'], demand['end_slot']
            alpha_key = (a, d, t1, t2)
            
            total_assigned = []
            for r in self.employees:
                for t in range(t1, t2):
                    if (r, a, t, d) in self.variables_phase2['x']:
                        total_assigned.append(
                            self.variables_phase2['x'][(r, a, t, d)] * self.config.TIME_SLOT_MINUTES
                        )
            
            if total_assigned:
                self.phase2_model += (
                    pulp.lpSum(total_assigned) + self.variables_phase2['alpha'][alpha_key] >= 
                    demand['demand_minutes']
                ), f"P2_G2_{a}_{d}_{t1}_{t2}_{constraint_count}"
                constraint_count += 1
        
        # Objective: Minimize uncovered demand + suitability cost
        demand_penalty = 0
        for _, demand in self.demand_df.iterrows():
            a, d, t1, t2 = demand['activity'], demand['day'], demand['start_slot'], demand['end_slot']
            alpha_key = (a, d, t1, t2)
            priority = demand['priority']
            demand_penalty += self.variables_phase2['alpha'][alpha_key] * priority
        
        suitability_cost = 0
        for (r, a, t, d), var in self.variables_phase2['x'].items():
            activity_priority = self.activities_df[
                self.activities_df['id'] == a
            ]['priority'].values[0]
            
            employee_exp = self.employees_df[
                self.employees_df['id'] == r
            ]['experience_level'].values[0]
            
            cost = activity_priority / max(employee_exp, 1)
            suitability_cost += var * cost
        
        self.phase2_model += demand_penalty + (suitability_cost * 0.01)
        
        # Solve Phase 2
        print("🚀 Solving Phase 2: Task Assignment...")
        solver = pulp.PULP_CBC_CMD(timeLimit=150, gapRel=0.1)  # 2.5 minutes
        self.phase2_model.solve(solver)
        
        print(f"📊 Phase 2 status: {pulp.LpStatus[self.phase2_model.status]}")
        if self.phase2_model.status == pulp.LpStatusOptimal:
            print(f"📊 Phase 2 objective: {pulp.value(self.phase2_model.objective)}")
        
        return self.phase2_model.status
    
    def get_designed_shifts(self):
        """Extract shift start and end times from Phase 1 solution"""
        fixed_shifts = {}
        
        for r in self.employees:
            for d in range(self.config.PLANNING_DAYS):
                if (r, d) in self.variables_phase1['shift_start']:
                    start = pulp.value(self.variables_phase1['shift_start'][(r, d)])
                    end = pulp.value(self.variables_phase1['shift_end'][(r, d)])
                    
                    if start is not None and end is not None:
                        # Convert to integers and ensure valid range
                        start = max(0, min(int(round(start)), self.config.SLOTS_PER_DAY-1))
                        end = max(0, min(int(round(end)), self.config.SLOTS_PER_DAY-1))
                        
                        # Ensure start <= end
                        if start <= end:
                            fixed_shifts[(r, d)] = (start, end)
                        else:
                            # Default shift if invalid
                            fixed_shifts[(r, d)] = (0, 8 * self.config.SLOTS_PER_HOUR)  # 8-hour shift
        
        print(f"📋 Designed {len(fixed_shifts)} shifts in Phase 1")
        return fixed_shifts
    
    def solve(self):
        """Solve both phases"""
        print("🚀 Starting Two-Phase Optimization...")
        
        # Phase 1: Shift Design
        phase1_status = self.phase1_shift_design()
        if phase1_status != pulp.LpStatusOptimal:
            print("⚠️  Phase 1 did not reach optimal solution, continuing anyway...")
        
        # Phase 2: Task Assignment
        phase2_status = self.phase2_task_assignment()
        
        return phase2_status
    
    def save_solution(self):
        """Save the two-phase solution"""
        print("💾 Saving two-phase solution...")
        
        # Extract assignments from Phase 2
        assignments = []
        for (r, a, t, d), var in self.variables_phase2['x'].items():
            if pulp.value(var) > 0.5:
                assignments.append({
                    'employee': r,
                    'activity': a,
                    'time_slot': t,
                    'day': d,
                    'hour': t // 4,
                    'minute': (t % 4) * 15
                })
        
        assignments_df = pd.DataFrame(assignments)
        assignments_df.to_csv('results/schedules/two_phase_solution.csv', index=False)
        
        # Calculate coverage statistics
        total_demand = self.demand_df['demand_minutes'].sum()
        covered_demand = total_demand
        for (a, d, t1, t2), alpha_var in self.variables_phase2['alpha'].items():
            covered_demand -= pulp.value(alpha_var)
        
        coverage_rate = (covered_demand / total_demand) * 100 if total_demand > 0 else 0
        
        print(f"📈 Two-Phase Coverage Statistics:")
        print(f"   Total demand: {total_demand:.0f} minutes")
        print(f"   Covered demand: {covered_demand:.0f} minutes")
        print(f"   Coverage rate: {coverage_rate:.2f}%")
        print(f"   Total assignments: {len(assignments)}")
        
        return assignments_df

# Test the two-phase model
if __name__ == "__main__":
    print("🏥 Testing Two-Phase Optimization...")
    model = TwoPhaseSchedulingModel()
    status = model.solve()
    
    if status == pulp.LpStatusOptimal:
        model.save_solution()
        print("✅ Two-phase model solved successfully!")
    else:
        print("❌ Two-phase model did not reach optimal solution")