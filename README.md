# Databricks MCP Server

A Model Completion Protocol (MCP) server for Databricks that provides access to Databricks functionality via the MCP protocol. This allows LLM-powered tools to interact with Databricks clusters, jobs, notebooks, and more.

## Features

- **MCP Protocol Support**: Implements the MCP protocol to allow LLMs to interact with Databricks
- **Databricks API Integration**: Provides access to Databricks REST API functionality
- **Tool Registration**: Exposes Databricks functionality as MCP tools
- **Async Support**: Built with asyncio for efficient operation

## Available Tools

The Databricks MCP Server exposes the following tools:

- **list_clusters**: List all Databricks clusters
- **create_cluster**: Create a new Databricks cluster
- **terminate_cluster**: Terminate a Databricks cluster
- **get_cluster**: Get information about a specific Databricks cluster
- **start_cluster**: Start a terminated Databricks cluster
- **list_jobs**: List all Databricks jobs
- **run_job**: Run a Databricks job
- **list_notebooks**: List notebooks in a workspace directory
- **export_notebook**: Export a notebook from the workspace
- **list_files**: List files and directories in a DBFS path
- **execute_sql**: Execute a SQL statement
- **describe_table**: Describe the structure of a table (auto-selects warehouse)
- **execute**: Execute a SQL statement with auto-limit functionality (auto-selects warehouse)

## Quick Start: Describe Table Tool

The `describe_table` tool is one of the most useful features for exploring your Databricks data. It automatically finds a running SQL warehouse and describes any table structure.

### 🚀 Simple Usage

Instead of complex commands, use the convenient `describe_table.py` script:

```bash
# Describe any table (auto-selects warehouse)
uv run describe_table.py <table_name>

# Examples
uv run describe_table.py client_catalog.avc.vendor_sales_diagnostic_report_view
uv run describe_table.py my_catalog.my_schema.my_table
uv run describe_table.py my_table
```

### 📋 Command Options

```bash
# Basic usage (auto-selects warehouse)
uv run describe_table.py <table_name>

# With specific warehouse ID
uv run describe_table.py <table_name> <warehouse_id>

# Get JSON output for programmatic use
uv run describe_table.py <table_name> --json

# Show help
uv run describe_table.py
```

### 🏢 Warehouse Management

The tool automatically finds and uses running warehouses, but you can also:

```bash
# List available warehouses
uv run scripts/list_warehouses.py

# Use a specific warehouse
uv run describe_table.py my_table 3d8aad066bfe1fda
```

### 📊 Sample Output

When you run the describe table tool, you'll see beautifully formatted output:

```
🔍 Describing table: client_catalog.avc.vendor_sales_diagnostic_report_view
🏢 Auto-selecting warehouse...
============================================================
✅ SUCCESS! Table structure retrieved

🏢 Warehouse: esm_etl_wh (RUNNING)
🆔 Statement ID: 01f09303-d587-1459-a8eb-fdcfabce42e5

📊 Table Columns:
------------------------------------------------------------
Column Name                         Data Type            Comment
------------------------------------------------------------
ASIN                                string               
PRE_ORDERED_REVENUE                 decimal(38,4)        
ORDERED_REVENUE                     decimal(38,4)        
SHIPPED_REVENUE                     decimal(38,4)        
SHIPPED_COGS                        decimal(38,4)        
ORDERED_UNITS                       decimal(38,0)        
PRE_ORDERED_UNITS                   decimal(38,0)        
SHIPPED_UNITS                       decimal(38,0)        
SHIPPED_SUBCATEGORY_SALES_RANK      decimal(38,0)        
ORDERED_SUBCATEGORY_SALES_RANK      decimal(38,0)        
REPLENISHABLE_OUT_OF_STOCK          decimal(38,4)        
LOST_BUY_BOX                        decimal(38,4)        
CUSTOMER_RETURNS                    decimal(38,4)        
FREE_REPLACEMENTS                   decimal(38,4)        
GLANCE_VIEWS                        decimal(38,0)        
CONVERSION_RATE                     decimal(38,4)        
FEED_DATE                           date                 
CLIENT_ID                           decimal(38,0)        
CREATION_TIME                       timestamp            
CREATION_TIME                       timestamp            CURRENT_TIMESTAMP()
------------------------------------------------------------
📈 Total columns: 20
```

### 🔧 Advanced Usage

For programmatic access or integration with other tools:

```bash
# Get raw JSON output
uv run describe_table.py my_table --json

# Use in scripts
TABLE_INFO=$(uv run describe_table.py my_table --json)
echo $TABLE_INFO | jq '.result.data_array | length'
```

### 🚨 Troubleshooting

**Common issues and solutions:**

1. **"No warehouses available"**
   - Ensure you have at least one SQL warehouse configured in your Databricks workspace
   - Check that your warehouse is in RUNNING state

2. **"Table not found"**
   - Verify the table name is correct and fully qualified (catalog.schema.table)
   - Ensure you have access permissions to the table

3. **Authentication errors**
   - The tool uses Databricks CLI authentication automatically
   - Run `databricks auth login` if you haven't already
   - Or set `DATABRICKS_HOST` and `DATABRICKS_TOKEN` environment variables

## Quick Start: Execute SQL Tool

The `execute` tool allows you to run any SQL statement with automatic warehouse selection and smart limit handling.

### 🚀 Simple Usage

Use the convenient `execute_sql.py` script to run SQL statements:

```bash
# Execute any SQL statement (auto-selects warehouse, adds LIMIT 100 if needed)
uv run execute_sql.py "<sql_statement>"

# Examples
uv run execute_sql.py "select * from client_catalog.avc.vendor_sales_diagnostic_report_view where client_id=4755 limit 5"
uv run execute_sql.py "select count(*) from my_table"
uv run execute_sql.py "select * from my_table"
```

### 📋 Command Options

```bash
# Basic usage (auto-selects warehouse, auto-adds LIMIT 100)
uv run execute_sql.py "<sql_statement>"

# With specific warehouse ID
uv run execute_sql.py "<sql_statement>" <warehouse_id>

# Disable auto-limit (don't add LIMIT 100)
uv run execute_sql.py "<sql_statement>" --no-limit

# Get JSON output for programmatic use
uv run execute_sql.py "<sql_statement>" --json

# Show help
uv run execute_sql.py
```

### 🏢 Warehouse Management

The tool automatically finds and uses running warehouses, but you can also:

```bash
# List available warehouses
uv run scripts/list_warehouses.py

# Use a specific warehouse
uv run execute_sql.py "select * from my_table" 3d8aad066bfe1fda
```

### 📊 Sample Output

When you run the execute tool, you'll see beautifully formatted output:

```
🔍 Executing SQL: select * from client_catalog.avc.vendor_sales_diagnostic_report_view where client_id=4755 limit 5
🏢 Auto-selecting warehouse...
📊 Auto-limit: ON (will add LIMIT 100 if not specified)
============================================================
✅ SUCCESS! SQL statement executed

🏢 Warehouse: esm_etl_wh (RUNNING)
🆔 Statement ID: 01f09547-dec7-1940-bc78-30af36b90d30

📊 Query Results (5 rows):
------------------------------------------------------------
ASIN                 | PRE_ORDERED_REVENUE  | ORDERED_REVENUE      | SHIPPED_REVENUE      | SHIPPED_COGS         | ORDERED_UNITS        | PRE_ORDERED_UNITS    | SHIPPED_UNITS        | SHIPPED_SUBCATEGORY_SALES_RANK | ORDERED_SUBCATEGORY_SALES_RANK | REPLENISHABLE_OUT_OF_STOCK | LOST_BUY_BOX         | CUSTOMER_RETURNS     | FREE_REPLACEMENTS    | GLANCE_VIEWS         | CONVERSION_RATE      | FEED_DATE            | CLIENT_ID            | CREATION_TIME       
----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
B003XU3C7M           | None                 | 0.0000               | 93.5200              | 33.3100              | 0                    | None                 | 1                    | None                 | None                 | None                 | None                 | 0.0000               | None                 | None                 | None                 | 2023-01-01           | 4755                 | 2024-08-27T09:16:07.449Z
B003XU3C7M           | None                 | 258.0800             | 64.7000              | 35.3600              | 4                    | None                 | 1                    | None                 | None                 | None                 | None                 | 1.0000               | None                 | None                 | None                 | 2023-01-17           | 2024-08-27T09:16:44.629Z
------------------------------------------------------------
📈 Total rows returned: 5
```

### 🔧 Advanced Usage

For programmatic access or integration with other tools:

```bash
# Get raw JSON output
uv run execute_sql.py "select * from my_table" --json

# Disable auto-limit for aggregation queries
uv run execute_sql.py "select count(*) from my_table" --no-limit

# Use in scripts
QUERY_RESULT=$(uv run execute_sql.py "select count(*) from my_table" --json)
echo $QUERY_RESULT | jq '.result.data_array[0][0]'
```

### 🚨 Troubleshooting

**Common issues and solutions:**

1. **"No warehouses available"**
   - Ensure you have at least one SQL warehouse configured in your Databricks workspace
   - Check that your warehouse is in RUNNING state

2. **"Table not found"**
   - Verify the table name is correct and fully qualified (catalog.schema.table)
   - Ensure you have access permissions to the table

3. **"Auto-limit applied" message**
   - This is normal behavior - the tool adds LIMIT 100 to prevent large result sets
   - Use `--no-limit` flag to disable this feature
   - For aggregation queries (COUNT, SUM, etc.), consider using `--no-limit`

4. **Authentication errors**
   - The tool uses Databricks CLI authentication automatically
   - Run `databricks auth login` if you haven't already
   - Or set `DATABRICKS_HOST` and `DATABRICKS_TOKEN` environment variables

## Installation

### Prerequisites

- Python 3.10 or higher
- `uv` package manager (recommended for MCP servers)

### Setup

1. Install `uv` if you don't have it already:

   ```bash
   # MacOS/Linux
   curl -LsSf https://astral.sh/uv/install.sh | sh
   
   # Windows (in PowerShell)
   irm https://astral.sh/uv/install.ps1 | iex
   ```

   Restart your terminal after installation.

2. Clone the repository:
   ```bash
   git clone https://github.com/JustTryAI/databricks-mcp-server.git
   cd databricks-mcp-server
   ```

3. Set up the project with `uv`:
   ```bash
   # Create and activate virtual environment
   uv venv
   
   # On Windows
   .\.venv\Scripts\activate
   
   # On Linux/Mac
   source .venv/bin/activate
   
   # Install dependencies in development mode
   uv pip install -e .
   
   # Install development dependencies
   uv pip install -e ".[dev]"
   ```

4. Set up environment variables:
   ```bash
   # Windows
   set DATABRICKS_HOST=https://your-databricks-instance.azuredatabricks.net
   set DATABRICKS_TOKEN=your-personal-access-token
   
   # Linux/Mac
   export DATABRICKS_HOST=https://your-databricks-instance.azuredatabricks.net
   export DATABRICKS_TOKEN=your-personal-access-token
   ```

   You can also create an `.env` file based on the `.env.example` template.

## Running the MCP Server

To start the MCP server, run:

```bash
# Windows
.\start_mcp_server.ps1

# Linux/Mac
./start_mcp_server.sh
```

These wrapper scripts will execute the actual server scripts located in the `scripts` directory. The server will start and be ready to accept MCP protocol connections.

You can also directly run the server scripts from the scripts directory:

```bash
# Windows
.\scripts\start_mcp_server.ps1

# Linux/Mac
./scripts/start_mcp_server.sh
```

## Querying Databricks Resources

The repository includes utility scripts to quickly view Databricks resources:

```bash
# View all clusters
uv run scripts/show_clusters.py

# View all notebooks
uv run scripts/show_notebooks.py

# List available SQL warehouses
uv run scripts/list_warehouses.py

# Describe any table structure
uv run describe_table.py <table_name>

# Execute SQL statements
uv run execute_sql.py "<sql_statement>"
```

## Project Structure

```
databricks-mcp-server/
├── src/                             # Source code
│   ├── __init__.py                  # Makes src a package
│   ├── __main__.py                  # Main entry point for the package
│   ├── main.py                      # Entry point for the MCP server
│   ├── api/                         # Databricks API clients
│   ├── core/                        # Core functionality
│   ├── server/                      # Server implementation
│   │   ├── databricks_mcp_server.py # Main MCP server
│   │   └── app.py                   # FastAPI app for tests
│   └── cli/                         # Command-line interface
├── tests/                           # Test directory
├── scripts/                         # Helper scripts
│   ├── start_mcp_server.ps1         # Server startup script (Windows)
│   ├── run_tests.ps1                # Test runner script
│   ├── show_clusters.py             # Script to show clusters
│   ├── show_notebooks.py            # Script to show notebooks
│   └── list_warehouses.py           # Script to list SQL warehouses
├── describe_table.py                # Simple script to describe table structure
├── execute_sql.py                   # Simple script to execute SQL statements
├── examples/                        # Example usage
├── docs/                            # Documentation
└── pyproject.toml                   # Project configuration
```

See `project_structure.md` for a more detailed view of the project structure.

## Development

### Code Standards

- Python code follows PEP 8 style guide with a maximum line length of 100 characters
- Use 4 spaces for indentation (no tabs)
- Use double quotes for strings
- All classes, methods, and functions should have Google-style docstrings
- Type hints are required for all code except tests

### Linting

The project uses the following linting tools:

```bash
# Run all linters
uv run pylint src/ tests/
uv run flake8 src/ tests/
uv run mypy src/
```

## Testing

The project uses pytest for testing. To run the tests:

```bash
# Run all tests with our convenient script
.\scripts\run_tests.ps1

# Run with coverage report
.\scripts\run_tests.ps1 -Coverage

# Run specific tests with verbose output
.\scripts\run_tests.ps1 -Verbose -Coverage tests/test_clusters.py
```

You can also run the tests directly with pytest:

```bash
# Run all tests
uv run pytest tests/

# Run with coverage report
uv run pytest --cov=src tests/ --cov-report=term-missing
```

A minimum code coverage of 80% is the goal for the project.

## Documentation

- API documentation is generated using Sphinx and can be found in the `docs/api` directory
- All code includes Google-style docstrings
- See the `examples/` directory for usage examples

## Examples

Check the `examples/` directory for usage examples. To run examples:

```bash
# Run example scripts with uv
uv run examples/direct_usage.py
uv run examples/mcp_client_usage.py
uv run examples/describe_table_usage.py

# Or use the simple scripts directly
uv run describe_table.py your_table_name
uv run execute_sql.py "select * from your_table limit 10"
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Ensure your code follows the project's coding standards
2. Add tests for any new functionality
3. Update documentation as necessary
4. Verify all tests pass before submitting

## License

This project is licensed under the MIT License - see the LICENSE file for details. 