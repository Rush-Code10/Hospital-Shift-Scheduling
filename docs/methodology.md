# **Methodology Deep Dive**

## **Mathematical Formulation**

### **Integrated MILP Model**

**Variables:**
- `x(r,a,t,d) ∈ {0,1}`: Assignment of employee r to activity a at time t on day d
- `α(a,d,t1,t2) ≥ 0`: Uncovered demand minutes
- `z(r,d) ∈ {0,1}`: Work status indicator
- `b(r,d), e(r,d)`: Shift start/end times

**Objective:**
```
Minimize: ∑[p(a) × α(a,d,t1,t2)] + ∑[c(r,a) × x(r,a,t,d)]
```

**Key Constraints:**
1. **One activity at a time**: ∑ x(r,a,t,d) ≤ 1
2. **Max daily hours**: ∑ x(r,a,t,d) ≤ max_hours  
3. **Demand coverage**: ∑ x(r,a,t,d) + α ≥ demand
4. **Skill compatibility**: x(r,a,t,d) ≤ compatible(r,a)
5. **Availability**: x(r,a,t,d) ≤ available(r,t,d)

## **Two-Phase Decomposition**

### **Phase 1: Shift Design**
**Focus**: Temporal allocation only
**Variables**: `work(r,t,d)`, `shift_start(r,d)`, `shift_end(r,d)`
**Objective**: Aggregate demand coverage
**Constraints**: Legal limits only

### **Phase 2: Task Assignment**  
**Focus**: Activity allocation within fixed shifts
**Variables**: `x(r,a,t,d)` (constrained by Phase 1 shifts)
**Objective**: Detailed demand coverage + suitability
**Constraints**: Operational rules + fixed temporal assignments

## **Computational Advantages**

### **Problem Size Reduction:**
```
Integrated: 90,518 variables, 83,675 constraints
Phase 1:    7,571 variables, 13,840 constraints  
Phase 2:    27,894 variables, 7,614 constraints
```

### **Solving Strategy:**
- **Warm-start heuristics** for initial feasible solutions
- **Activity merging** pre-processing
- **Commercial solver** (CBC) with tuned parameters
- **Time-limited optimization** for practical deployment

---
