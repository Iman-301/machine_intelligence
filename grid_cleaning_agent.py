import random
import numpy as np
from typing import List, Tuple, Dict, Optional


class GridEnvironment:
    """10x10 grid environment with cleaning simulation"""
    
    def __init__(self, seed: Optional[int] = None):
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)
            
        self.size = 10
        self.grid = self._initialize_grid()
        self.agent_position = (0, 0)
        self.performance_score = 0
        self.time_steps = 0
        self.cells_cleaned = 0
        self.total_dirty_cells = sum(1 for row in self.grid for cell in row if cell == 'D')
    
    def _initialize_grid(self) -> List[List[str]]:
        """Create grid with random dirt and obstacles"""
        grid = [['C' for _ in range(self.size)] for _ in range(self.size)]
        
        # Place obstacles (15% of cells)
        obstacle_count = int(self.size * self.size * 0.15)
        placed = 0
        while placed < obstacle_count:
            x, y = random.randint(0, self.size-1), random.randint(0, self.size-1)
            if grid[x][y] == 'C' and (x, y) != (0, 0):  # Don't block starting position
                grid[x][y] = 'X'
                placed += 1
        
        # Place dirt (30% of cells, excluding obstacles and starting cell)
        dirt_count = int(self.size * self.size * 0.30)
        placed = 0
        while placed < dirt_count:
            x, y = random.randint(0, self.size-1), random.randint(0, self.size-1)
            if grid[x][y] == 'C' and (x, y) != (0, 0):
                grid[x][y] = 'D'
                placed += 1
        
        return grid
    
    def get_agent_perception(self) -> Dict:
        """Return current percept for the agent"""
        x, y = self.agent_position
        percept = {
            'current_cell': self.grid[x][y],
            'adjacent_cells': {
                'north': self._get_cell_state(x-1, y),
                'south': self._get_cell_state(x+1, y),
                'east': self._get_cell_state(x, y+1),
                'west': self._get_cell_state(x, y-1)
            }
        }
        return percept
    
    def _get_cell_state(self, x: int, y: int) -> str:
        """Helper method to get cell state with boundary checking"""
        if 0 <= x < self.size and 0 <= y < self.size:
            return self.grid[x][y]
        return 'Boundary'
    
    def execute_action(self, action: str) -> bool:
        """
        Execute agent action and update environment
        
        Returns: True if action was successful, False otherwise
        """
        x, y = self.agent_position
        self.time_steps += 1
        
        if action == 'clean':
            if self.grid[x][y] == 'D':
                self.grid[x][y] = 'C'
                self.performance_score += 10
                self.cells_cleaned += 1
                return True
            else:
                # Trying to clean already clean cell or obstacle
                return False
        
        # Movement actions
        new_x, new_y = x, y
        if action == 'north':
            new_x -= 1
        elif action == 'south':
            new_x += 1
        elif action == 'east':
            new_y += 1
        elif action == 'west':
            new_y -= 1
        else:
            return False  # Invalid action
        
        # Check boundaries
        if not (0 <= new_x < self.size and 0 <= new_y < self.size):
            self.performance_score -= 5  # Penalty for illegal move
            return False
        
        # Check obstacles
        if self.grid[new_x][new_y] == 'X':
            self.performance_score -= 5  # Penalty for trying to move into obstacle
            return False
        
        # Valid move
        self.agent_position = (new_x, new_y)
        self.performance_score -= 1  # Cost for movement
        return True


class ReflexCleaningAgent:
    """
    Simple reflex agent for grid cleaning
    Implement the following decision rules:
    
    1. If current cell is Dirty → Clean
    2. If current cell is Clean → Check adjacent cells
    3. If adjacent dirty cell exists → Move toward it
    4. If no adjacent dirty cells → Move randomly (avoid obstacles)
    5. Never move into obstacles or outside boundaries
    """
    
    def __init__(self):
        self.action_history = []
    
    def select_action(self, current_percept: Dict) -> str:
        """
        Determine next action based on current percept
        
        Parameters:
            current_percept: Dictionary containing 'current_cell' and 'adjacent_cells'
            
        Returns:
            String action: 'clean', 'north', 'south', 'east', 'west'
        """
        current_cell = current_percept['current_cell']
        adjacent_cells = current_percept['adjacent_cells']
        
        # Rule 1: If current cell is Dirty → Clean
        if current_cell == 'D':
            action = 'clean'
        
        # Rule 2: If current cell is Clean → Check adjacent cells
        elif current_cell == 'C':
            # Rule 3: If adjacent dirty cell exists → Move toward it
            dirty_directions = []
            for direction, cell_state in adjacent_cells.items():
                if cell_state == 'D':
                    dirty_directions.append(direction)
            
            if dirty_directions:
                # Move toward first found dirty cell
                action = dirty_directions[0]
            else:
                # Rule 4: If no adjacent dirty cells → Move randomly (avoid obstacles)
                valid_directions = []
                for direction, cell_state in adjacent_cells.items():
                    if cell_state not in ['X', 'Boundary']:
                        valid_directions.append(direction)
                
                if valid_directions:
                    action = random.choice(valid_directions)
                else:
                    # If completely surrounded, clean (even though already clean)
                    action = 'clean'
        
        else:
            # On obstacle (shouldn't happen if agent logic is correct)
            # Try to move to any valid adjacent cell
            valid_directions = []
            for direction, cell_state in adjacent_cells.items():
                if cell_state not in ['X', 'Boundary']:
                    valid_directions.append(direction)
            
            if valid_directions:
                action = random.choice(valid_directions)
            else:
                action = 'clean'  # Last resort
        
        # Record action
        self.action_history.append(action)
        return action


def run_cleaning_simulation(max_steps: int = 200, seed: Optional[int] = None) -> Dict:
    """
    Run the cleaning simulation
    
    Parameters:
        max_steps: Maximum number of steps to simulate
        seed: Random seed for reproducibility
        
    Returns:
        Dictionary containing performance metrics
    """
    environment = GridEnvironment(seed)
    agent = ReflexCleaningAgent()
    
    if seed is not None:
        random.seed(seed)
    
    for step in range(max_steps):
        # Get current percept
        percept = environment.get_agent_perception()
        
        # Agent selects action
        action = agent.select_action(percept)
        
        # Execute action
        environment.execute_action(action)
        
        # Check if all dirty cells are cleaned
        dirty_cells_remaining = sum(1 for row in environment.grid for cell in row if cell == 'D')
        if dirty_cells_remaining == 0:
            break
    
    return {
        'final_score': environment.performance_score,
        'cells_cleaned': environment.cells_cleaned,
        'total_dirty': environment.total_dirty_cells,
        'steps_taken': environment.time_steps,
        'cleaning_percentage': (environment.cells_cleaned / environment.total_dirty_cells * 100) if environment.total_dirty_cells > 0 else 100,
        'efficiency': environment.cells_cleaned / max(environment.time_steps, 1)
    }


def visualize_grid(environment: GridEnvironment, step_number: int):
    """
    Display the current grid state
    
    Parameters:
        environment: Current GridEnvironment instance
        step_number: Current simulation step
    """
    print(f"\nStep {step_number} | Score: {environment.performance_score}")
    print("=" * 32)
    
    for x in range(environment.size):
        row_str = "| "
        for y in range(environment.size):
            if (x, y) == environment.agent_position:
                row_str += "A "
            else:
                cell = environment.grid[x][y]
                row_str += f"{cell} "
        row_str += "|"
        print(row_str)
    
    print("=" * 32)
    print(f"Cells Cleaned: {environment.cells_cleaned}/{environment.total_dirty_cells}")
    if environment.total_dirty_cells > 0:
        print(f"Cleaning Progress: {environment.cells_cleaned/environment.total_dirty_cells*100:.1f}%")


def run_multiple_simulations(num_simulations: int = 5, max_steps: int = 200):
    """Run multiple simulations and analyze results"""
    print("=" * 50)
    print(f"RUNNING {num_simulations} SIMULATIONS")
    print("=" * 50)
    
    results = []
    for i in range(num_simulations):
        print(f"\nSimulation {i+1}:")
        result = run_cleaning_simulation(max_steps, seed=i)
        results.append(result)
        
        print(f"  Final Score: {result['final_score']}")
        print(f"  Cells Cleaned: {result['cells_cleaned']}/{result['total_dirty']}")
        print(f"  Steps Taken: {result['steps_taken']}")
        print(f"  Cleaning Percentage: {result['cleaning_percentage']:.1f}%")
        print(f"  Efficiency: {result['efficiency']:.2f} cells/step")
    
    # Calculate averages
    avg_score = sum(r['final_score'] for r in results) / num_simulations
    avg_cleaning = sum(r['cleaning_percentage'] for r in results) / num_simulations
    avg_efficiency = sum(r['efficiency'] for r in results) / num_simulations
    avg_steps = sum(r['steps_taken'] for r in results) / num_simulations
    
    print("\n" + "=" * 50)
    print("PERFORMANCE ANALYSIS")
    print("=" * 50)
    print(f"Average Final Score: {avg_score:.2f}")
    print(f"Average Cleaning Percentage: {avg_cleaning:.1f}%")
    print(f"Average Efficiency: {avg_efficiency:.2f} cells/step")
    print(f"Average Steps Used: {avg_steps:.1f}")
    
    return results, {
        'avg_score': avg_score,
        'avg_cleaning': avg_cleaning,
        'avg_efficiency': avg_efficiency,
        'avg_steps': avg_steps
    }


def demonstrate_single_simulation():
    """Run and display a single simulation with visualization"""
    print("\n" + "=" * 50)
    print("SINGLE SIMULATION DEMONSTRATION")
    print("=" * 50)
    
    environment = GridEnvironment(seed=42)
    agent = ReflexCleaningAgent()
    
    print("Initial Grid State:")
    visualize_grid(environment, 0)
    
    input("\nPress Enter to start simulation...")
    
    max_steps = 100
    for step in range(max_steps):
        percept = environment.get_agent_perception()
        action = agent.select_action(percept)
        environment.execute_action(action)
        
        # Display every 10 steps
        if (step + 1) % 10 == 0 or step == 0:
            visualize_grid(environment, step + 1)
        
        # Check completion
        dirty_cells_remaining = sum(1 for row in environment.grid for cell in row if cell == 'D')
        if dirty_cells_remaining == 0:
            print(f"\nAll cells cleaned at step {step + 1}!")
            break
    
    print("\n" + "=" * 50)
    print("FINAL RESULTS")
    print("=" * 50)
    visualize_grid(environment, environment.time_steps)
    
    return environment


if __name__ == "__main__":
    # Option 1: Run multiple simulations for analysis
    results, averages = run_multiple_simulations(num_simulations=5, max_steps=200)
    
    # Option 2: Run single simulation with visualization (uncomment to use)
    # environment = demonstrate_single_simulation()
    
    print("\n" + "=" * 50)
    print("AGENT LIMITATIONS AND IMPROVEMENTS")
    print("=" * 50)
    print("""
LIMITATIONS:
1. No memory - Agent doesn't remember visited locations
2. Greedy local search - Only checks immediate neighbors
3. No path planning - May get stuck in dead ends
4. Random movement when no dirt nearby - Inefficient exploration

SUGGESTED IMPROVEMENT:
Implement a 'Model-based Reflex Agent with Exploration Strategy':
- Add visited cell memory to avoid revisiting
- Implement A* path planning to reach distant dirty cells
- Use frontier-based exploration when no dirt is detected
- Maintain internal map of obstacle locations
- Prioritize cleaning clusters of dirty cells

Expected improvement: 40-60% increase in cleaning efficiency
    """)

