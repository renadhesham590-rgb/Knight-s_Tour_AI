# Knight's Tour: Algorithm Comparison

## 1. Project Overview

This project implements and compares three algorithms for solving the **Knight's Tour problem** on an $N \times N$ chessboard.

The Knight's Tour is a mathematical problem in which a knight must visit every square on the chessboard exactly once, following the standard movement rules of a chess knight.

The project provides a graphical interface that allows users to select an algorithm, choose the board size and starting position, visualize the solving process, and compare algorithm performance.

## 2. Implemented Algorithms

The project implements three algorithms:

### 1. Backtracking
Uses recursive exploration to find a valid sequence of knight moves. If a move leads to a dead end, the algorithm goes back and tries another possible move.

### 2. Genetic Algorithm
Uses evolutionary principles such as population generation, fitness evaluation, selection, crossover, and mutation to search for a solution.

### 3. Memetic Algorithm
Combines genetic algorithm techniques with local search to improve candidate solutions.

## 3. Main Features

- Interactive graphical user interface built with Tkinter.
- Adjustable chessboard size.
- Customizable starting row and column.
- Three solving algorithms: Backtracking, Genetic Algorithm, and Memetic Algorithm.
- Animated visualization of the knight's movements.
- Visualization of the Backtracking search process, including backtracking steps.
- Controls for animation speed and skipping to the final result.
- Algorithm performance comparison.
- Displays results such as execution time, iterations, and solution status.

## 4. Technologies Used

- **Programming Language:** Python
- **GUI Framework:** Tkinter
- **Concepts:** Backtracking, Genetic Algorithms, Memetic Algorithms, and Algorithm Analysis.

## 5. Project Structure

| File | Description |
|---|---|
| `main.py` | Starts the application. |
| `board.py` | Implements the chessboard representation and board operations. |
| `utils.py` | Contains shared functions and knight movement validation. |
| `backtracking_algorithm.py` | Implements the Backtracking algorithm. |
| `genetic_algorithm.py` | Implements the Genetic Algorithm. |
| `genetic_algorithm_evolution.py` | Handles the genetic algorithm's evolutionary operations. |
| `memetic_algorithm.py` | Implements the Memetic Algorithm. |
| `interface.py` | Creates the main graphical interface. |
| `visualization.py` | Handles chessboard drawing and animation. |
| `comparison.py` | Handles algorithm result comparison and display. |

## 6. How to Run the Project

### Requirements
- Python 3
- Tkinter

### Steps

1. Clone the repository:

   ```bash
   git clone https://github.com/renadhesham590-rgb/Knight-s_Tour_AI.git

   ```

2. Open the project folder:

   ```bash
   cd Knight-s_Tour_AI
   ```

3. Run the application:

   ```bash
   py main.py
   ```

## 7. How to Use the Application

1. Launch the application.
2. Select the desired algorithm.
3. Choose the chessboard size.
4. Enter the starting row and column.
5. Start the solving process.
6. Observe the knight's movements through the visualization.
7. Review the algorithm's results and performance.

## 8. Performance Evaluation

The implemented algorithms can be compared using performance measurements, including:

- Execution time.
- Number of iterations or recursive calls.
- Whether a complete tour was found.
- Length of the resulting path.

These measurements help demonstrate the differences between the implemented approaches.

## 9. Documentation and Diagrams

The project's detailed report will include:

- System architecture diagram.
- Algorithm flowcharts.
- UML diagrams(Class, Use-Case, Sequence)
- Algorithm explanations and analysis.
- Experimental results and comparison.
- Literature review and references.

## 10. Team Members

| Name | Contribution |
|---|---|
| Renad Hesham | [board.py, utils.py, report] |
| Kerols Hesham | [backtracking_algorithm.py] |
| Kholoud Wael | [genetic_algorithm.py] |
| Layaly Mohamed | [genetic_algorithm_evolution.py] |
| Omar Sameh | [memetic_algorithm.py] |
| Sarah Elsaify | [Tkinter GUI: comparison.py, visualization.py, interface.py] |

## 11. Screenshots

Screenshots of test cases and a comparison table between them is available in the report (Knight's Tour Report)