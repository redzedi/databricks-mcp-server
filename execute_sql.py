#!/usr/bin/env python3
"""
Simple script to execute SQL statements using the MCP server.

Usage:
    uv run execute_sql.py "<sql_statement>" [warehouse_id] [--no-limit]

Examples:
    uv run execute_sql.py "select * from client_catalog.avc.vendor_sales_diagnostic_report_view where client_id=4755 limit 5"
    uv run execute_sql.py "select count(*) from my_table"
    uv run execute_sql.py "select * from my_table" 3d8aad066bfe1fda
    uv run execute_sql.py "select * from my_table" --no-limit
"""

import asyncio
import json
import sys
from src.server.databricks_mcp_server import DatabricksMCPServer

async def execute_sql(statement: str, warehouse_id: str = None, auto_limit: bool = True):
    """Execute a SQL statement."""
    
    print(f"🔍 Executing SQL: {statement[:100]}{'...' if len(statement) > 100 else ''}")
    if warehouse_id:
        print(f"🏢 Using warehouse: {warehouse_id}")
    else:
        print("🏢 Auto-selecting warehouse...")
    if auto_limit:
        print("📊 Auto-limit: ON (will add LIMIT 100 if not specified)")
    else:
        print("📊 Auto-limit: OFF")
    print("=" * 60)
    
    try:
        # Initialize the MCP server
        server = DatabricksMCPServer()
        
        # Prepare parameters
        params = {
            "statement": statement,
            "auto_limit": auto_limit
        }
        if warehouse_id:
            params["warehouse_id"] = warehouse_id
        
        # Call the execute tool
        result = await server.call_tool("execute", params)
        
        if result and len(result) > 0:
            result_text = result[0].text
            result_data = json.loads(result_text)
            
            # Handle the case where the result is wrapped in a 'text' field
            if 'text' in result_data:
                result_data = json.loads(result_data['text'])
            
            # Check if there's an error
            if "error" in result_data:
                print("❌ Error occurred:")
                print(result_data["error"])
                return False
            
            # Display success message
            print("✅ SUCCESS! SQL statement executed")
            print()
            
            # Show warehouse info
            if "warehouse_info" in result_data:
                warehouse_info = result_data["warehouse_info"]
                print(f"🏢 Warehouse: {warehouse_info.get('name', 'Unknown')} ({warehouse_info.get('state', 'Unknown')})")
                print(f"🆔 Statement ID: {result_data.get('statement_id', 'N/A')}")
                print()
            
            # Show statement info
            if "statement_info" in result_data:
                stmt_info = result_data["statement_info"]
                if stmt_info.get("auto_limit_applied"):
                    print("📊 Auto-limit was applied to the statement")
                    print(f"📝 Original: {stmt_info.get('original_statement', '')}")
                    print(f"📝 Processed: {stmt_info.get('processed_statement', '')}")
                    print()
            
            # Display query results
            if "result" in result_data and "data_array" in result_data["result"]:
                data_array = result_data["result"]["data_array"]
                row_count = result_data["result"].get("row_count", 0)
                
                print(f"📊 Query Results ({row_count} rows):")
                print("-" * 60)
                
                if data_array:
                    # Get column names from manifest
                    columns = []
                    if "manifest" in result_data and "schema" in result_data["manifest"]:
                        columns = [col["name"] for col in result_data["manifest"]["schema"]["columns"]]
                    
                    if columns:
                        # Print header
                        header = " | ".join(f"{col:<20}" for col in columns)
                        print(header)
                        print("-" * len(header))
                        
                        # Print data rows
                        for row in data_array:
                            if row:  # Skip empty rows
                                row_str = " | ".join(f"{str(val):<20}" for val in row)
                                print(row_str)
                    else:
                        # Fallback: print raw data
                        for i, row in enumerate(data_array):
                            if row:
                                print(f"Row {i+1}: {row}")
                else:
                    print("No data returned")
                
                print("-" * 60)
                print(f"📈 Total rows returned: {len(data_array)}")
                
                # Show raw JSON if requested
                if len(sys.argv) > 3 and sys.argv[3] == "--json":
                    print("\n📄 Raw JSON Response:")
                    print(json.dumps(result_data, indent=2))
            
            return True
        else:
            print("❌ No result returned")
            return False
            
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False

def main():
    """Main function to handle command line arguments."""
    
    if len(sys.argv) < 2:
        print("Usage: uv run execute_sql.py \"<sql_statement>\" [warehouse_id] [--no-limit] [--json]")
        print()
        print("Examples:")
        print("  uv run execute_sql.py \"select * from client_catalog.avc.vendor_sales_diagnostic_report_view where client_id=4755 limit 5\"")
        print("  uv run execute_sql.py \"select count(*) from my_table\"")
        print("  uv run execute_sql.py \"select * from my_table\" 3d8aad066bfe1fda")
        print("  uv run execute_sql.py \"select * from my_table\" --no-limit")
        print("  uv run execute_sql.py \"select * from my_table\" --json")
        print()
        print("Available warehouses:")
        print("  uv run scripts/list_warehouses.py")
        sys.exit(1)
    
    statement = sys.argv[1]
    warehouse_id = None
    auto_limit = True
    
    # Parse additional arguments
    for arg in sys.argv[2:]:
        if arg == "--no-limit":
            auto_limit = False
        elif arg == "--json":
            # JSON flag is handled in the execute_sql function
            pass
        elif not arg.startswith("--"):
            warehouse_id = arg
    
    # Run the async function
    success = asyncio.run(execute_sql(statement, warehouse_id, auto_limit))
    
    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()
