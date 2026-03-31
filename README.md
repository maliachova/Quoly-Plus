# Thesis-2025

A Python-based research project for large-scale analysis, transformation, and tagging of Java code snippets, leveraging Avro serialization and advanced code metrics.

## Project Structure

- **avro/**: Core Python modules for analysis, Avro formatting, and schema management.
- **avro-format/**: Output Avro files for processed code snippets.
- **tags/**: Tagging data for code snippets.
- **csv-handling/**, **funsi-main/**: Supporting modules for CSV and functional processing.
- **sim_matrices/**, **comparison_plots/**: Results and visualizations.
- **requirements.txt**: Python dependencies.

## Key Features

- Extracts and filters code metrics (Halstead, cyclomatic complexity, maintainability, etc.) from Java code.
- Converts processed data to Avro format for efficient storage and downstream analysis.
- Cleans up intermediate files and manages tagging workflows.
- Modular design for extensibility and reproducibility.



## Main Modules and Scripts

- `funsi-main/quoly.py`: The top-level CLI module. Allows users to input a code snippet or function call, analyzes it, and interactively finds the most functionally or syntactically similar, or most maintainable, code snippets in the dataset. Uses `quoly_func` for similarity and maintainability analysis.
- `funsi-main/quoly_func.py`: Core logic for similarity search, clustering, and maintainability analysis over Avro-formatted code snippets.
- `funsi-main/script.sh`: The primary pipeline script. Automates the full workflow:
   1. Installs dependencies for AST extraction.
   2. Activates the Python environment.
   3. Iterates over Java repositories listed in a CSV file.
   4. Clones repositories, processes code blocks, and repairs CSVs.
   5. Runs duplicate checks, quality analysis, and functional assessment.
   6. Performs iterative clustering and updates Avro files.
   7. Cleans up intermediate files and outputs results.


## Usage

1. Install dependencies:
   ```sh
   pip install -r requirements.txt
   ```
2. Run the main pipeline:
   ```sh
   bash funsi-main/script.sh
   ```
   This will process all Java repositories, perform analysis, and generate Avro outputs automatically.

3. Use the interactive CLI for snippet analysis:
   ```sh
   python funsi-main/quoly.py
   ```
   This will prompt for a code snippet or function call and allow you to find similar or maintainable code snippets interactively.

## Requirements

- Python 3.7+
- avro
- tensorflow (for suppressing warnings, not core logic)

## Output

- Avro files in `avro-format/` containing processed and tagged Java code snippets with rich metrics.

## Acknowledgments

- Research and code metrics inspired by software engineering best practices.
- Built for academic and research use.
