"""
API for executing SQL statements on Databricks.
"""

import logging
from typing import Any, Dict, List, Optional

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.sql import StatementState

from src.core.utils import DatabricksAPIError, make_api_request

# Configure logging
logger = logging.getLogger(__name__)


async def execute_statement(
    statement: str,
    warehouse_id: str,
    catalog: Optional[str] = None,
    schema: Optional[str] = None,
    parameters: Optional[Dict[str, Any]] = None,
    row_limit: int = 10000,
    byte_limit: int = 100000000,  # 100MB
) -> Dict[str, Any]:
    """
    Execute a SQL statement.
    
    Args:
        statement: The SQL statement to execute
        warehouse_id: ID of the SQL warehouse to use
        catalog: Optional catalog to use
        schema: Optional schema to use
        parameters: Optional statement parameters
        row_limit: Maximum number of rows to return
        byte_limit: Maximum number of bytes to return
        
    Returns:
        Response containing query results
        
    Raises:
        DatabricksAPIError: If the API request fails
    """
    logger.info(f"Executing SQL statement: {statement[:100]}...")
    
    request_data = {
        "statement": statement,
        "warehouse_id": warehouse_id,
        "wait_timeout": "0s",  # Wait indefinitely
        "row_limit": row_limit,
        "byte_limit": byte_limit,
    }
    
    if catalog:
        request_data["catalog"] = catalog
        
    if schema:
        request_data["schema"] = schema
        
    if parameters:
        request_data["parameters"] = parameters
        
    return make_api_request("POST", "/api/2.0/sql/statements/execute", data=request_data)


async def execute_and_wait(
    statement: str,
    warehouse_id: str,
    catalog: Optional[str] = None,
    schema: Optional[str] = None,
    parameters: Optional[Dict[str, Any]] = None,
    timeout_seconds: int = 300,  # 5 minutes
    poll_interval_seconds: int = 1,
) -> Dict[str, Any]:
    """
    Execute a SQL statement and wait for completion.
    
    Args:
        statement: The SQL statement to execute
        warehouse_id: ID of the SQL warehouse to use
        catalog: Optional catalog to use
        schema: Optional schema to use
        parameters: Optional statement parameters
        timeout_seconds: Maximum time to wait for completion
        poll_interval_seconds: How often to poll for status
        
    Returns:
        Response containing query results
        
    Raises:
        DatabricksAPIError: If the API request fails
        TimeoutError: If query execution times out
    """
    import asyncio
    import time
    
    logger.info(f"Executing SQL statement with waiting: {statement[:100]}...")
    
    # Start execution
    response = await execute_statement(
        statement=statement,
        warehouse_id=warehouse_id,
        catalog=catalog,
        schema=schema,
        parameters=parameters,
    )
    
    statement_id = response.get("statement_id")
    if not statement_id:
        raise ValueError("No statement_id returned from execution")
    
    # Poll for completion
    start_time = time.time()
    status = response.get("status", {}).get("state", "")
    
    while status in ["PENDING", "RUNNING"]:
        # Check timeout
        if time.time() - start_time > timeout_seconds:
            raise TimeoutError(f"Query execution timed out after {timeout_seconds} seconds")
        
        # Wait before polling again
        await asyncio.sleep(poll_interval_seconds)
        
        # Check status
        status_response = await get_statement_status(statement_id)
        status = status_response.get("status", {}).get("state", "")
        
        if status == "SUCCEEDED":
            return status_response
        elif status in ["FAILED", "CANCELED", "CLOSED"]:
            error_message = status_response.get("status", {}).get("error", {}).get("message", "Unknown error")
            raise DatabricksAPIError(f"Query execution failed: {error_message}", response=status_response)
    
    return response


async def get_statement_status(statement_id: str) -> Dict[str, Any]:
    """
    Get the status of a SQL statement.
    
    Args:
        statement_id: ID of the statement to check
        
    Returns:
        Response containing statement status
        
    Raises:
        DatabricksAPIError: If the API request fails
    """
    logger.info(f"Getting status of SQL statement: {statement_id}")
    return make_api_request("GET", f"/api/2.0/sql/statements/{statement_id}", params={})


async def cancel_statement(statement_id: str) -> Dict[str, Any]:
    """
    Cancel a running SQL statement.
    
    Args:
        statement_id: ID of the statement to cancel
        
    Returns:
        Empty response on success
        
    Raises:
        DatabricksAPIError: If the API request fails
    """
    logger.info(f"Cancelling SQL statement: {statement_id}")
    return make_api_request("POST", f"/api/2.0/sql/statements/{statement_id}/cancel", data={})


async def get_warehouses() -> List[Dict[str, Any]]:
    """
    Get list of available SQL warehouses.
    
    Returns:
        List of warehouse information dictionaries
        
    Raises:
        DatabricksAPIError: If the API request fails
    """
    logger.info("Getting list of SQL warehouses")
    try:
        w = WorkspaceClient()
        warehouses = w.warehouses.list()
        return [
            {
                "id": warehouse.id,
                "name": warehouse.name,
                "state": warehouse.state.value if warehouse.state else "UNKNOWN",
                "cluster_size": warehouse.cluster_size,
                "auto_stop_mins": warehouse.auto_stop_mins
            }
            for warehouse in warehouses
        ]
    except Exception as e:
        logger.error(f"Error getting warehouses: {str(e)}")
        raise DatabricksAPIError(f"Failed to get warehouses: {str(e)}")


async def get_running_warehouse() -> Optional[Dict[str, Any]]:
    """
    Get the first available running warehouse.
    
    Returns:
        Warehouse information dictionary if found, None otherwise
        
    Raises:
        DatabricksAPIError: If the API request fails
    """
    warehouses = await get_warehouses()
    
    # Look for a running warehouse
    for warehouse in warehouses:
        if warehouse.get("state") == "RUNNING":
            logger.info(f"Found running warehouse: {warehouse.get('name')} (ID: {warehouse.get('id')})")
            return warehouse
    
    # If no running warehouse, return the first one (user can start it)
    if warehouses:
        warehouse = warehouses[0]
        logger.info(f"No running warehouse found, using: {warehouse.get('name')} (ID: {warehouse.get('id')}, State: {warehouse.get('state')})")
        return warehouse
    
    return None


async def describe_table(
    table_name: str,
    warehouse_id: Optional[str] = None,
    catalog: Optional[str] = None,
    schema: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Describe a table structure using DESCRIBE statement.
    
    Args:
        table_name: Fully qualified table name (e.g., "catalog.schema.table")
        warehouse_id: Optional ID of the SQL warehouse to use. If not provided, will auto-select a running warehouse.
        catalog: Optional catalog to use (overrides table_name catalog if provided)
        schema: Optional schema to use (overrides table_name schema if provided)
        
    Returns:
        Response containing table description and warehouse information
        
    Raises:
        DatabricksAPIError: If the API request fails
    """
    logger.info(f"Describing table: {table_name}")
    
    # If no warehouse_id provided, find a suitable one
    if not warehouse_id:
        warehouse = await get_running_warehouse()
        if not warehouse:
            raise DatabricksAPIError("No warehouses available. Please ensure you have at least one SQL warehouse configured.")
        warehouse_id = warehouse.get("id")
        warehouse_name = warehouse.get("name", "Unknown")
        warehouse_state = warehouse.get("state", "Unknown")
        logger.info(f"Auto-selected warehouse: {warehouse_name} (ID: {warehouse_id}, State: {warehouse_state})")
    else:
        # Get warehouse info for logging
        warehouses = await get_warehouses()
        warehouse_info = next((w for w in warehouses if w.get("id") == warehouse_id), {})
        warehouse_name = warehouse_info.get("name", "Unknown")
        warehouse_state = warehouse_info.get("state", "Unknown")
        logger.info(f"Using specified warehouse: {warehouse_name} (ID: {warehouse_id}, State: {warehouse_state})")
    
    # Build the DESCRIBE statement
    describe_statement = f"DESCRIBE TABLE {table_name}"
    
    # Execute the describe statement using Databricks SDK
    try:
        w = WorkspaceClient()
        result = w.statement_execution.execute_statement(
            statement=describe_statement,
            warehouse_id=warehouse_id
        )
        
        # Convert the result to a dictionary format
        result_dict = {
            "statement_id": result.statement_id,
            "status": {
                "state": result.status.state.value if result.status.state else "UNKNOWN",
                "error": result.status.error
            },
            "manifest": {
                "schema": {
                    "columns": [
                        {
                            "name": col.name,
                            "type": col.type_name.value if col.type_name else "UNKNOWN",
                            "position": col.position
                        }
                        for col in result.manifest.schema.columns
                    ] if result.manifest.schema.columns else []
                }
            },
            "result": {
                "data_array": result.result.data_array if result.result.data_array else [],
                "row_count": result.result.row_count
            },
            "warehouse_info": {
                "id": warehouse_id,
                "name": warehouse_name,
                "state": warehouse_state
            }
        }
        
        return result_dict
        
    except Exception as e:
        logger.error(f"Error executing DESCRIBE statement: {str(e)}")
        raise DatabricksAPIError(f"Failed to execute DESCRIBE statement: {str(e)}")


async def execute_sql(
    statement: str,
    warehouse_id: Optional[str] = None,
    catalog: Optional[str] = None,
    schema: Optional[str] = None,
    auto_limit: bool = True,
) -> Dict[str, Any]:
    """
    Execute a SQL statement with automatic warehouse selection and limit handling.
    
    Args:
        statement: The SQL statement to execute
        warehouse_id: Optional ID of the SQL warehouse to use. If not provided, will auto-select a running warehouse.
        catalog: Optional catalog to use
        schema: Optional schema to use
        auto_limit: If True, automatically adds LIMIT 100 if no limit is specified
        
    Returns:
        Response containing query results and warehouse information
        
    Raises:
        DatabricksAPIError: If the API request fails
    """
    logger.info(f"Executing SQL statement: {statement[:100]}...")
    
    # If no warehouse_id provided, find a suitable one
    if not warehouse_id:
        warehouse = await get_running_warehouse()
        if not warehouse:
            raise DatabricksAPIError("No warehouses available. Please ensure you have at least one SQL warehouse configured.")
        warehouse_id = warehouse.get("id")
        warehouse_name = warehouse.get("name", "Unknown")
        warehouse_state = warehouse.get("state", "Unknown")
        logger.info(f"Auto-selected warehouse: {warehouse_name} (ID: {warehouse_id}, State: {warehouse_state})")
    else:
        # Get warehouse info for logging
        warehouses = await get_warehouses()
        warehouse_info = next((w for w in warehouses if w.get("id") == warehouse_id), {})
        warehouse_name = warehouse_info.get("name", "Unknown")
        warehouse_state = warehouse_info.get("state", "Unknown")
        logger.info(f"Using specified warehouse: {warehouse_name} (ID: {warehouse_id}, State: {warehouse_state})")
    
    # Process the statement - add LIMIT if needed
    processed_statement = statement.strip()
    if auto_limit and not _has_limit_clause(processed_statement):
        processed_statement = f"{processed_statement} LIMIT 100"
        logger.info("Added LIMIT 100 to statement (no limit was specified)")
    
    # Execute the statement using Databricks SDK
    try:
        w = WorkspaceClient()
        result = w.statement_execution.execute_statement(
            statement=processed_statement,
            warehouse_id=warehouse_id
        )
        
        # Convert the result to a dictionary format
        result_dict = {
            "statement_id": result.statement_id,
            "status": {
                "state": result.status.state.value if result.status.state else "UNKNOWN",
                "error": result.status.error
            },
            "manifest": {
                "schema": {
                    "columns": [
                        {
                            "name": col.name,
                            "type": col.type_name.value if col.type_name else "UNKNOWN",
                            "position": col.position
                        }
                        for col in result.manifest.schema.columns
                    ] if result.manifest and result.manifest.schema and result.manifest.schema.columns else []
                }
            } if result.manifest else {"schema": {"columns": []}},
            "result": {
                "data_array": result.result.data_array if result.result and result.result.data_array else [],
                "row_count": result.result.row_count if result.result else 0
            },
            "warehouse_info": {
                "id": warehouse_id,
                "name": warehouse_name,
                "state": warehouse_state
            },
            "statement_info": {
                "original_statement": statement,
                "processed_statement": processed_statement,
                "auto_limit_applied": auto_limit and not _has_limit_clause(statement.strip())
            }
        }
        
        return result_dict
        
    except Exception as e:
        logger.error(f"Error executing SQL statement: {str(e)}")
        raise DatabricksAPIError(f"Failed to execute SQL statement: {str(e)}")


def _has_limit_clause(statement: str) -> bool:
    """
    Check if a SQL statement already has a LIMIT clause.
    
    Args:
        statement: The SQL statement to check
        
    Returns:
        True if the statement has a LIMIT clause, False otherwise
    """
    # Convert to uppercase for case-insensitive matching
    upper_statement = statement.upper()
    
    # Find the last occurrence of LIMIT
    limit_pos = upper_statement.rfind('LIMIT')
    if limit_pos == -1:
        return False
    
    # Check if LIMIT is at the end of the statement (ignoring whitespace and semicolons)
    remaining = upper_statement[limit_pos + 5:].strip()
    if not remaining:
        return False
    
    # Check if there's a number after LIMIT
    import re
    match = re.match(r'^\d+', remaining)
    return match is not None 