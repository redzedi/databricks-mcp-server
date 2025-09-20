#!/usr/bin/env python3
"""
Example usage of the describe_table tool in the Databricks MCP server.

This example shows how to use the describe_table tool to get the structure
of a table in your Databricks SQL warehouse.
"""

import asyncio
import json
from src.server.databricks_mcp_server import DatabricksMCPServer

async def describe_table_example():
    """Example of using the describe_table tool."""
    
    # Initialize the MCP server
    server = DatabricksMCPServer()
    
    # Example parameters for describing a table
    table_name = "client_catalog.avc.vendor_sales_diagnostic_report_view"
    
    # Now warehouse_id is optional - the tool will auto-select a running warehouse
    params = {
        "table_name": table_name,
        # warehouse_id is now optional - will auto-select running warehouse
        # "warehouse_id": "cce8edf05aba806f",  # You can still specify if needed
        # Optional: you can also specify catalog and schema separately
        # "catalog": "client_catalog",
        # "schema": "avc"
    }
    
    print("Describe Table Example")
    print("=" * 50)
    print(f"Table: {table_name}")
    print("Warehouse: Auto-selected (will find running warehouse)")
    print()
    
    try:
        # Call the describe_table tool
        print("Executing describe_table tool...")
        result = await server.call_tool("describe_table", params)
        
        print("SUCCESS! Table description:")
        # Extract the text content from the result
        if result and len(result) > 0:
            result_text = result[0].text
            result_data = json.loads(result_text)
            print(json.dumps(result_data, indent=2))
        else:
            print("No result returned")
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        print()
        print("Common issues:")
        print("1. Ensure the table exists and you have access to it")
        print("2. Check that your Databricks CLI authentication is working")
        print("3. Make sure you have at least one SQL warehouse configured")

if __name__ == "__main__":
    print("Note: The tool will automatically select a running warehouse")
    print("You can also specify a warehouse_id if needed")
    print("List warehouses with: uv run scripts/list_warehouses.py")
    print()
    asyncio.run(describe_table_example())
