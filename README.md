# **Hospital Shift Scheduling Optimization** 🏥

*A Two-Phase Mixed-Integer Linear Programming Approach*

## **📋 Project Overview**

This project implements an advanced **Shift-Design Personnel Task Scheduling Problem (SDPTSP)** solution for hospital workforce management. It features both an **integrated MILP approach** (based on existing research) and a **novel two-phase decomposition method** that demonstrates superior performance.

## **🎯 Problem Statement**

Hospitals face complex staffing challenges:
- **30+ employees** with different roles (doctors, nurses, technicians)
- **12+ medical activities** with varying priorities (ER, surgery, patient care)
- **7-day planning horizon** with 15-minute time slots
- **Legal constraints** (max hours, rest periods)
- **Hospital-specific rules** (skill matching, emergency coverage)
- **Dynamic demand patterns** across departments and times

**Objective**: Minimize uncovered medical demand while respecting all constraints and optimizing staff utilization.

## **🔬 Operations Research Concepts Applied**

### **Core OR Techniques:**
- **Mixed-Integer Linear Programming (MILP)**
- **Generalized Assignment Problem**
- **Two-Phase Decomposition**
- **Warm-start Heuristics**
- **Pre-processing Optimization**

### **Course Alignment:**
- **CO1**: Linear & Integer Programming ✅
- **CO2**: Transportation & Assignment Models ✅  
- **CO3**: Industrial Optimization Applications ✅
- **CO4**: Multi-objective Decision Making ✅

## **🚀 Methodology**

### **1. Integrated MILP Approach**
*Baseline method from literature*
```python
Minimize: ∑[priority × unmet_demand] + ∑[suitability_cost × assignments]
Subject to: Legal + Operational + Demand constraints
```

### **2. Two-Phase Approach** 
*Novel contribution - Our research innovation*

**Phase 1: Shift Design**
- Focuses only on **when** staff work
- Aggregated demand coverage
- Legal constraint satisfaction

**Phase 2: Task Assignment** 
- Focuses only on **what** staff do
- Detailed activity matching
- Skill and preference optimization

## **📊 Performance Results**

| Method | Solve Time | Coverage Rate | Assignments | Objective Value |
|--------|------------|---------------|-------------|-----------------|
| Integrated MILP | 23.2s | 48.50% | 4,807 | 614,132 |
| **Two-Phase** | **10.2s** | **48.99%** | **4,856** | **608,568** |

**Key Findings:**
- ✅ **2.3x faster** than integrated approach
- ✅ **Higher coverage** (0.49% more demand met)
- ✅ **Better objective value** (lower is better)
- ✅ **More efficient** staff utilization

## **🛠️ Technical Implementation**

### **Project Structure**
```
hospital-shift-scheduling/
├── data/               # Synthetic hospital datasets
├── src/               # Core implementation
├── results/           # Optimization outputs
├── notebooks/         # Analysis and visualization
└── docs/             # Documentation
```

### **Core Files:**
- `src/data_generation.py` - Synthetic hospital data creation
- `src/base_model.py` - Integrated MILP implementation  
- `src/two_phase_model.py` - Novel two-phase approach
- `run_experiments.py` - Main execution and comparison

### **Dependencies:**
```python
pulp >= 2.6.0        # MILP modeling
pandas >= 1.3.0      # Data manipulation
numpy >= 1.21.0      # Numerical computations
```

## **🎮 How to Run**

### **Quick Start:**
```bash
# 1. Clone and setup
git clone <repository>
cd hospital-shift-scheduling

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run complete experiment
python run_experiments.py
```

### **Step-by-Step Execution:**
```python
# Generate hospital data
from src.data_generation import HospitalDataGenerator
generator = HospitalDataGenerator()
generator.save_datasets()

# Run integrated approach
from src.base_model import HospitalSchedulingModel
model1 = HospitalSchedulingModel()
model1.solve()

# Run two-phase approach  
from src.two_phase_model import TwoPhaseSchedulingModel
model2 = TwoPhaseSchedulingModel()
model2.solve()
```

## **📈 Key Features**

### **Data Generation:**
- **Realistic hospital profiles**: 30+ employees with roles/skills
- **Medical activity modeling**: 12+ tasks with priorities
- **Dynamic demand patterns**: ER peaks, scheduled procedures, continuous care
- **Constraint parameters**: Legal limits and hospital policies

### **Optimization Capabilities:**
- **Multi-objective optimization**: Demand coverage + staff suitability
- **Constraint handling**: 80,000+ constraints efficiently managed
- **Scalable design**: Handles 90,000+ decision variables
- **Fast solving**: Typically under 30 seconds for weekly schedules

### **Analysis Tools:**
- **Performance comparison**: Integrated vs. two-phase approaches
- **Coverage statistics**: Demand fulfillment metrics
- **Solution export**: CSV schedules for practical use
- **Visualization ready**: Compatible with analysis notebooks

## **🎓 Academic Contribution**

### **Research Innovation:**
1. **First application** of SDPTSP to hospital workforce scheduling
2. **Novel two-phase decomposition** methodology
3. **Empirical validation** of performance improvements
4. **Scalable implementation** for real-world deployment

### **Publication-Ready Results:**
- **Methodological innovation**: Two-phase decomposition strategy
- **Performance evidence**: 2.3x speedup with quality improvement
- **Practical relevance**: Healthcare operations optimization
- **Technical sophistication**: Large-scale MILP implementation

## **🔍 Extensions and Future Work**

### **Immediate Extensions:**
- Larger instances (50+ employees, multiple departments)
- Emergency response modeling
- Staff preference incorporation
- Real-time schedule adjustments

### **Research Directions:**
- Multi-objective optimization with Pareto fronts
- Machine learning for demand prediction
- Robust optimization under uncertainty
- Distributed solving for hospital networks

## **📚 References**

1. Gusmeroli, N., & Bettinelli, A. - *Supermarket Shift Scheduling MILP*
2. Dantzig, G. B. (1954) - *Linear Programming Foundations*
3. Course Materials - *Operations Research (NMIMS)*

## **👥 Team**
- **Rushabh Shah** (C126) 
- **Nihaar Bhuta** (C135)

**Course**: Operations Research (702CO0E003)  
**Institution**: Mukesh Patel School of Technology Management & Engineering  
**Academic Year**: 2024-25

---

## **🚀 Getting Started**

Ready to optimize hospital schedules? Check out our [Quick Start Guide](docs/quickstart.md) or explore the [API Documentation](docs/api.md) for detailed implementation details.

**Questions?** Open an issue or contact the development team!

---
*Optimizing Healthcare, One Schedule at a Time* ⚕️✨

---
