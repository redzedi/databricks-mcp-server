#!/usr/bin/env python3
"""
Script to list available SQL warehouses in your Databricks workspace.
This helps you find the warehouse_id needed for SQL operations.
"""

import asyncio
import json
from src.core.utils import make_api_request

def list_warehouses():
    """List all available SQL warehouses."""
    
    print("Available SQL Warehouses:")
    print("=" * 50)
    
    try:
        # Get list of warehouses
        response = make_api_request("GET", "/api/2.0/sql/warehouses")
        warehouses = response.get("warehouses", [])
        
        if not warehouses:
            print("No warehouses found in your workspace.")
            return
        
        for i, warehouse in enumerate(warehouses, 1):
            print(f"{i}. {warehouse.get('name', 'Unnamed')}")
            print(f"   ID: {warehouse.get('id', 'N/A')}")
            print(f"   State: {warehouse.get('state', 'N/A')}")
            print(f"   Cluster Size: {warehouse.get('cluster_size', 'N/A')}")
            print(f"   Auto Stop: {warehouse.get('auto_stop_mins', 'N/A')} minutes")
            print()
        
        print("Use any of the warehouse IDs above in your describe_table calls.")
        
    except Exception as e:
        print(f"Error listing warehouses: {str(e)}")
        print("Make sure your Databricks CLI authentication is working.")

if __name__ == "__main__":
    list_warehouses()
