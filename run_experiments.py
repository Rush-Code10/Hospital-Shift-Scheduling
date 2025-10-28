# run_experiments.py - Main experiment runner

from src.data_generation import HospitalDataGenerator
from src.base_model import HospitalSchedulingModel
from src.two_phase_model import TwoPhaseSchedulingModel
import time

def main():
    print("🏥 Hospital Shift Scheduling Experiments")
    print("=" * 50)
    
    # Step 1: Generate data (if not exists)
    print("1. Generating hospital data...")
    generator = HospitalDataGenerator()
    generator.save_datasets()
    
    results = {}
    
    # Step 2: Run integrated MILP model
    print("\n" + "="*50)
    print("2. Running INTEGRATED MILP model...")
    print("="*50)
    
    start_time = time.time()
    integrated_model = HospitalSchedulingModel()
    integrated_status = integrated_model.solve()
    integrated_time = time.time() - start_time
    
    if integrated_status == 1:  # Optimal
        integrated_assignments = integrated_model.save_solution()
        results['integrated'] = {
            'status': 'Optimal',
            'time': integrated_time,
            'assignments': len(integrated_assignments) if integrated_assignments is not None else 0
        }
    
    # Step 3: Run two-phase approach
    print("\n" + "="*50)
    print("3. Running TWO-PHASE approach...")
    print("="*50)
    
    start_time = time.time()
    two_phase_model = TwoPhaseSchedulingModel()
    two_phase_status = two_phase_model.solve()
    two_phase_time = time.time() - start_time
    
    if two_phase_status == 1:  # Optimal
        two_phase_assignments = two_phase_model.save_solution()
        results['two_phase'] = {
            'status': 'Optimal', 
            'time': two_phase_time,
            'assignments': len(two_phase_assignments) if two_phase_assignments is not None else 0
        }
    
    # Step 4: Compare results
    print("\n" + "="*50)
    print("4. COMPARISON RESULTS")
    print("="*50)
    
    print("\n📊 PERFORMANCE COMPARISON:")
    print("Method           | Status    | Time (s) | Assignments")
    print("-" * 50)
    
    if 'integrated' in results:
        print(f"Integrated MILP  | {results['integrated']['status']:9} | {results['integrated']['time']:8.1f} | {results['integrated']['assignments']:11}")
    
    if 'two_phase' in results:
        print(f"Two-Phase        | {results['two_phase']['status']:9} | {results['two_phase']['time']:8.1f} | {results['two_phase']['assignments']:11}")
    
    if 'integrated' in results and 'two_phase' in results:
        time_ratio = results['two_phase']['time'] / results['integrated']['time']
        print(f"\n⏱️  Two-Phase is {time_ratio:.2f}x {'faster' if time_ratio < 1 else 'slower'} than Integrated")
        
        assignment_ratio = results['two_phase']['assignments'] / results['integrated']['assignments']
        print(f"📋 Two-Phase has {assignment_ratio:.2f}x the assignments of Integrated")

if __name__ == "__main__":
    main()