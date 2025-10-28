# **Implementation Guide**

## **Code Architecture**

### **Data Layer**
```python
class HospitalDataGenerator:
    • generate_employees()      # Roles, skills, availability
    • generate_activities()     # Medical tasks with priorities  
    • generate_demand()         # Time-varying staffing needs
    • generate_compatibility()  # Employee-task skill matching
```

### **Model Layer**
```python
class HospitalSchedulingModel:          # Integrated approach
    • create_variables()       # MILP variable definition
    • create_constraints()     # Constraint formulation
    • create_objective()       # Objective function
    • solve()                  # Optimization execution

class TwoPhaseSchedulingModel:         # Novel approach  
    • phase1_shift_design()    # Temporal optimization
    • phase2_task_assignment() # Activity optimization
    • get_designed_shifts()    # Phase coordination
```

### **Execution Layer**
```python
def run_experiments():
    • Data generation
    • Model instantiation  
    • Performance comparison
    • Results analysis
```

## **Key Algorithms**

### **MILP Formulation**
```python
# Binary assignment variables
x = LpVariable.dicts("assignment", 
    [(r,a,t,d) for r in employees for a in activities 
     for d in days for t in time_slots], cat='Binary')

# Demand coverage constraints
for demand in demand_data:
    model += lpSum([x[(r,a,t,d)] for t in range(t1,t2)]) + alpha >= demand_value
```

### **Two-Phase Coordination**
```python
# Phase 1 output → Phase 2 input
fixed_shifts = {(r,d): (start, end) for each employee-day}
# Phase 2 only creates variables within these shifts
```

## **Performance Optimization**

### **Pre-processing**
- **Activity merging**: Combine similar tasks
- **Variable reduction**: Remove incompatible assignments
- **Constraint simplification**: Eliminate redundant rules

### **Solver Configuration**
```python
solver = PULP_CBC_CMD(
    timeLimit=300,      # 5-minute timeout
    gapRel=0.1,         # 10% optimality gap
    msg=1               # Solver output
)
```

### **Warm-start Strategy**
```python
# Greedy initial solution
1. Sort demands by priority
2. Assign most suitable available staff
3. Fix constraint violations iteratively
4. Provide to solver as starting point
```

---