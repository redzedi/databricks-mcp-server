#!/usr/bin/env python3
"""
Simple script to describe any Databricks table using the MCP server.

Usage:
    uv run describe_table.py <table_name> [warehouse_id]

Examples:
    uv run describe_table.py client_catalog.avc.vendor_sales_diagnostic_report_view
    uv run describe_table.py my_catalog.my_schema.my_table
    uv run describe_table.py my_table 1784de7bd20fca55
"""

import asyncio
import json
import sys
from src.server.databricks_mcp_server import DatabricksMCPServer

async def describe_table(table_name: str, warehouse_id: str = None):
    """Describe a table structure."""
    
    print(f"🔍 Describing table: {table_name}")
    if warehouse_id:
        print(f"🏢 Using warehouse: {warehouse_id}")
    else:
        print("🏢 Auto-selecting warehouse...")
    print("=" * 60)
    
    try:
        # Initialize the MCP server
        server = DatabricksMCPServer()
        
        # Prepare parameters
        params = {"table_name": table_name}
        if warehouse_id:
            params["warehouse_id"] = warehouse_id
        
        # Call the describe_table tool
        result = await server.call_tool("describe_table", params)
        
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
            print("✅ SUCCESS! Table structure retrieved")
            print()
            
            # Show warehouse info
            if "warehouse_info" in result_data:
                warehouse_info = result_data["warehouse_info"]
                print(f"🏢 Warehouse: {warehouse_info.get('name', 'Unknown')} ({warehouse_info.get('state', 'Unknown')})")
                print(f"🆔 Statement ID: {result_data.get('statement_id', 'N/A')}")
                print()
            
            # Display table columns
            if "result" in result_data and "data_array" in result_data["result"]:
                data_array = result_data["result"]["data_array"]
                
                print("📊 Table Columns:")
                print("-" * 60)
                print(f"{'Column Name':<35} {'Data Type':<20} {'Comment'}")
                print("-" * 60)
                
                columns = []
                for row in data_array:
                    if len(row) >= 3 and row[0] and not row[0].startswith('#'):
                        col_name = row[0]
                        data_type = row[1] 
                        comment = row[2] if row[2] else ''
                        columns.append((col_name, data_type, comment))
                        print(f"{col_name:<35} {data_type:<20} {comment}")
                
                print("-" * 60)
                print(f"📈 Total columns: {len(columns)}")
                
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
        print("Usage: uv run describe_table.py <table_name> [warehouse_id] [--json]")
        print()
        print("Examples:")
        print("  uv run describe_table.py client_catalog.avc.vendor_sales_diagnostic_report_view")
        print("  uv run describe_table.py my_catalog.my_schema.my_table")
        print("  uv run describe_table.py my_table 1784de7bd20fca55")
        print("  uv run describe_table.py my_table --json")
        print()
        print("Available warehouses:")
        print("  uv run scripts/list_warehouses.py")
        sys.exit(1)
    
    table_name = sys.argv[1]
    warehouse_id = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else None
    
    # Run the async function
    success = asyncio.run(describe_table(table_name, warehouse_id))
    
    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()
